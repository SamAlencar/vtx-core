"""VTX-297: ensaios sintéticos do contrato de concorrência e filas."""

from __future__ import annotations

import queue
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/processos/concorrencia-e-filas.md"


def acquire_resources(
    locks: dict[str, threading.Lock],
    resources: tuple[str, ...],
    timeout: float,
) -> bool:
    """Adquire todos os recursos em ordem canônica ou libera o conjunto parcial."""
    deadline = time.monotonic() + timeout
    acquired: list[threading.Lock] = []
    for resource in sorted(set(resources)):
        remaining = deadline - time.monotonic()
        lock = locks[resource]
        if remaining <= 0 or not lock.acquire(timeout=max(0.0, remaining)):
            for held in reversed(acquired):
                held.release()
            return False
        acquired.append(lock)
    return True


def release_resources(
    locks: dict[str, threading.Lock], resources: tuple[str, ...]
) -> None:
    """Libera em ordem reversa; o chamador deve possuir todos os locks."""
    for resource in reversed(sorted(set(resources))):
        locks[resource].release()


class TestContratoDocumental(unittest.TestCase):
    def test_politica_cobre_fila_lock_deadlock_e_recuperacao(self) -> None:
        texto = DOC.read_text(encoding="utf-8").lower()
        for trecho in (
            "fifo",
            "head-of-line blocking",
            "timeout finito",
            "ordem total",
            "deadlock",
            "try/finally",
            "backoff",
            "retomada",
            "quarentena",
            "fencing token",
            "isolamento-clientes.md",
            "integração com broker",
        ):
            self.assertIn(trecho, texto)

    def test_politica_nao_confunde_lock_com_isolamento_de_cliente(self) -> None:
        texto = DOC.read_text(encoding="utf-8").lower()
        self.assertIn("não altera", texto)
        self.assertIn("vtx-175", texto)
        self.assertIn("lock como substituto de autorização", texto)


class TestConcorrenciaSintetica(unittest.TestCase):
    def test_prioridade_e_fifo_sao_deterministicos(self) -> None:
        fila: queue.PriorityQueue[tuple[int, int, str]] = queue.PriorityQueue()
        entradas = (
            (2, 0, "normal-a"),
            (1, 1, "alta-a"),
            (1, 2, "alta-b"),
            (3, 3, "baixa"),
            (2, 4, "normal-b"),
        )
        for item in entradas:
            fila.put(item)
        resultado = [fila.get_nowait()[2] for _ in entradas]
        self.assertEqual(
            resultado,
            ["alta-a", "alta-b", "normal-a", "normal-b", "baixa"],
        )

    def test_recurso_exclusivo_nao_executa_simultaneamente(self) -> None:
        lock = threading.Lock()
        estado = {"ativos": 0, "maximo": 0, "concluidos": 0}
        estado_guard = threading.Lock()

        def executar(_indice: int) -> None:
            self.assertTrue(lock.acquire(timeout=2))
            try:
                with estado_guard:
                    estado["ativos"] += 1
                    estado["maximo"] = max(estado["maximo"], estado["ativos"])
                time.sleep(0.0005)
                with estado_guard:
                    estado["concluidos"] += 1
                    estado["ativos"] -= 1
            finally:
                lock.release()

        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(executar, range(160)))

        self.assertEqual(estado["concluidos"], 160)
        self.assertEqual(estado["maximo"], 1)
        self.assertEqual(estado["ativos"], 0)

    def test_timeout_nao_fura_lock_ocupado(self) -> None:
        locks = {"banco-compartilhado": threading.Lock()}
        locks["banco-compartilhado"].acquire()
        try:
            inicio = time.monotonic()
            adquirido = acquire_resources(
                locks, ("banco-compartilhado",), timeout=0.03
            )
            decorrido = time.monotonic() - inicio
            self.assertFalse(adquirido)
            self.assertGreaterEqual(decorrido, 0.02)
            self.assertLess(decorrido, 0.5)
        finally:
            locks["banco-compartilhado"].release()

    def test_ordem_canonica_evitar_deadlock_com_ordens_declaradas_opostas(self) -> None:
        locks = {"a": threading.Lock(), "b": threading.Lock()}
        barreira = threading.Barrier(2)

        def trabalhador(resources: tuple[str, str]) -> bool:
            barreira.wait(timeout=1)
            if not acquire_resources(locks, resources, timeout=1):
                return False
            try:
                time.sleep(0.005)
                return True
            finally:
                release_resources(locks, resources)

        with ThreadPoolExecutor(max_workers=2) as pool:
            futuros = [
                pool.submit(trabalhador, ("a", "b")),
                pool.submit(trabalhador, ("b", "a")),
            ]
            resultados = [f.result(timeout=2) for f in futuros]
        self.assertEqual(resultados, [True, True])

    def test_excecao_libera_lock_e_permite_retry(self) -> None:
        lock = threading.Lock()
        with self.assertRaisesRegex(RuntimeError, "falha sintética"):
            with lock:
                raise RuntimeError("falha sintética")

        self.assertTrue(lock.acquire(timeout=0.1))
        lock.release()

    def test_retomada_apos_falha_conclui_sem_lock_orfao(self) -> None:
        locks = {"recurso": threading.Lock()}
        tentativas: list[int] = []

        def executar(tentativa: int) -> str:
            self.assertTrue(
                acquire_resources(locks, ("recurso",), timeout=0.5)
            )
            try:
                tentativas.append(tentativa)
                if tentativa == 1:
                    raise RuntimeError("falha sintética")
                return "concluída"
            finally:
                release_resources(locks, ("recurso",))

        with self.assertRaisesRegex(RuntimeError, "falha sintética"):
            executar(1)
        # A retomada só avança porque a falha liberou o recurso.
        self.assertEqual(executar(2), "concluída")
        self.assertEqual(tentativas, [1, 2])
        self.assertTrue(locks["recurso"].acquire(timeout=0.1))
        locks["recurso"].release()

    def test_falha_na_aquisicao_parcial_libera_locks_anteriores(self) -> None:
        locks = {"a": threading.Lock(), "b": threading.Lock()}
        locks["b"].acquire()
        try:
            adquirido = acquire_resources(locks, ("b", "a"), timeout=0.03)
            self.assertFalse(adquirido)
            self.assertTrue(locks["a"].acquire(timeout=0.1))
            locks["a"].release()
        finally:
            locks["b"].release()


if __name__ == "__main__":
    unittest.main()
