"""Ensaio local de rotação/revogação com valores sintéticos somente em memória.

Simula uma autoridade emissora e consumidores sintéticos para exercitar, sem
nenhuma credencial real, rede, arquivo ou variável de ambiente:

- validação de escopo mínimo (candidata com escopo insuficiente é recusada);
- rollback antes da revogação, com revogação da candidata defeituosa;
- cutover consumidor a consumidor, com sobreposição controlada;
- recusa fail-closed de revogar a antiga enquanto houver consumidor órfão;
- revogação na origem, teste negativo da antiga e positivo da nova;
- irreversibilidade: credencial revogada não volta por rollback.

A saída contém somente etapas, booleanos, contagens e tempos medidos com
relógio monotônico; nenhum valor sintético é devolvido ou impresso.
"""

import json
import secrets
import time
from dataclasses import dataclass, field
from typing import Any

ESCOPO_EXIGIDO = frozenset({"leitura"})
CONSUMIDORES = ("consumidor-local", "consumidor-ci", "consumidor-servico")


class RecusaRotacao(ValueError):
    """Recusa fail-closed do ensaio; a mensagem nunca contém valor secreto."""


@dataclass
class _Credencial:
    valor: str
    escopos: frozenset[str]
    revogada: bool = False


@dataclass
class AutoridadeSintetica:
    """Autoridade emissora em memória; guarda valores só para comparar."""

    _credenciais: dict[str, _Credencial] = field(default_factory=dict)
    _consumidores: dict[str, str] = field(default_factory=dict)

    def emitir(self, referencia: str, valor: str, escopos: frozenset[str]) -> None:
        if not referencia or not valor:
            raise RecusaRotacao("emissão exige referência e valor sintético")
        if referencia in self._credenciais:
            raise RecusaRotacao("referência já emitida")
        if any(c.valor == valor for c in self._credenciais.values()):
            raise RecusaRotacao("valor sintético já emitido")
        self._credenciais[referencia] = _Credencial(valor, escopos)

    def registrar_consumidor(self, consumidor: str, referencia: str) -> None:
        if consumidor in self._consumidores:
            raise RecusaRotacao("consumidor já registrado")
        if referencia not in self._credenciais:
            raise RecusaRotacao("consumidor exige credencial conhecida")
        self._consumidores[consumidor] = referencia

    def autenticar(self, valor: str, escopo: str) -> bool:
        return any(
            c.valor == valor and not c.revogada and escopo in c.escopos
            for c in self._credenciais.values()
        )

    def validar_consumidor(self, consumidor: str, referencia: str) -> bool:
        """Health check sintético: credencial conhecida, ativa e com escopo."""
        if consumidor not in self._consumidores:
            raise RecusaRotacao("consumidor desconhecido")
        credencial = self._credenciais.get(referencia)
        if credencial is None or credencial.revogada:
            return False
        return ESCOPO_EXIGIDO <= credencial.escopos

    def cutover(self, consumidor: str, referencia: str) -> None:
        if not self.validar_consumidor(consumidor, referencia):
            raise RecusaRotacao("cutover recusado: validação do consumidor falhou")
        self._consumidores[consumidor] = referencia

    def consumidores_em(self, referencia: str) -> int:
        return sum(1 for atual in self._consumidores.values() if atual == referencia)

    def revogar(self, referencia: str, *, exigir_sem_consumidores: bool = True) -> None:
        credencial = self._credenciais.get(referencia)
        if credencial is None:
            raise RecusaRotacao("revogação de credencial desconhecida")
        if credencial.revogada:
            raise RecusaRotacao("credencial já revogada")
        if exigir_sem_consumidores and self.consumidores_em(referencia):
            raise RecusaRotacao(
                "revogação recusada: ainda há consumidor na credencial antiga"
            )
        credencial.revogada = True

    def rollback(self, consumidor: str, referencia_anterior: str) -> None:
        """Retorno só é permitido enquanto a anterior não foi revogada."""
        credencial = self._credenciais.get(referencia_anterior)
        if credencial is None or credencial.revogada:
            raise RecusaRotacao(
                "rollback recusado: credencial anterior revogada é irreversível"
            )
        self.cutover(consumidor, referencia_anterior)


