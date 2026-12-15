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
