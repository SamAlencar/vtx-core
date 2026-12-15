"""VTX-300 lote 49: referências devem apontar para arquivos, não diretórios."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote49(unittest.TestCase):
    def test_referencia_a_diretorio_e_rejeitada_e_arquivo_posterior_e_processado(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario) / "repositorio"
            (root / "knowledge").mkdir(parents=True)
            (root / "docs/pasta-referencia").mkdir(parents=True)
            (root / "docs/arquivo-valido.md").write_text(
                "Documento sintético.\n", encoding="utf-8"
            )
            (root / "knowledge/guia.md").write_text(
                "Guia sintético.\n", encoding="utf-8"
            )

            catalogo = {
                "documentos": [
                    {
                        "caminho": "knowledge/guia.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 49",
                        "referencias": [
                            "docs/pasta-referencia",
                            "docs/arquivo-valido.md",
                        ],
                    }
                ]
            }
            erros = validar_documentos(catalogo, root=root)

        quebradas = [
            erro for erro in erros if "referência quebrada" in erro
        ]
        self.assertEqual(len(quebradas), 1, erros)
        self.assertIn("referência quebrada: docs/pasta-referencia", quebradas[0])
        self.assertFalse(
            any(
                "referência quebrada: docs/arquivo-valido.md" in erro
                for erro in erros
            ),
            erros,
        )


if __name__ == "__main__":
    unittest.main()
