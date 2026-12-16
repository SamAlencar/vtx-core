"""Métricas de produto SaaS (VTX-165): política pura e fail-closed.

Calcula pagantes, churn, MRR/ARPA, receita e custo de IA por projeto a
partir de eventos de produto sem dado pessoal, conforme o plano em
``knowledge/operacao/metricas-produto-saas.md``. Só biblioteca padrão;
nenhum evento real, conta, ferramenta ou painel é acessado aqui.

Regras que nunca são relaxadas silenciosamente:

- tipo de evento fora da lista fechada, campo desconhecido ou campo de
  dado pessoal (e-mail, nome, documento, telefone, IP) é recusado;
- ``evento_id`` duplicado é recusado (idempotência é do produtor do
  evento; aqui duplicidade indica erro, não é somada duas vezes);
- valores são centavos inteiros não negativos (``bool`` não é inteiro);
- taxa com denominador zero é ``None``, nunca zero inventado.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from fractions import Fraction

TIPOS_EVENTO = frozenset(
    {
        "conta_criada",
        "projeto_criado",
        "assinatura_iniciada",
        "assinatura_cancelada",
        "pagamento_confirmado",
        "pagamento_falhou",
        "uso_ia_registrado",
    }
)

PLANOS = frozenset({"free", "pro", "premium"})
PLANOS_PAGOS = frozenset({"pro", "premium"})

CAMPOS_PESSOAIS_PROIBIDOS = frozenset(
    {
        "email",
        "nome",
        "cpf",
        "cnpj",
        "telefone",
        "endereco",
        "ip",
        "documento",
        "cartao",
    }
)

_CAMPOS_COMUNS = frozenset({"evento_id", "tipo", "ocorrido_em", "conta_id"})
_CAMPOS_POR_TIPO = {
    "conta_criada": frozenset({"plano"}),
    "projeto_criado": frozenset({"projeto_id"}),
    "assinatura_iniciada": frozenset({"plano", "valor_mensal_centavos"}),
    "assinatura_cancelada": frozenset({"plano"}),
    "pagamento_confirmado": frozenset({"valor_centavos", "moeda"}),
    "pagamento_falhou": frozenset({"valor_centavos", "moeda"}),
    "uso_ia_registrado": frozenset({"projeto_id", "custo_centavos", "tokens"}),
}

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


class EventoInvalido(ValueError):
    """Evento fora do plano de métricas; nunca é ignorado em silêncio."""


def _instante(valor: object, campo: str) -> datetime:
    if not isinstance(valor, str) or not valor.endswith("Z"):
        raise EventoInvalido(f"{campo} deve ser timestamp ISO em UTC com sufixo Z")
    try:
        instante = datetime.fromisoformat(valor[:-1] + "+00:00")
    except ValueError as erro:
        raise EventoInvalido(f"{campo} não é timestamp ISO válido") from erro
    if instante.tzinfo != timezone.utc:
        raise EventoInvalido(f"{campo} deve estar em UTC")
    return instante


def _id(valor: object, campo: str) -> str:
    if not isinstance(valor, str) or not _ID.match(valor):
        raise EventoInvalido(f"{campo} deve ser identificador opaco de 1 a 64 caracteres")
    return valor


def _inteiro_nao_negativo(valor: object, campo: str) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
        raise EventoInvalido(f"{campo} deve ser inteiro não negativo")
    return valor


def validar_evento(evento: object) -> dict:
    """Valida um evento contra o plano; devolve cópia normalizada."""
    if not isinstance(evento, dict):
        raise EventoInvalido("evento deve ser um objeto")
    pessoais = CAMPOS_PESSOAIS_PROIBIDOS & evento.keys()
    if pessoais:
        raise EventoInvalido(
            "evento de métrica não carrega dado pessoal: " + ", ".join(sorted(pessoais))
        )
    tipo = evento.get("tipo")
    if tipo not in TIPOS_EVENTO:
        raise EventoInvalido(f"tipo de evento fora do plano: {tipo!r}")
    permitidos = _CAMPOS_COMUNS | _CAMPOS_POR_TIPO[tipo]
    desconhecidos = set(evento) - permitidos
    if desconhecidos:
        raise EventoInvalido(
            "campos fora do plano para " + tipo + ": " + ", ".join(sorted(desconhecidos))
        )
    faltantes = permitidos - set(evento)
    if faltantes:
        raise EventoInvalido(
            "campos obrigatórios ausentes para " + tipo + ": " + ", ".join(sorted(faltantes))
        )
    normalizado = {
        "evento_id": _id(evento["evento_id"], "evento_id"),
        "tipo": tipo,
        "ocorrido_em": _instante(evento["ocorrido_em"], "ocorrido_em"),
        "conta_id": _id(evento["conta_id"], "conta_id"),
    }
    if "plano" in permitidos:
        if evento["plano"] not in PLANOS:
            raise EventoInvalido(f"plano fora do plano: {evento['plano']!r}")
        normalizado["plano"] = evento["plano"]
    if "projeto_id" in permitidos:
        normalizado["projeto_id"] = _id(evento["projeto_id"], "projeto_id")
    for campo in ("valor_mensal_centavos", "valor_centavos", "custo_centavos", "tokens"):
        if campo in permitidos:
            normalizado[campo] = _inteiro_nao_negativo(evento[campo], campo)
    if "moeda" in permitidos:
        if evento["moeda"] != "BRL":
            raise EventoInvalido("moeda deve ser BRL; conversão é fora do plano")
        normalizado["moeda"] = "BRL"
    if tipo == "assinatura_iniciada":
        if normalizado["plano"] in PLANOS_PAGOS and normalizado["valor_mensal_centavos"] == 0:
            raise EventoInvalido("assinatura paga com valor mensal zero")
        if normalizado["plano"] == "free" and normalizado["valor_mensal_centavos"] != 0:
            raise EventoInvalido("plano free com valor mensal diferente de zero")
    return normalizado


def _estado_assinatura(eventos: list[dict], limite: datetime) -> dict[str, dict]:
    """Último evento de assinatura de cada conta antes de ``limite``."""
    estado: dict[str, dict] = {}
    for evento in eventos:
        if evento["ocorrido_em"] >= limite:
            break
        if evento["tipo"] in ("assinatura_iniciada", "assinatura_cancelada"):
            estado[evento["conta_id"]] = evento
    return estado


def _pagantes(estado: dict[str, dict]) -> dict[str, int]:
    return {
        conta: evento["valor_mensal_centavos"]
        for conta, evento in estado.items()
        if evento["tipo"] == "assinatura_iniciada" and evento["plano"] in PLANOS_PAGOS
    }


def calcular_metricas(eventos_brutos: list, inicio: str, fim: str) -> dict:
    """Métricas do período ``[inicio, fim)`` a partir dos eventos do plano.

    ``churn`` é cancelamentos de pagantes no período divididos pelos
    pagantes no início; ``mrr_centavos`` soma o valor mensal vigente das
    assinaturas pagas ativas no fim; ``custo_ia_por_projeto_centavos``
    agrega ``uso_ia_registrado`` por projeto. Taxas sem denominador são
    ``None``.
    """
    instante_inicio = _instante(inicio, "inicio")
    instante_fim = _instante(fim, "fim")
    if instante_fim <= instante_inicio:
        raise EventoInvalido("fim deve ser posterior a inicio")
    if not isinstance(eventos_brutos, list):
        raise EventoInvalido("eventos deve ser uma lista")
    eventos = [validar_evento(evento) for evento in eventos_brutos]
    ids = [evento["evento_id"] for evento in eventos]
    if len(set(ids)) != len(ids):
        raise EventoInvalido("evento_id duplicado: duplicidade não é somada duas vezes")
    eventos.sort(key=lambda evento: (evento["ocorrido_em"], evento["evento_id"]))

    pagantes_inicio = _pagantes(_estado_assinatura(eventos, instante_inicio))
    pagantes_fim = _pagantes(_estado_assinatura(eventos, instante_fim))

    no_periodo = [
        evento for evento in eventos if instante_inicio <= evento["ocorrido_em"] < instante_fim
    ]
    primeira_assinatura_paga: dict[str, datetime] = {}
    for evento in eventos:
        if evento["tipo"] == "assinatura_iniciada" and evento["plano"] in PLANOS_PAGOS:
            primeira_assinatura_paga.setdefault(evento["conta_id"], evento["ocorrido_em"])
    novos_pagantes = sum(
        1
        for instante in primeira_assinatura_paga.values()
        if instante_inicio <= instante < instante_fim
    )

    # Cancelamento conta uma vez por conta que era pagante em algum
    # momento até o cancelamento dentro do período.
    cancelamentos = 0
    contas_canceladas: set[str] = set()
    for evento in no_periodo:
        if evento["tipo"] != "assinatura_cancelada" or evento["conta_id"] in contas_canceladas:
            continue
        antes = _pagantes(_estado_assinatura(eventos, evento["ocorrido_em"]))
        # Eventos no mesmo instante do cancelamento já valem como estado
        # anterior somente se ordenados antes dele; a assinatura que
        # começou no mesmo instante não torna o cancelamento de pagante.
        if evento["conta_id"] in antes or evento["conta_id"] in pagantes_inicio:
            cancelamentos += 1
            contas_canceladas.add(evento["conta_id"])

    receita = sum(
        evento["valor_centavos"]
        for evento in no_periodo
        if evento["tipo"] == "pagamento_confirmado"
    )
    pagamentos_falhos = sum(
        1 for evento in no_periodo if evento["tipo"] == "pagamento_falhou"
    )
    custo_por_projeto: dict[str, int] = {}
    tokens_ia = 0
    for evento in no_periodo:
        if evento["tipo"] == "uso_ia_registrado":
            custo_por_projeto[evento["projeto_id"]] = (
                custo_por_projeto.get(evento["projeto_id"], 0) + evento["custo_centavos"]
            )
            tokens_ia += evento["tokens"]
    custo_ia = sum(custo_por_projeto.values())
    mrr = sum(pagantes_fim.values())

    return {
        "pagantes_inicio": len(pagantes_inicio),
        "pagantes_fim": len(pagantes_fim),
        "novos_pagantes": novos_pagantes,
        "cancelamentos_pagantes": cancelamentos,
        "churn": (
            Fraction(cancelamentos, len(pagantes_inicio)) if pagantes_inicio else None
        ),
        "mrr_centavos": mrr,
        "arpa_centavos": Fraction(mrr, len(pagantes_fim)) if pagantes_fim else None,
        "receita_centavos": receita,
        "pagamentos_falhos": pagamentos_falhos,
        "custo_ia_centavos": custo_ia,
        "custo_ia_por_projeto_centavos": dict(sorted(custo_por_projeto.items())),
        "projetos_com_uso_ia": len(custo_por_projeto),
        "custo_ia_medio_por_projeto_centavos": (
            Fraction(custo_ia, len(custo_por_projeto)) if custo_por_projeto else None
        ),
        "tokens_ia": tokens_ia,
        "margem_apos_ia_centavos": receita - custo_ia,
        "razao_custo_ia_receita": Fraction(custo_ia, receita) if receita else None,
    }
