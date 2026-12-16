"""VTX-300 lote 50: referências documentais duplicadas são reportadas."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote50(unittest.TestCase):
    def test_referencia_duplicada_e_reportada_e_referencia_posterior_processada(self):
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
            (root / "docs/outra-referencia.md").write_text(
                "Outra referência sintética.\n", encoding="utf-8"
            )

            catalogo = {
                "documentos": [
                    {
                        "caminho": "knowledge/guia.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 50",
                        "referencias": [
                            "docs/referencia.md",
                            "docs/referencia.md",
                            "docs/outra-referencia.md",
                        ],
                    }
                ]
            }
            erros = validar_documentos(catalogo, root=root)

        duplicadas = [
            erro for erro in erros if "referência duplicada" in erro
        ]
        self.assertEqual(len(duplicadas), 1, erros)
        self.assertIn(
            "referência duplicada: docs/referencia.md", duplicadas[0]
        )
        self.assertFalse(
            any("referência quebrada" in erro for erro in erros),
            erros,
        )
        self.assertFalse(
            any(
                "referência duplicada: docs/outra-referencia.md" in erro
                for erro in erros
            ),
            erros,
        )


if __name__ == "__main__":
    unittest.main()
