"""Máquina local de referência para o ciclo de vida de tarefas entre agentes.

Não implementa persistência, transporte, retry ou timeout. O adaptador de produção
deve persistir estado e ledger de event_id atomicamente.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class Estado(StrEnum):
    CRIADA = "criada"
    EM_EXECUCAO = "em_execucao"
    AGUARDANDO_ACEITE = "aguardando_aceite"
    REJEITADA = "rejeitada"
    SUSPENSA = "suspensa"
    CONCLUIDA = "concluida"
    CANCELADA = "cancelada"


class TransicaoInvalida(ValueError):
    """Evento não permitido para o estado atual ou ator não autorizado."""


class ConflitoIdempotencia(ValueError):
    """Um event_id existente foi reutilizado com conteúdo diferente."""


# (estado atual, evento): (novo estado, papéis autorizados)
_TRANSICOES = {
    (Estado.CRIADA, "iniciar"): (Estado.EM_EXECUCAO, {"executor"}),
    (Estado.CRIADA, "cancelar"): (Estado.CANCELADA, {"responsavel"}),
    (Estado.EM_EXECUCAO, "transferir"): (
        Estado.AGUARDANDO_ACEITE, {"executor", "emissor"}
    ),
    (Estado.EM_EXECUCAO, "suspender"): (Estado.SUSPENSA, {"executor"}),
    (Estado.EM_EXECUCAO, "concluir"): (Estado.CONCLUIDA, {"executor"}),
    (Estado.EM_EXECUCAO, "cancelar"): (Estado.CANCELADA, {"responsavel"}),
    (Estado.AGUARDANDO_ACEITE, "aceitar"): (
        Estado.EM_EXECUCAO, {"receptor"}
    ),
    (Estado.AGUARDANDO_ACEITE, "rejeitar"): (
        Estado.REJEITADA, {"receptor"}
    ),
    (Estado.AGUARDANDO_ACEITE, "cancelar"): (
        Estado.CANCELADA, {"responsavel"}
    ),
    (Estado.REJEITADA, "corrigir"): (Estado.EM_EXECUCAO, {"emissor"}),
    (Estado.REJEITADA, "cancelar"): (Estado.CANCELADA, {"responsavel"}),
    (Estado.SUSPENSA, "retomar"): (
        Estado.EM_EXECUCAO, {"executor", "responsavel"}
    ),
    (Estado.SUSPENSA, "cancelar"): (
        Estado.CANCELADA, {"responsavel"}
    ),
}


@dataclass
class CicloVidaTarefa:
    """Estado em memória de uma execução, com deduplicação por event_id."""

    estado: Estado = Estado.CRIADA
    _eventos: dict[str, tuple[str, str]] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.estado, Estado):
            raise TransicaoInvalida(
                f"estado inicial inválido: {self.estado!r}"
            )

    def aplicar(self, evento: str, *, event_id: str, ator: str) -> Estado:
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id deve ser uma string não vazia")
        if not isinstance(evento, str) or not evento.strip():
            raise ValueError("evento deve ser uma string não vazia")
        if not isinstance(ator, str) or not ator.strip():
            raise ValueError("ator deve ser uma string não vazia")

        assinatura = (evento, ator)
        anterior = self._eventos.get(event_id)
        if anterior is not None:
            if anterior != assinatura:
                raise ConflitoIdempotencia(
                    f"event_id {event_id!r} já foi usado com outro conteúdo"
                )
            return self.estado

        regra = _TRANSICOES.get((self.estado, evento))
        if regra is None:
            raise TransicaoInvalida(
                f"evento {evento!r} não permitido em {self.estado.value!r}"
            )
        proximo, atores = regra
        if ator not in atores:
            raise TransicaoInvalida(
                f"ator {ator!r} não autorizado para {evento!r}"
            )

        # Só registra o evento depois de validar toda a transição.
        self.estado = proximo
        self._eventos[event_id] = assinatura
        return self.estado
