"""Contrato da retificação de proveniência da VTX-300, lote 37."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CAMINHO = "knowledge/ferramentas/versoes-pinadas.md"
RELATORIO = (
    ROOT
    / "docs/evidencias/vtx-300-lote-37-proveniencia-versoes-pinadas-2026-12-15.md"
)
SHAS_CORRETOS = (
    "02162b3412a1508e1310c2cb5e8530868ba3b578",
    "ae6adbd0df4e6fbe4a8c033148142e89b909c4e2",
    "8341b608f2390a29ab87ba3d90ce34b7979391b5",
)
SHA_INCORRETO = "f897301d8b47afdb590a838c7e976735df1e7a58"


class TestVtx300Lote37(unittest.TestCase):
    def test_catalogo_aponta_para_commits_que_alteraram_o_arquivo(self):
        texto = (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        catalogo = yaml.safe_load(texto)
        registros = [
            item for item in catalogo["documentos"] if item["caminho"] == CAMINHO
        ]
        self.assertEqual(len(registros), 1)
        # Promovido no lote 55 com evidência formal da VTX-276; a
        # proveniência dos commits segue no relatório do lote 37.
        self.assertNotIn("curadoria", registros[0])
        self.assertEqual(registros[0]["maturidade"], "experimental")
        self.assertIn("lote 55", registros[0]["evidencia"])
        for sha in SHAS_CORRETOS:
            with self.subTest(sha=sha):
                self.assertIn(sha, RELATORIO.read_text(encoding="utf-8"))
        self.assertNotIn(SHA_INCORRETO, registros[0]["evidencia"])

    def test_relatorio_documenta_correcao_e_limites(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for sha in SHAS_CORRETOS:
            with self.subTest(sha=sha):
                self.assertIn(sha, texto)
        self.assertIn(SHA_INCORRETO, texto)
        self.assertIn("não altera o documento", texto)
        contagem = "**110 registros; 104 pendentes; 6 completos; 0 sem registro**"
        self.assertIn(contagem, texto)
        self.assertIn("VTX-010 permanece parcial e fora do escopo", texto)
        self.assertIn("Produtor não mescla.", texto)


if __name__ == "__main__":
    unittest.main()
