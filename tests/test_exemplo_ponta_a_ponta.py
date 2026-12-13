import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class TestExemplo(unittest.TestCase):
    def test_exemplo_registrado(self):
        texto = (RAIZ / "knowledge/engenharia/golden-paths.md").read_text()
        self.assertIn("Exemplo ponta a ponta", texto)
        self.assertIn("ruff e suíte antes de cada push", texto)


if __name__ == "__main__":
    unittest.main()
