"""Cálculo determinístico dos limiares de cota para arquivos BIM.

O módulo não consulta provedores nem executa operações de armazenamento.
"""
from hashlib import sha256
from threading import Lock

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


class RegistroReservasMemoria:
    """Reserva cotas atomicamente dentro de um único processo.

    Não substitui reserva transacional persistente entre processos/instâncias.
    """

    def __init__(self) -> None:
        self._reservas: dict[int, tuple[str, int]] = {}
        self._proxima_reserva = 1
        self._lock = Lock()

    def reservar(
        self,
        projeto_id: str,
        uso_bytes: int,
        cota_bytes: int,
        tamanho_upload_bytes: int,
    ) -> dict[str, int | bool | None]:
        """Reserva bytes se uso atual + reservas + carga couberem na cota."""
        if not isinstance(projeto_id, str) or not projeto_id.strip():
            raise ValueError("projeto_id deve ser uma string não vazia")
        avaliar_nova_carga(uso_bytes, cota_bytes, tamanho_upload_bytes)

        with self._lock:
            reservado = sum(
                tamanho
                for projeto, tamanho in self._reservas.values()
                if projeto == projeto_id
            )
            avaliacao = avaliar_nova_carga(
                uso_bytes + reservado, cota_bytes, tamanho_upload_bytes
            )
            if not avaliacao["autorizado"]:
                return {**avaliacao, "reserva_id": None}

            reserva_id = self._proxima_reserva
            self._proxima_reserva += 1
            self._reservas[reserva_id] = (projeto_id, tamanho_upload_bytes)
            return {**avaliacao, "reserva_id": reserva_id}

    def liberar(self, reserva_id: int) -> bool:
        """Libera uma reserva ativa; retorna False se já foi liberada/inexistente."""
        if isinstance(reserva_id, bool) or not isinstance(reserva_id, int):
            raise TypeError("reserva_id deve ser um inteiro")
        with self._lock:
            return self._reservas.pop(reserva_id, None) is not None
