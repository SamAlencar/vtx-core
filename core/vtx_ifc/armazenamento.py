"""Cálculo determinístico dos limiares de cota para arquivos BIM.

O módulo não consulta provedores nem executa operações de armazenamento.
"""

LIMIARES_ALERTA = (70, 85, 95)


def calcular_limiar_alerta(uso_bytes: int, cota_bytes: int) -> int | None:
    """Retorna o maior limiar (70, 85 ou 95) já atingido, sem arredondamento.

    None indica utilização inferior a 70%. A comparação inteira evita falsos
    alertas causados por arredondamento de percentuais decimais. Utilização
    acima de 100% continua no limiar 95; a aplicação deve bloquear novas cargas.
    """
    if isinstance(uso_bytes, bool) or not isinstance(uso_bytes, int):
        raise TypeError("uso_bytes deve ser um inteiro")
    if isinstance(cota_bytes, bool) or not isinstance(cota_bytes, int):
        raise TypeError("cota_bytes deve ser um inteiro")
    if uso_bytes < 0:
        raise ValueError("uso_bytes não pode ser negativo")
    if cota_bytes <= 0:
        raise ValueError("cota_bytes deve ser maior que zero")

    atingidos = (
        limiar
        for limiar in LIMIARES_ALERTA
        if uso_bytes * 100 >= cota_bytes * limiar
    )
    return max(atingidos, default=None)


from hashlib import sha256


class IndiceDeduplicacaoProjeto:
    """Índice efêmero de conteúdo, com chave composta por projeto e SHA-256.

    O índice mantém somente o hash e o tamanho; não persiste bytes nem acessa
    qualquer serviço externo. A persistência e a autorização ficam a cargo de
    uma integração futura.
    """

    def __init__(self) -> None:
        self._arquivos: dict[tuple[str, str], int] = {}

    def registrar(
        self, projeto_id: str, conteudo: bytes
    ) -> dict[str, int | str | bool]:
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

        return {
            "sha256": digest,
            "tamanho_bytes": tamanho,
            "duplicado": duplicado,
        }
