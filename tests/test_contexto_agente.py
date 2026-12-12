import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from pacote_contexto import pacote  # noqa: E402


class TestContextoAgente(unittest.TestCase):
    def test_cartao_curto_e_completo(self):
        texto = (RAIZ / "knowledge/processos/cartao-de-partida.md").read_text()
        self.assertLess(len(texto), 6000)
        for termo in ["A2", "A3", "pacote_contexto", "veredito"]:
            self.assertIn(termo, texto)

    def test_pacote_monta_tarefa_e_dependencias(self):
        tarefas = [
            {"id": "VTX-1", "titulo": "base", "status": "concluído"},
            {"id": "VTX-2", "titulo": "seguinte", "status": "a fazer",
             "prioridade": 1, "entregavel": "x.md", "aceite": "teste",
             "depende_de": ["VTX-1"], "area": "Templates"},
        ]
        saida = pacote("VTX-2", tarefas)
        self.assertIn("VTX-1 (concluído)", saida)
        self.assertIn("cartao-de-partida", saida)

    def test_pacote_recusa_id_inexistente(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-999", [])

    def test_main_contra_backlog_real(self):
        from backlog_lib import carregar
        projeto, _dias = carregar(RAIZ / "backlog")
        primeira = projeto["tarefas"][0]["id"]
        saida = pacote(primeira, projeto["tarefas"])
        self.assertIn(primeira, saida)

    def test_matriz_e_memoria_existem(self):
        for nome in ["matriz-capacidade.md", "memoria-de-projeto.md"]:
            self.assertTrue((RAIZ / "knowledge/processos" / nome).exists(), nome)


if __name__ == "__main__":
    unittest.main()
