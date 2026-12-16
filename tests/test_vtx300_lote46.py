"""VTX-300 lote 46: continuidade após registros inválidos."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote46(unittest.TestCase):
    def test_registro_invalido_nao_interrompe_validacao_dos_seguros(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario)
            (root / "knowledge").mkdir()
            (root / "docs").mkdir()
            (root / "knowledge/guia.md").write_text("Guia sintético.\n", encoding="utf-8")
            (root / "docs/referencia.md").write_text("Referência sintética.\n", encoding="utf-8")

            catalogo = {
                "documentos": [
                    None,
                    "registro sem objeto",
                    {
                        "caminho": "knowledge/guia.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 46",
                        "referencias": ["docs/referencia.md"],
                    },
                ]
            }

            erros = validar_documentos(catalogo, root=root)

        self.assertIn("documentos[0]: registro deve ser objeto", erros)
        self.assertIn("documentos[1]: registro deve ser objeto", erros)
        self.assertFalse(
            any("knowledge/guia.md" in erro for erro in erros),
            erros,
        )


if __name__ == "__main__":
    unittest.main()
