import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from doctor import diagnosticar  # noqa: E402


class TestQualidadeExemplos(unittest.TestCase):
    def test_doctor_ambiente_real(self):
        self.assertEqual(diagnosticar(), [])

    def test_documentos_existem(self):
        for nome in ["golden-paths.md", "verificacao-rapida.md", "evals-de-ambiente.md"]:
            self.assertTrue((RAIZ / "knowledge/engenharia" / nome).exists(), nome)


if __name__ == "__main__":
    unittest.main()
