import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class TestPP3(unittest.TestCase):
    def test_readme_aponta_instrucoes(self):
        self.assertIn("instrucoes-de-uso", (RAIZ / "README.md").read_text())

    def test_onboarding_e_cliente(self):
        self.assertTrue((RAIZ / "knowledge/processos/onboarding-agente.md").exists())
        self.assertTrue((RAIZ / "templates/projeto/docs/instrucoes-de-uso.md").exists())


if __name__ == "__main__":
    unittest.main()
