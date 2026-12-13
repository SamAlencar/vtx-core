import contextlib
import io
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from backlog_lib import carregar
from pacote_contexto import LIMITE_BYTES, main, pacote


class TestContextoAgente(unittest.TestCase):
    def test_cartao_curto_e_completo(self):
        texto = (RAIZ / "knowledge/processos/cartao-de-partida.md").read_text()
        # Em tokenizadores byte-level, a quantidade de tokens nunca excede
        # a quantidade de bytes UTF-8. O limite de bytes é um teto conservador.
        self.assertLessEqual(len(texto.encode("utf-8")), 2000)
        for termo in ["A2", "A3", "pacote_contexto", "veredito"]:
            self.assertIn(termo, texto)


    def test_partida_sem_historico_orienta_proximo_passo_e_verificacao(self):
        import contextlib
        import io

        from pacote_contexto import main

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["pacote_contexto.py", "VTX-263"])
        pacote_real = buf.getvalue()
        for termo in (
            "VTX-263",
            "Papel:",
            "Entregável:",
            "Aceite:",
            "Dependências:",
            "Verificação:",
            "Riscos A2:",
            "cartao-de-partida",
            "capacidade-e-escalacao",
        ):
            self.assertIn(termo, pacote_real)

        cartao = (RAIZ / "knowledge/processos/cartao-de-partida.md").read_text()
        for instrucao in (
            "python scripts/proxima_tarefa.py",
            "python scripts/pacote_contexto.py",
            "A2 pare e peça ao Samuel",
            "A3 nunca faça",
            "CI verde e veredito",
        ):
            self.assertIn(instrucao, cartao)

    def test_pacote_monta_tarefa_e_dependencias(self):
        tarefas = [
            {"id": "VTX-1", "titulo": "base", "status": "concluído"},
            {"id": "VTX-2", "titulo": "seguinte", "status": "a fazer",
             "prioridade": 1, "entregavel": "x.md",
             "depende_de": ["VTX-1"], "area": "Templates",
             "notas": "Origem. Aceite: teste verde. Verificação: python -m unittest discover -s tests -v.",
             "responsavel": "agente-orquestrador"},
        ]
        saida = pacote("VTX-2", tarefas)
        self.assertIn("VTX-1 (concluído)", saida)
        self.assertIn("cartao-de-partida", saida)

    def test_pacote_recusa_id_inexistente(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-999", [])

    def test_main_contra_backlog_real(self):
        import contextlib
        import io

        from pacote_contexto import main
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["pacote_contexto.py", "VTX-263"])
        self.assertIn("Aceite:", buf.getvalue())
        self.assertIn("capacidade-e-escalacao", buf.getvalue())
        for tid in ["VTX-263", "VTX-264", "VTX-265", "VTX-271"]:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main(["pacote_contexto.py", tid])
            for linha in buf.getvalue().splitlines():
                if linha.startswith("- "):
                    self.assertTrue((RAIZ / linha[2:]).exists(), linha)

    def test_matriz_e_memoria_existem(self):
        for nome in ["capacidade-e-escalacao.md", "memoria-de-projeto.md"]:
            self.assertTrue((RAIZ / "knowledge/processos" / nome).exists(), nome)



class TestRoteamento(unittest.TestCase):
    def test_roteiro_do_index_valido(self):
        sys.path.insert(0, str(RAIZ / "scripts"))
        from validar_roteamento import validar
        texto = (RAIZ / "knowledge/INDEX.md").read_text()
        # documentos citados existem no repositório real; aqui conferimos a seção
        self.assertIn("## Roteiro por intenção", texto)
        erros = validar(texto, RAIZ / "knowledge")
        self.assertEqual(erros, [])
        erros = validar("## Roteiro por intenção\n[x](nao-existe.md)\n| # |",
                         RAIZ / "knowledge")
        self.assertEqual(len(erros), 1)


