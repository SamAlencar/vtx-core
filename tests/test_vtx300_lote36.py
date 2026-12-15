"""Contrato da reconciliação da fila VTX-300, lote 36."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md"
)
LOTES_ANTERIORES = range(29, 36)


class TestVtx300Lote36(unittest.TestCase):
    def test_reconciliacao_preserva_limites_e_resultado(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        self.assertIn("9ee8f1cd359436866a3103047a9b721063779532", texto)
        self.assertIn("Novos registros de desenvolvimento elegíveis sem auditoria anterior identificados: **0**", texto)
        self.assertIn("Registros promovidos para curadoria completa: **0**", texto)
        self.assertIn("110 registros; 104 pendentes; 6 completos; 0 sem registro", texto)
        self.assertIn("VTX-010 permanece parcial e fora do escopo", texto)
        self.assertIn("Produtor não mescla.", texto)

        for lote in LOTES_ANTERIORES:
            with self.subTest(lote=lote):
                caminho = (
                    ROOT
                    / f"docs/evidencias/vtx-300-lote-{lote}-auditoria-curadoria-2026-12-15.md"
                )
                self.assertTrue(caminho.is_file(), caminho)

    def test_catalogo_mantem_contagem_e_pendencias(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        documentos = catalogo["documentos"]
        self.assertEqual(len(documentos), 110)
        self.assertEqual(
            sum(item.get("curadoria") == "pendente" for item in documentos), 104
        )
        self.assertEqual(sum("curadoria" not in item for item in documentos), 6)
        self.assertEqual(
            sum(item.get("curadoria") == "pendente" for item in documentos),
            104,
        )


if __name__ == "__main__":
    unittest.main()
