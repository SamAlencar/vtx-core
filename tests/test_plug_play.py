import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from partida import diagnosticar  # noqa: E402


class TestPlugPlay(unittest.TestCase):
    def test_partida_no_repositorio(self):
        self.assertEqual(diagnosticar(RAIZ), [])

    def test_partida_pasta_vazia(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(len(diagnosticar(Path(tmp))), 5)

    def test_roteador_e_mapa(self):
        self.assertIn("revisor", (RAIZ / "knowledge/processos/roteador-de-papel.md").read_text())
        self.assertIn("Bitwarden", (RAIZ / "knowledge/operacao/contas-e-acessos.md").read_text())


if __name__ == "__main__":
    unittest.main()