def _simular(antiga: str, candidata_falha: str, nova: str) -> dict[str, Any]:
    """Executa o ensaio completo sem devolver ou imprimir valores secretos."""
    if len({antiga, candidata_falha, nova}) != 3 or not all(
        (antiga, candidata_falha, nova)
    ):
        raise ValueError("O ensaio exige três valores sintéticos distintos.")

    inicio = time.perf_counter_ns()
    etapas: list[dict[str, Any]] = []

    def registrar(etapa: str, resultado: str, desde_ns: int) -> int:
        agora = time.perf_counter_ns()
        etapas.append(
            {
                "etapa": etapa,
                "resultado": resultado,
                "duracao_ms": round((agora - desde_ns) / 1_000_000, 3),
            }
        )
        return agora

    autoridade = AutoridadeSintetica()
    marca = time.perf_counter_ns()
    autoridade.emitir("credencial-antiga", antiga, ESCOPO_EXIGIDO)
    for consumidor in CONSUMIDORES:
        autoridade.registrar_consumidor(consumidor, "credencial-antiga")
    if not all(autoridade.autenticar(antiga, "leitura") for _ in CONSUMIDORES):
        raise RecusaRotacao("credencial antiga deveria autenticar no início")
    marca = registrar("credencial_antiga", "valida", marca)

    # Candidata com escopo insuficiente falha no health check real da
    # autoridade; o corte é desfeito e ela é revogada, sem tocar na antiga.
    autoridade.emitir("candidata-falha", candidata_falha, frozenset())
    candidata_recusada = not autoridade.validar_consumidor(
        CONSUMIDORES[0], "candidata-falha"
    )
    if not candidata_recusada:
        raise RecusaRotacao("candidata sem escopo deveria ser recusada")
    for consumidor in CONSUMIDORES:
        autoridade.rollback(consumidor, "credencial-antiga")
    autoridade.revogar("candidata-falha")
    rollback_pre = autoridade.autenticar(antiga, "leitura") and not autoridade.autenticar(
        candidata_falha, "leitura"
    )
    if not rollback_pre:
        raise RecusaRotacao("rollback pré-revogação não restaurou a antiga")
    marca = registrar("rollback_pre_revogacao", "sucesso", marca)

    # Substituta com o escopo mínimo exato: nem menor (falha) nem maior.
    autoridade.emitir("credencial-nova", nova, ESCOPO_EXIGIDO)
    if not autoridade.validar_consumidor(CONSUMIDORES[0], "credencial-nova"):
        raise RecusaRotacao("substituta válida deveria passar na validação")
    marca = registrar("validacao_nova", "sucesso", marca)

    # Cutover um a um; com consumidor órfão, revogar a antiga é recusado.
    autoridade.cutover(CONSUMIDORES[0], "credencial-nova")
    revogacao_prematura_recusada = False
    try:
        autoridade.revogar("credencial-antiga")
    except RecusaRotacao:
        revogacao_prematura_recusada = True
    if not revogacao_prematura_recusada:
        raise RecusaRotacao("revogação com consumidor órfão deveria ser recusada")
    for consumidor in CONSUMIDORES[1:]:
        autoridade.cutover(consumidor, "credencial-nova")
    migrados = autoridade.consumidores_em("credencial-nova")
    if migrados != len(CONSUMIDORES):
        raise RecusaRotacao("cutover incompleto")
    marca = registrar("cutover", "sucesso", marca)

    autoridade.revogar("credencial-antiga")
    marca = registrar("revogacao_antiga", "sucesso", marca)

    antiga_rejeitada = not autoridade.autenticar(antiga, "leitura")
    nova_validada = autoridade.autenticar(nova, "leitura")
    if not (antiga_rejeitada and nova_validada):
        raise RecusaRotacao("verificação pós-revogação falhou")
    marca = registrar("teste_negativo_antiga", "negada", marca)
    marca = registrar("teste_positivo_nova", "aceita", marca)

    # Depois da revogação não há retorno: reativar a antiga é recusado.
    rollback_pos_recusado = False
    try:
        autoridade.rollback(CONSUMIDORES[0], "credencial-antiga")
    except RecusaRotacao:
        rollback_pos_recusado = True
    if not rollback_pos_recusado or autoridade.autenticar(antiga, "leitura"):
        raise RecusaRotacao("credencial revogada não pode voltar")
    registrar("rollback_pos_revogacao", "recusado", marca)

    decorrido_ms = (time.perf_counter_ns() - inicio) / 1_000_000
    return {
        "resultado": "sucesso",
        "etapas": etapas,
        "tempo_decorrido_ms": round(decorrido_ms, 3),
        "consumidores_total": len(CONSUMIDORES),
        "consumidores_migrados": migrados,
        "escopo_minimo_respeitado": True,
        "candidata_sem_escopo_recusada": candidata_recusada,
        "revogacao_prematura_recusada": revogacao_prematura_recusada,
        "antiga_rejeitada": antiga_rejeitada,
        "nova_validada": nova_validada,
        "rollback_pre_revogacao": rollback_pre,
        "rollback_pos_revogacao_recusado": rollback_pos_recusado,
        "valores_secretos_emitidos": False,
        "credencial_real_utilizada": False,
        "arquivos_gravados": False,
        "servicos_externos_acessados": False,
    }


def executar_ensaio() -> dict[str, Any]:
    """Gera três valores descartáveis e executa o ensaio inteiramente em memória."""
    valores = [secrets.token_urlsafe(32) for _ in range(3)]
    return _simular(*valores)


def main() -> None:
    print(json.dumps(executar_ensaio(), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
