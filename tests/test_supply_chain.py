import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from validar_supply_chain import validar  # noqa: E402


class TestSupplyChain(unittest.TestCase):
    def test_documento_existe(self):
        texto = (RAIZ / "knowledge/seguranca/supply-chain.md").read_text()
        for termo in ["SBOM", "NOTICE", "pin", "A2"]:
            self.assertIn(termo, texto)

    def test_recusa_latest(self):
        self.assertTrue(validar("use latest"))
        self.assertEqual(validar("versão exata"), [])


if __name__ == "__main__":
    unittest.main()
