import unittest

from scripts.ciclo_vida_agentes import (
    CicloVidaTarefa,
    ConflitoIdempotencia,
    Estado,
    TransicaoInvalida,
)


class TestCicloVidaAgentes(unittest.TestCase):
    def emitir(self, tarefa, evento, ator, numero):
        return tarefa.aplicar(evento, event_id=f"evt-{numero}", ator=ator)

    def test_caminho_normal_com_transferencia_e_conclusao(self):
        tarefa = CicloVidaTarefa()
        passos = [
            ("iniciar", "executor", Estado.EM_EXECUCAO),
            ("transferir", "emissor", Estado.AGUARDANDO_ACEITE),
            ("aceitar", "receptor", Estado.EM_EXECUCAO),
            ("concluir", "executor", Estado.CONCLUIDA),
        ]
        for numero, (evento, ator, esperado) in enumerate(passos, start=1):
            with self.subTest(evento=evento):
                self.assertEqual(
                    self.emitir(tarefa, evento, ator, numero),
                    esperado,
                )

    def test_rejeicao_devolve_ao_emissor_que_corrige_e_reenvia(self):
        tarefa = CicloVidaTarefa(Estado.EM_EXECUCAO)
        passos = [
            ("transferir", "emissor", Estado.AGUARDANDO_ACEITE),
            ("rejeitar", "receptor", Estado.REJEITADA),
            ("corrigir", "emissor", Estado.EM_EXECUCAO),
            ("transferir", "emissor", Estado.AGUARDANDO_ACEITE),
        ]
        for numero, (evento, ator, esperado) in enumerate(passos, start=1):
            self.assertEqual(
                self.emitir(tarefa, evento, ator, numero),
                esperado,
            )

    def test_cancelamento_e_terminal(self):
        tarefa = CicloVidaTarefa(Estado.EM_EXECUCAO)
        self.assertEqual(
            self.emitir(tarefa, "cancelar", "responsavel", 1),
            Estado.CANCELADA,
        )
        with self.assertRaises(TransicaoInvalida):
            self.emitir(tarefa, "iniciar", "executor", 2)

    def test_suspensao_e_retomada_preservam_mesma_execucao(self):
        tarefa = CicloVidaTarefa(Estado.EM_EXECUCAO)
        self.assertEqual(
            self.emitir(tarefa, "suspender", "executor", 1),
            Estado.SUSPENSA,
        )
        self.assertEqual(
            self.emitir(tarefa, "retomar", "responsavel", 2),
            Estado.EM_EXECUCAO,
        )

    def test_replay_do_mesmo_evento_e_idempotente_apos_avanco(self):
        tarefa = CicloVidaTarefa()
        primeira = self.emitir(tarefa, "iniciar", "executor", 1)
        self.emitir(tarefa, "suspender", "executor", 2)
        replay = self.emitir(tarefa, "iniciar", "executor", 1)
        self.assertEqual(primeira, Estado.EM_EXECUCAO)
        self.assertEqual(replay, Estado.SUSPENSA)
        self.assertEqual(tarefa.estado, Estado.SUSPENSA)

    def test_reutilizacao_de_event_id_com_outro_conteudo_falha(self):
        tarefa = CicloVidaTarefa()
        self.emitir(tarefa, "iniciar", "executor", 1)
        with self.assertRaises(ConflitoIdempotencia):
            tarefa.aplicar("cancelar", event_id="evt-1", ator="responsavel")
        self.assertEqual(tarefa.estado, Estado.EM_EXECUCAO)

    def test_transicao_invalida_nao_altera_estado(self):
        tarefa = CicloVidaTarefa()
        with self.assertRaises(TransicaoInvalida):
            self.emitir(tarefa, "aceitar", "receptor", 1)
        self.assertEqual(tarefa.estado, Estado.CRIADA)

    def test_ator_nao_autorizado_nao_altera_estado(self):
        tarefa = CicloVidaTarefa(Estado.AGUARDANDO_ACEITE)
        with self.assertRaises(TransicaoInvalida):
            self.emitir(tarefa, "aceitar", "emissor", 1)
        self.assertEqual(tarefa.estado, Estado.AGUARDANDO_ACEITE)

    def test_estado_inicial_invalido_falha_fechado(self):
        with self.assertRaises(TransicaoInvalida):
            CicloVidaTarefa("inexistente")  # type: ignore[arg-type]

    def test_concluida_e_terminal(self):
        tarefa = CicloVidaTarefa(Estado.EM_EXECUCAO)
        self.emitir(tarefa, "concluir", "executor", 1)
        with self.assertRaises(TransicaoInvalida):
            self.emitir(tarefa, "retomar", "executor", 2)
        self.assertEqual(tarefa.estado, Estado.CONCLUIDA)

    def test_cancelamento_de_criada_e_de_suspensa(self):
        for inicial in (Estado.CRIADA, Estado.SUSPENSA):
            with self.subTest(inicial=inicial):
                tarefa = CicloVidaTarefa(inicial)
                self.assertEqual(
                    self.emitir(tarefa, "cancelar", "responsavel", 1),
                    Estado.CANCELADA,
                )

    def test_retomada_pelo_executor(self):
        tarefa = CicloVidaTarefa(Estado.SUSPENSA)
        self.assertEqual(
            self.emitir(tarefa, "retomar", "executor", 1),
            Estado.EM_EXECUCAO,
        )

    def test_falha_nao_consome_event_id(self):
        tarefa = CicloVidaTarefa()
        with self.assertRaises(TransicaoInvalida):
            self.emitir(tarefa, "aceitar", "receptor", 1)
        self.assertEqual(
            self.emitir(tarefa, "iniciar", "executor", 1),
            Estado.EM_EXECUCAO,
        )

    def test_event_id_vazio_falha_sem_mutacao(self):
        tarefa = CicloVidaTarefa()
        with self.assertRaises(ValueError):
            tarefa.aplicar("iniciar", event_id=" ", ator="executor")
        self.assertEqual(tarefa.estado, Estado.CRIADA)


if __name__ == "__main__":
    unittest.main()
