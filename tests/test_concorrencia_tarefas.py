"""Testes determinísticos das filas e dos bloqueios locais."""

import time
import unittest
from threading import Barrier, Lock, Thread

from scripts.concorrencia_tarefas import FilaPrioridade, GerenciadorRecursos


class TestFilaPrioridade(unittest.TestCase):
    def test_ordena_prioridade_e_preserva_ordem_de_empate(self):
        fila = FilaPrioridade()
        fila.adicionar("tardia", 20)
        fila.adicionar("primeira-igual", 10)
        fila.adicionar("urgente", 1)
        fila.adicionar("segunda-igual", 10)

        self.assertEqual(
            [fila.retirar(), fila.retirar(), fila.retirar(), fila.retirar()],
            ["urgente", "primeira-igual", "segunda-igual", "tardia"],
        )
        self.assertIsNone(fila.retirar())
        self.assertEqual(len(fila), 0)

    def test_impede_id_duplicado_enquanto_enfileirado(self):
        fila = FilaPrioridade()
        fila.adicionar("VTX-297", 1)
        with self.assertRaises(ValueError):
            fila.adicionar("VTX-297", 2)
        self.assertEqual(fila.retirar(), "VTX-297")
        fila.adicionar("VTX-297", 2)
        self.assertEqual(fila.retirar(), "VTX-297")

    def test_rejeita_entradas_invalidas(self):
        fila = FilaPrioridade()
        with self.assertRaises(ValueError):
            fila.adicionar("", 1)
        with self.assertRaises(ValueError):
            fila.adicionar("tarefa", True)


class TestGerenciadorRecursos(unittest.TestCase):
    def test_recurso_exclusivo_impede_execucao_simultanea(self):
        gerente = GerenciadorRecursos()
        inicio = Barrier(3)
        guarda = Lock()
        ativos = 0
        pico = 0
        concluidos = []

        def trabalhador(numero):
            nonlocal ativos, pico
            inicio.wait()
            with gerente.ocupar("recurso-compartilhado", timeout=2):
                with guarda:
                    ativos += 1
                    pico = max(pico, ativos)
                time.sleep(0.02)
                with guarda:
                    ativos -= 1
                    concluidos.append(numero)

        threads = [Thread(target=trabalhador, args=(n,)) for n in range(3)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=3)

        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertEqual(pico, 1)
        self.assertEqual(sorted(concluidos), [0, 1, 2])

    def test_timeout_nao_entrega_recurso_ocupado(self):
        gerente = GerenciadorRecursos()
        with gerente.ocupar("recurso"):
            with self.assertRaises(TimeoutError):
                with gerente.ocupar("recurso", timeout=0.01):
                    self.fail("o recurso ocupado não deveria ser entregue")

    def test_falha_libera_lock_para_retomada(self):
        gerente = GerenciadorRecursos()
        with self.assertRaisesRegex(RuntimeError, "falha simulada"):
            with gerente.ocupar("recurso", timeout=0.1):
                raise RuntimeError("falha simulada")

        with gerente.ocupar("recurso", timeout=0.1):
            retomado = True
        self.assertTrue(retomado)

    def test_recursos_distintos_nao_se_bloqueiam(self):
        gerente = GerenciadorRecursos()
        with gerente.ocupar("recurso-a"):
            with gerente.ocupar("recurso-b", timeout=0.01):
                adquirido = True
        self.assertTrue(adquirido)

    def test_valida_recurso_e_timeout(self):
        gerente = GerenciadorRecursos()
        with self.assertRaises(ValueError):
            with gerente.ocupar(" "):
                pass
        with self.assertRaises(ValueError):
            with gerente.ocupar("recurso", timeout=-1):
                pass


if __name__ == "__main__":
    unittest.main()
