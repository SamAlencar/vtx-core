import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/engenharia/ia/medicao-tokens-byok.md"
MEDICAO = ROOT / "templates/web-next/src/agentes/harness/medicao.ts"
BYOK = ROOT / "templates/web-next/src/agentes/harness/chaves-byok.ts"
TESTE = ROOT / "templates/web-next/tests/unit/medicao-byok.test.ts"


class TestMedicaoTokensByokDoc(unittest.TestCase):
    def test_documento_descreve_escopo_e_limites_reais(self):
        texto = DOC.read_text(encoding="utf-8").lower()
        for termo in (
            "modelo de dados",
            "reserva atomicamente",
            "cobrança automática",
            "aes-256-gcm",
            "byok_master_key",
            "persistência concorrente",
            "não comprovam persistência concorrente",
            "referência opaca",
            "campo extra",
            "inequívoca",
            "padding excessivo",
        ):
            self.assertIn(termo, texto)

    def test_documento_aponta_para_implementacao_e_teste(self):
        self.assertIn("export function reservarFranquia", MEDICAO.read_text(encoding="utf-8"))
        self.assertIn("export function cifrarChaveByok", BYOK.read_text(encoding="utf-8"))
        self.assertIn("export function referenciaOpaca", MEDICAO.read_text(encoding="utf-8"))
        self.assertIn("recusarCamposExtras", BYOK.read_text(encoding="utf-8"))
        self.assertIn("cifra e decifra", TESTE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
