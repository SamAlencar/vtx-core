"""Política pura de assinaturas SaaS no Brasil (VTX-155).

Modelo executável de referência, sem gateway, rede, conta ou dinheiro real:
planos Free/Pro/Premium com franquia de créditos por ciclo, créditos extras
pré-pagos, Pix recorrente simulado e webhooks verificados e idempotentes.

Regras centrais (ver knowledge/engenharia/assinaturas-saas-br.md):
- o estado muda pelo webhook confirmado, nunca pelo redirect do checkout;
- crédito extra só entra após evento de pagamento confirmado e verificado;
- evento repetido (mesmo ``event_id``) não credita duas vezes;
- evento fora de ordem (``ocorrido_em`` anterior ao último aplicado para a
  mesma assinatura) é ignorado e registrado, nunca regride o estado;
- falha de pagamento abre carência (dunning) sem cortar de imediato;
  esgotada a carência, a assinatura é suspensa e o consumo é recusado;
- cancelamento vale até o fim do ciclo pago; downgrade vale no próximo ciclo;
- reembolso/chargeback revoga créditos extras ainda não consumidos e um
  saldo devedor bloqueia novo consumo até ser regularizado.

Valores monetários em centavos de BRL (inteiros), como no padrão de
pagamentos. Créditos são unidades inteiras de uso (ex.: uma ação de IA).
"""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta

PLANOS = {
    "free": {"preco_centavos": 0, "creditos_ciclo": 10},
    "pro": {"preco_centavos": 4900, "creditos_ciclo": 200},
    "premium": {"preco_centavos": 14900, "creditos_ciclo": 1000},
}

# Pacotes de créditos extras pré-pagos: créditos -> preço em centavos.
PACOTES_CREDITOS = {100: 2900, 500: 11900, 2000: 39900}

CARENCIA_DIAS = 7
TOLERANCIA_ASSINATURA_SEGUNDOS = 300


class AssinaturaErro(ValueError):
    """Erro de regra de negócio da política de assinaturas."""


