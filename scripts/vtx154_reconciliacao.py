"""Planejador somente-leitura para reconciliação de objetos VTX-154.

Não acessa storage/banco, não exclui objetos e não altera metadados.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ObjetoFisico:
    """Inventário sintético do objeto privado, sem conteúdo ou URL."""

    chave: str
    tamanho_bytes: int
    sha256: str


@dataclass(frozen=True, slots=True)
class ObjetoLogico:
    """Metadado persistido esperado para um objeto."""

    chave: str
    tamanho_bytes: int
    sha256: str


@dataclass(frozen=True, slots=True)
class AchadoReconciliacao:
    """Divergência identificada; nenhuma ação destrutiva é sugerida."""

    chave: str
    tipo: str


def _validar(registros: Iterable[ObjetoFisico | ObjetoLogico]) -> None:
    vistos: set[str] = set()
    for registro in registros:
        if not isinstance(registro.chave, str) or not registro.chave:
            raise ValueError("chave deve ser texto não vazio")
        if registro.chave in vistos:
            raise ValueError("chaves vazias ou duplicadas no inventário")
        vistos.add(registro.chave)
        if (
            isinstance(registro.tamanho_bytes, bool)
            or not isinstance(registro.tamanho_bytes, int)
            or registro.tamanho_bytes < 0
        ):
            raise ValueError("tamanho deve ser inteiro não negativo")
        if not isinstance(registro.sha256, str):
            raise ValueError("SHA-256 deve ser texto")
        if (
            len(registro.sha256) != 64
            or any(c not in "0123456789abcdef" for c in registro.sha256)
        ):
            raise ValueError("SHA-256 deve conter 64 caracteres hexadecimais minúsculos")


def planejar_reconciliacao(
    fisicos: Iterable[ObjetoFisico],
    logicos: Iterable[ObjetoLogico],
) -> tuple[AchadoReconciliacao, ...]:
    """Compara dois snapshots e retorna achados estáveis, sem executar correções."""
    inventario_fisico = tuple(fisicos)
    inventario_logico = tuple(logicos)
    _validar(inventario_fisico)
    _validar(inventario_logico)

    por_chave_fisico = {item.chave: item for item in inventario_fisico}
    por_chave_logico = {item.chave: item for item in inventario_logico}
    achados: list[AchadoReconciliacao] = []

    for chave in sorted(por_chave_fisico.keys() | por_chave_logico.keys()):
        fisico = por_chave_fisico.get(chave)
        logico = por_chave_logico.get(chave)
        if fisico is None:
            achados.append(AchadoReconciliacao(chave, "metadado_sem_objeto_fisico"))
        elif logico is None:
            achados.append(AchadoReconciliacao(chave, "objeto_fisico_sem_metadado"))
        elif fisico.tamanho_bytes != logico.tamanho_bytes:
            achados.append(AchadoReconciliacao(chave, "divergencia_tamanho"))
        elif fisico.sha256 != logico.sha256:
            achados.append(AchadoReconciliacao(chave, "divergencia_sha256"))

    return tuple(achados)
