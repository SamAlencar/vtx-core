"""Regressão da regra de seleção de tarefa no onboarding VTX-283."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestSelecaoTarefaOnboarding(unittest.TestCase):
    def test_cartao_e_instrucoes_reservam_selecao_ao_orquestrador(self):
        cartao = (ROOT / "knowledge/processos/cartao-de-partida.md").read_text(
            encoding="utf-8"
        )
        instrucoes = (ROOT / "docs/instrucoes-de-uso.md").read_text(encoding="utf-8")

        regra = "não execute esse script para se autoatribuir"
        self.assertIn("triagem e a seleção no backlog cabem ao Orquestrador", cartao)
        self.assertIn("python scripts/proxima_tarefa.py", cartao)
        self.assertIn(regra, cartao)
        self.assertIn("triagem e a seleção no backlog cabem ao Orquestrador", instrucoes)
        self.assertIn("python scripts/proxima_tarefa.py", instrucoes)
        self.assertIn("nem execute o script para se autoatribuir uma tarefa", instrucoes)


if __name__ == "__main__":
    unittest.main()