def assinar_payload(payload: bytes, segredo: str, timestamp: int) -> str:
    """Assinatura de webhook no formato ``t=<ts>,v1=<hmac>`` (referência).

    O segredo vem do cofre do ambiente em produção; aqui é só o algoritmo
    para o adaptador do gateway escolhido no ADR do projeto reproduzir.
    """
    assinado = f"{timestamp}.".encode() + payload
    digest = hmac.new(segredo.encode(), assinado, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"


def verificar_assinatura(
    payload: bytes, cabecalho: str, segredo: str, agora: int
) -> bool:
    """Verifica HMAC e janela de tempo; qualquer desvio retorna False."""
    partes = dict(
        item.split("=", 1) for item in cabecalho.split(",") if "=" in item
    )
    try:
        timestamp = int(partes["t"])
    except (KeyError, ValueError):
        return False
    if abs(agora - timestamp) > TOLERANCIA_ASSINATURA_SEGUNDOS:
        return False
    esperado = assinar_payload(payload, segredo, timestamp)
    return hmac.compare_digest(esperado, cabecalho)


@dataclass
class ContaAssinatura:
    """Estado de uma assinatura e sua carteira de créditos."""

    plano: str = "free"
    estado: str = "ativa"  # ativa | carencia | suspensa | cancelada
    creditos_ciclo: int = 0
    creditos_extras: int = 0
    saldo_devedor: int = 0
    ciclo_termina_em: datetime | None = None
    carencia_termina_em: datetime | None = None
    plano_proximo_ciclo: str | None = None
    metodo: str = "pix_recorrente"  # pix_recorrente | cartao | nenhum
    eventos_aplicados: set[str] = field(default_factory=set)
    ultimo_evento_em: datetime | None = None
    registro: list[str] = field(default_factory=list)

    def saldo_creditos(self) -> int:
        return self.creditos_ciclo + self.creditos_extras

    def consumir(self, creditos: int) -> None:
        """Consome primeiro a franquia do ciclo, depois os extras."""
        if creditos <= 0:
            raise AssinaturaErro("consumo deve ser positivo")
        if self.estado == "suspensa":
            raise AssinaturaErro("assinatura suspensa: consumo recusado")
        if self.saldo_devedor > 0:
            raise AssinaturaErro("saldo devedor: regularizar antes de consumir")
        if creditos > self.saldo_creditos():
            raise AssinaturaErro("créditos insuficientes")
        do_ciclo = min(creditos, self.creditos_ciclo)
        self.creditos_ciclo -= do_ciclo
        self.creditos_extras -= creditos - do_ciclo


def _validar_plano(plano: str) -> None:
    if plano not in PLANOS:
        raise AssinaturaErro(f"plano desconhecido: {plano}")


def aplicar_evento(conta: ContaAssinatura, evento: dict) -> str:
    """Aplica um evento de webhook já verificado; retorna o desfecho.

    Desfechos: ``aplicado``, ``duplicado`` ou ``fora_de_ordem``.
    O chamador verifica a assinatura antes (``verificar_assinatura``) e
    persiste ``eventos_aplicados`` com unicidade no banco (idempotência
    real é a constraint, não esta checagem em memória).
    """
    event_id = evento["event_id"]
    if event_id in conta.eventos_aplicados:
        conta.registro.append(f"duplicado ignorado: {event_id}")
        return "duplicado"
    ocorrido_em = evento["ocorrido_em"]
    if conta.ultimo_evento_em is not None and ocorrido_em < conta.ultimo_evento_em:
        conta.registro.append(f"fora de ordem ignorado: {event_id}")
        return "fora_de_ordem"

    tipo = evento["tipo"]
    if tipo == "assinatura.ativada":
        _validar_plano(evento["plano"])
        conta.plano = evento["plano"]
        conta.estado = "ativa"
        conta.metodo = evento.get("metodo", conta.metodo)
        conta.creditos_ciclo = PLANOS[conta.plano]["creditos_ciclo"]
        conta.ciclo_termina_em = evento["ciclo_termina_em"]
        conta.carencia_termina_em = None
    elif tipo == "assinatura.renovada":
        # Renovação aplica downgrade agendado e repõe a franquia do ciclo;
        # créditos extras pré-pagos não expiram na virada do ciclo.
        if conta.plano_proximo_ciclo is not None:
            conta.plano = conta.plano_proximo_ciclo
            conta.plano_proximo_ciclo = None
        conta.estado = "ativa"
        conta.creditos_ciclo = PLANOS[conta.plano]["creditos_ciclo"]
        conta.ciclo_termina_em = evento["ciclo_termina_em"]
        conta.carencia_termina_em = None
    elif tipo == "pagamento.falhou":
        # Pix recorrente recusado/sem saldo ou cartão recusado: carência
        # com acesso mantido; a suspensão só vem com a carência esgotada.
        if conta.estado == "ativa":
            conta.estado = "carencia"
            conta.carencia_termina_em = ocorrido_em + timedelta(days=CARENCIA_DIAS)
    elif tipo == "pagamento.regularizado":
        # Regularização restaura carência/suspensão e zera o saldo devedor
        # de reembolso; não descancela uma assinatura cancelada.
        if conta.estado in ("carencia", "suspensa"):
            conta.estado = "ativa"
        conta.carencia_termina_em = None
        conta.saldo_devedor = 0
    elif tipo == "assinatura.cancelada":
        # Acesso e créditos valem até o fim do ciclo já pago; a virada
        # sem renovação é que encerra (ver encerrar_ciclo).
        conta.estado = "cancelada"
    elif tipo == "creditos.comprados":
        creditos = evento["creditos"]
        if creditos not in PACOTES_CREDITOS:
            raise AssinaturaErro(f"pacote de créditos desconhecido: {creditos}")
        if evento["valor_centavos"] != PACOTES_CREDITOS[creditos]:
            raise AssinaturaErro("valor pago difere do pacote de créditos")
        conta.creditos_extras += creditos
    elif tipo == "creditos.reembolsados":
        # Revoga o que ainda não foi consumido; o já consumido vira saldo
        # devedor e bloqueia novo consumo até regularização.
        revogar = evento["creditos"]
        if not isinstance(revogar, int) or isinstance(revogar, bool) or revogar <= 0:
            raise AssinaturaErro("reembolso deve revogar créditos positivos")
        disponivel = conta.creditos_extras
        conta.creditos_extras = max(0, disponivel - revogar)
        conta.saldo_devedor += max(0, revogar - disponivel)
    elif tipo == "plano.downgrade_agendado":
        _validar_plano(evento["plano"])
        if PLANOS[evento["plano"]]["preco_centavos"] >= PLANOS[conta.plano][
            "preco_centavos"
        ]:
            raise AssinaturaErro("downgrade deve ser para plano mais barato")
        conta.plano_proximo_ciclo = evento["plano"]
    else:
        raise AssinaturaErro(f"tipo de evento desconhecido: {tipo}")

    conta.eventos_aplicados.add(event_id)
    conta.ultimo_evento_em = ocorrido_em
    conta.registro.append(f"aplicado: {event_id} ({tipo})")
    return "aplicado"


def processar_webhook(
    conta: ContaAssinatura, payload: bytes, cabecalho: str, segredo: str, agora: int
) -> str:
    """Porta de entrada do webhook: verifica, decodifica e aplica.

    Assinatura inválida nunca altera o estado. Datas ISO 8601 no payload.
    """
    if not verificar_assinatura(payload, cabecalho, segredo, agora):
        conta.registro.append("webhook recusado: assinatura inválida")
        return "assinatura_invalida"
    evento = json.loads(payload)
    for campo in ("ocorrido_em", "ciclo_termina_em"):
        if campo in evento:
            evento[campo] = datetime.fromisoformat(evento[campo])
    return aplicar_evento(conta, evento)


def avancar_relogio(conta: ContaAssinatura, agora: datetime) -> str:
    """Transições por tempo: fim da carência e fim do ciclo cancelado."""
    if (
        conta.estado == "carencia"
        and conta.carencia_termina_em is not None
        and agora > conta.carencia_termina_em
    ):
        conta.estado = "suspensa"
        conta.registro.append("carência esgotada: assinatura suspensa")
        return "suspensa"
    if (
        conta.estado == "cancelada"
        and conta.ciclo_termina_em is not None
        and agora > conta.ciclo_termina_em
    ):
        conta.plano = "free"
        conta.estado = "ativa"
        conta.creditos_ciclo = PLANOS["free"]["creditos_ciclo"]
        conta.ciclo_termina_em = None
        conta.registro.append("ciclo cancelado encerrado: volta ao Free")
        return "free"
    return "sem_transicao"
