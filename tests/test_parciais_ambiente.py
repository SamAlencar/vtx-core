import sys
import unittest
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from validar_memoria import validar


class TestParciaisAmbiente(unittest.TestCase):
    def test_memoria_vencida_e_sem_data(self):
        hoje = date(2026, 12, 12)
        self.assertTrue(validar(["sem data aqui"], hoje))
        self.assertTrue(validar(["2020-01-01 | decision | antiga"], hoje))
        self.assertEqual(validar(["2026-12-01 | decision | nova"], hoje), [])

    def test_prompt_cliente_e_geridos(self):
        self.assertTrue((RAIZ / "templates/projeto/.github/prompts/buscar-repositorio.prompt.md").exists())
        self.assertIn("buscar-repositorio", (RAIZ / "scripts/sincronizar_regras.py").read_text())

    def test_capacidade_tarefas_reais(self):
        texto = (RAIZ / "knowledge/processos/capacidade-e-escalacao.md").read_text()
        self.assertIn("Tarefas reais classificadas", texto)


if __name__ == "__main__":
    unittest.main()
