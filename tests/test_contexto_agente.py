import contextlib
import io
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from backlog_lib import carregar
from pacote_contexto import LIMITE_BYTES, main, pacote


class TestPacoteContexto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projeto, cls.dias = carregar(RAIZ / "backlog")
        cls.tarefas = cls.projeto["tarefas"]

    def test_tres_tarefas_reais_deterministicas_e_dentro_do_orcamento(self):
        # Três tarefas reais, de áreas distintas, com responsáveis do diário.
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
                    "Papel:",
                    "Entregável:",
                    "Aceite:",
                    "Dependências:",
                    "Exemplo parecido:",
                    "Recursos adotados:",
                    "Verificação:",
                    "Riscos A2:",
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

    def test_recusa_tarefa_inexistente(self):
        with self.assertRaisesRegex(SystemExit, "tarefa não encontrada"):
            pacote("VTX-999", [], "agente-orquestrador")

    def test_recusa_aceite_ausente(self):
        tarefa = self._tarefa_valida()
        tarefa["notas"] = "Origem: teste. Verificação: python -m unittest"
        with self.assertRaisesRegex(SystemExit, "sem aceite"):
            pacote(tarefa["id"], [tarefa], "agente-orquestrador")

    def test_recusa_papel_ausente(self):
        tarefa = self._tarefa_valida()
        with self.assertRaisesRegex(SystemExit, "sem papel"):
            pacote(tarefa["id"], [tarefa])

    def test_recusa_papel_sem_arquivo(self):
        tarefa = self._tarefa_valida()
        with self.assertRaisesRegex(SystemExit, "sem arquivo"):
            pacote(tarefa["id"], [tarefa], "agente-papel-inexistente")

    def test_recusa_verificacao_ausente(self):
        tarefa = self._tarefa_valida()
        tarefa["notas"] = "Origem: teste. Aceite: resultado verificável."
        with self.assertRaisesRegex(SystemExit, "sem comando de verificação"):
            pacote(tarefa["id"], [tarefa], "agente-orquestrador")

    def test_recusa_entregavel_ausente(self):
        tarefa = self._tarefa_valida()
        tarefa.pop("entregavel")
        with self.assertRaisesRegex(SystemExit, "sem entregável"):
            pacote(tarefa["id"], [tarefa], "agente-orquestrador")

    def test_recusa_dependencia_desconhecida(self):
        tarefa = self._tarefa_valida()
        tarefa["depende_de"] = ["VTX-999"]
        with self.assertRaisesRegex(SystemExit, "dependências ausentes"):
            pacote(tarefa["id"], [tarefa], "agente-orquestrador")

    def test_recusa_referencia_inexistente(self):
        tarefa = self._tarefa_valida()
        from pacote_contexto import DOCS_POR_AREA
        original = DOCS_POR_AREA["Processo"]
        DOCS_POR_AREA["Processo"] = ["knowledge/nao-existe.md"]
        try:
            with self.assertRaisesRegex(SystemExit, "referência inexistente"):
                pacote(tarefa["id"], [tarefa], "agente-orquestrador")
        finally:
            DOCS_POR_AREA["Processo"] = original

    def test_recusa_orcamento_excedido(self):
        tarefa = self._tarefa_valida()
        tarefa["notas"] += " Verificação: " + ("x" * (LIMITE_BYTES + 1))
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
