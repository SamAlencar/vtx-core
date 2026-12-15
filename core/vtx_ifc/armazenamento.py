"""Cálculo determinístico dos limiares de cota para arquivos BIM.

O módulo não consulta provedores nem executa operações de armazenamento.
"""
from hashlib import sha256

LIMIARES_ALERTA = (70, 85, 95)


def calcular_limiar_alerta(uso_bytes: int, cota_bytes: int) -> int | None:
    """Retorna o maior limiar (70, 85 ou 95) já atingido, sem arredondamento."""
    if isinstance(uso_bytes, bool) or not isinstance(uso_bytes, int):
        raise TypeError("uso_bytes deve ser um inteiro")
    if isinstance(cota_bytes, bool) or not isinstance(cota_bytes, int):
        raise TypeError("cota_bytes deve ser um inteiro")
    if uso_bytes < 0:
        raise ValueError("uso_bytes não pode ser negativo")
    if cota_bytes <= 0:
        raise ValueError("cota_bytes deve ser maior que zero")
    atingidos = (limiar for limiar in LIMIARES_ALERTA if uso_bytes * 100 >= cota_bytes * limiar)
    return max(atingidos, default=None)


def avaliar_nova_carga(uso_bytes: int, cota_bytes: int, tamanho_upload_bytes: int) -> dict[str, int | bool | None]:
    """Pré-valida carga sem reservar espaço, acessar storage ou resolver concorrência."""
    for nome, valor in (("uso_bytes", uso_bytes), ("cota_bytes", cota_bytes), ("tamanho_upload_bytes", tamanho_upload_bytes)):
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError(f"{nome} deve ser um inteiro")
    if uso_bytes < 0:
        raise ValueError("uso_bytes não pode ser negativo")
    if cota_bytes <= 0:
        raise ValueError("cota_bytes deve ser maior que zero")
    if tamanho_upload_bytes < 0:
        raise ValueError("tamanho_upload_bytes não pode ser negativo")
    disponivel = max(cota_bytes - uso_bytes, 0)
    uso_projetado = uso_bytes + tamanho_upload_bytes
    autorizado = uso_bytes <= cota_bytes and tamanho_upload_bytes <= disponivel
    return {
        "autorizado": autorizado,
        "bytes_disponiveis": disponivel,
        "uso_projetado_bytes": uso_projetado,
        "limiar_alerta_projetado": calcular_limiar_alerta(uso_projetado, cota_bytes),
    }


class IndiceDeduplicacaoProjeto:
    """Índice efêmero de conteúdo, com chave composta por projeto e SHA-256."""
    def __init__(self) -> None:
        self._arquivos: dict[tuple[str, str], int] = {}

    def registrar(self, projeto_id: str, conteudo: bytes) -> dict[str, int | str | bool]:
        """Registra conteúdo e informa duplicidade somente no projeto informado."""
        if not isinstance(projeto_id, str) or not projeto_id.strip():
            raise ValueError("projeto_id deve ser uma string não vazia")
        if not isinstance(conteudo, bytes):
            raise TypeError("conteudo deve ser bytes")
        digest = sha256(conteudo).hexdigest()
        chave = (projeto_id, digest)
        tamanho = len(conteudo)
        tamanho_existente = self._arquivos.get(chave)
        if tamanho_existente is not None and tamanho_existente != tamanho:
            raise RuntimeError("inconsistência de tamanho para o mesmo SHA-256")
        duplicado = chave in self._arquivos
        if not duplicado:
            self._arquivos[chave] = tamanho
        return {"sha256": digest, "tamanho_bytes": tamanho, "duplicado": duplicado}
