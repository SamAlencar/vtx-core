"""Primitivas locais e determinísticas para filas e recursos exclusivos."""

import heapq

from collections.abc import Iterator
from contextlib import contextmanager
from itertools import count
from threading import Lock


class FilaPrioridade:
    """Fila thread-safe: menor prioridade primeiro; empates preservam inserção."""

    def __init__(self) -> None:
        self._itens: list[tuple[int, int, str]] = []
        self._ids: set[str] = set()
        self._sequencia = count()
        self._lock = Lock()

    def adicionar(self, tarefa_id: str, prioridade: int) -> None:
        """Insere uma tarefa; IDs não podem se repetir enquanto estiverem na fila."""
        if not isinstance(tarefa_id, str) or not tarefa_id.strip():
            raise ValueError("tarefa_id deve ser texto não vazio")
        if isinstance(prioridade, bool) or not isinstance(prioridade, int):
            raise ValueError("prioridade deve ser um inteiro")

        with self._lock:
            if tarefa_id in self._ids:
                raise ValueError("tarefa já está na fila")
            heapq.heappush(
                self._itens, (prioridade, next(self._sequencia), tarefa_id)
            )
            self._ids.add(tarefa_id)

    def retirar(self) -> str | None:
        """Retira a próxima tarefa ou retorna None quando a fila está vazia."""
        with self._lock:
            if not self._itens:
                return None
            _, _, tarefa_id = heapq.heappop(self._itens)
            self._ids.remove(tarefa_id)
            return tarefa_id

    def __len__(self) -> int:
        with self._lock:
            return len(self._itens)


class GerenciadorRecursos:
    """Locks exclusivos em memória, compartilhados pelas threads desta instância."""

    def __init__(self) -> None:
        self._locks: dict[str, Lock] = {}
        self._guard = Lock()

    @contextmanager
    def ocupar(self, recurso: str, timeout: float | None = None) -> Iterator[None]:
        """Ocupa um recurso até sair do bloco; timeout gera TimeoutError."""
        if not isinstance(recurso, str) or not recurso.strip():
            raise ValueError("recurso deve ser texto não vazio")
        if timeout is not None and (
            isinstance(timeout, bool)
            or not isinstance(timeout, int | float)
            or timeout < 0
        ):
            raise ValueError("timeout deve ser um número não negativo ou None")

        with self._guard:
            lock = self._locks.setdefault(recurso, Lock())

        adquirido = lock.acquire() if timeout is None else lock.acquire(timeout=timeout)
        if not adquirido:
            raise TimeoutError("tempo limite aguardando recurso exclusivo")

        try:
            yield
        finally:
            lock.release()
