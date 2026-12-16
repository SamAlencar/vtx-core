"""VTX-300 lote 52: aliases de caminho para o mesmo arquivo são detectados."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote52(unittest.TestCase):
    def _catalogo(self, referencias):
        return {
            "documentos": [
                {
                    "caminho": "knowledge/guia.md",
                    "tipo": "guia",
                    "curadoria": "pendente",
                    "evidencia": "fixture sintético do lote 52",
                    "referencias": referencias,
                }
            ]
        }

    def test_caminhos_normalizados_para_mesmo_arquivo_sao_duplicados(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario)
            (root / "knowledge").mkdir()
            (root / "docs").mkdir()
            (root / "knowledge/guia.md").write_text(
                "Guia sintético.\n", encoding="utf-8"
            )
            (root / "docs/referencia.md").write_text(
                "Referência sintética.\n", encoding="utf-8"
            )

            erros = validar_documentos(
                self._catalogo(
                    ["docs/referencia.md", "docs/../docs/referencia.md"]
                ),
                root=root,
            )

        equivalentes = [
            erro for erro in erros if "referência equivalente duplicada" in erro
        ]
        self.assertEqual(len(equivalentes), 1, erros)
        self.assertIn("docs/../docs/referencia.md", equivalentes[0])
        self.assertIn("docs/referencia.md", equivalentes[0])
        self.assertFalse(any("referência quebrada" in erro for erro in erros), erros)

    def test_link_simbolico_interno_e_rejeitado_como_alias_e_prossegue(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario)
            (root / "knowledge").mkdir()
            (root / "docs").mkdir()
            (root / "knowledge/guia.md").write_text(
                "Guia sintético.\n", encoding="utf-8"
            )
            (root / "docs/referencia.md").write_text(
                "Referência sintética.\n", encoding="utf-8"
            )
            alias = root / "docs/atalho.md"
            try:
                alias.symlink_to(root / "docs/referencia.md")
            except (NotImplementedError, OSError) as erro:
                self.skipTest(f"links simbólicos indisponíveis: {erro}")

            erros = validar_documentos(
                self._catalogo(
                    ["docs/referencia.md", "docs/atalho.md"]
                ),
                root=root,
            )

        equivalentes = [
            erro for erro in erros if "referência equivalente duplicada" in erro
        ]
        self.assertEqual(len(equivalentes), 1, erros)
        self.assertIn("docs/atalho.md", equivalentes[0])
        self.assertIn("docs/referencia.md", equivalentes[0])
        self.assertFalse(any("referência quebrada" in erro for erro in erros), erros)


if __name__ == "__main__":
    unittest.main()