class TestPapel(unittest.TestCase):
    def test_sem_papel_recusa(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-1", [{"id": "VTX-1", "notas": "Aceite: x"}])

    def test_papel_sem_arquivo_recusa(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-1", [{"id": "VTX-1", "notas": "Aceite: x",
                              "responsavel": "agente-dba"}])

    def test_sem_entregavel_recusa(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-1", [{"id": "VTX-1", "notas": "Aceite: x",
                              "responsavel": "agente-orquestrador"}])

    def test_papel_mapeia_para_arquivo(self):
        saida = pacote("VTX-1", [{"id": "VTX-1", "area": "Processo",
                                  "notas": "Aceite: x. Verificação: python -m unittest",
                                  "entregavel": "x.md",
                                  "responsavel": "agente-orquestrador"}])
        self.assertIn("agents/orquestrador.md", saida)
        self.assertIn("Verificação: python scripts/verificar_links.py", saida)


if __name__ == "__main__":
    unittest.main()



class TestPacoteContextoCompleto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projeto, cls.dias = carregar(RAIZ / "backlog")
        cls.tarefas = cls.projeto["tarefas"]

    def test_tres_tarefas_reais_deterministicas_e_dentro_do_orcamento(self):
        responsaveis = {
            "VTX-263": "agente-orquestrador",
            "VTX-265": "agente-orquestrador",
            "VTX-271": "agente-orquestrador",
        }
        for tarefa_id, papel in responsaveis.items():
            with self.subTest(tarefa=tarefa_id):
                primeira = pacote(tarefa_id, self.tarefas, papel)
                segunda = pacote(tarefa_id, self.tarefas, papel)
                self.assertEqual(primeira, segunda)
                self.assertLessEqual(len(primeira.encode("utf-8")), LIMITE_BYTES)
                for campo in (
                    "Papel:", "Entregável:", "Aceite:", "Dependências:",
                    "Exemplo parecido:", "Recursos adotados:", "Verificação:", "Riscos A2:",
                ):
                    self.assertIn(campo, primeira)
                for linha in primeira.splitlines():
                    if linha.startswith("- "):
                        self.assertTrue((RAIZ / linha[2:]).is_file(), linha)

    def test_cli_gera_pacote_da_tarefa_em_andamento(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            main(["pacote_contexto.py", "VTX-264"])
        self.assertIn("VTX-264", saida.getvalue())
        self.assertIn("Verificação:", saida.getvalue())

    def test_recusa_verificacao_ausente(self):
        tarefa = self._tarefa_valida()
        tarefa["notas"] = "Origem: teste. Aceite: resultado verificável."
        with self.assertRaisesRegex(SystemExit, "sem comando de verificação"):
            pacote(tarefa["id"], [tarefa], "agente-orquestrador")

    def test_recusa_aceite_ausente(self):
        tarefa = self._tarefa_valida()
        tarefa["notas"] = "Origem: teste. Verificação: python -m unittest"
        with self.assertRaisesRegex(SystemExit, "sem aceite"):
            pacote(tarefa["id"], [tarefa], "agente-orquestrador")

    def test_recusa_orcamento_excedido(self):
        tarefa = self._tarefa_valida()
        tarefa["notas"] = "Aceite: " + ("x" * (LIMITE_BYTES + 1)) + " Verificação: python -m unittest"
        with self.assertRaisesRegex(SystemExit, "excede"):
            pacote(tarefa["id"], [tarefa], "agente-orquestrador")

    @staticmethod
    def _tarefa_valida():
        return {
            "id": "VTX-TESTE",
            "titulo": "tarefa de teste",
            "area": "Processo",
            "entregavel": "knowledge/processos/cartao-de-partida.md",
            "notas": (
                "Origem: teste. Aceite: resultado verificável. "
                "Verificação: python -m unittest discover -s tests -v"
            ),
        }


if __name__ == "__main__":
    unittest.main()
