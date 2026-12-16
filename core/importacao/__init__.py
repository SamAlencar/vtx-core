"""Importação somente-leitura de arquivos (VTX-153)."""

from .extrator import (
    ErroImportacao,
    ResultadoImportacao,
    extrair_arquivo,
    extrair_bytes,
)

__all__ = [
    "ErroImportacao",
    "ResultadoImportacao",
    "extrair_arquivo",
    "extrair_bytes",
]
