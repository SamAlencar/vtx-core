import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from doctor import diagnosticar  # noqa: E402


class TestPP4(unittest.TestCase):
    def test_doctor_pasta_vazia(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            problemas = diagnosticar(Path(tmp))
            self.assertTrue(any("instrucoes" in p for p in problemas))

    def test_documentos(self):
        self.assertTrue((RAIZ / "knowledge/processos/metricas-software-house.md").exists())
        self.assertTrue((RAIZ / "knowledge/processos/reducao-de-aprovacoes.md").exists())


if __name__ == "__main__":
    unittest.main()
