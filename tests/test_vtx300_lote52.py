"""VTX-300 lote 52: aliases de caminho para o mesmo destino são duplicados."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote52(unittest.TestCase):
    def test_aliases_canonicos_sao_duplicados_sem_afetar_outros_registros(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario) / "repositorio"
            (root / "knowledge").mkdir(parents=True)
            (root / "docs/sub").mkdir(parents=True)
            (root / "knowledge/guia-a.md").write_text(
                "Guia A.\\n", encoding="utf-8"
            )
            (root / "knowledge/guia-b.md").write_text(
                "Guia B.\\n", encoding="utf-8"
            )
            (root / "docs/referencia.md").write_text(
                "Referência.\\n", encoding="utf-8"
            )
            (root / "docs/outra.md").write_text(
                "Outra referência.\\n", encoding="utf-8"
            )
            catalogo = {
                "documentos": [
                    {
                        "caminho": "knowledge/guia-a.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 52",
                        "referencias": [
                            "docs/referencia.md",
                            "docs/sub/../referencia.md",
                            "docs/outra.md",
                        ],
                    },
                    {
                        "caminho": "knowledge/guia-b.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 52",
                        "referencias": ["docs/referencia.md"],
                    },
                ]
            }
            erros = validar_documentos(catalogo, root=root)

        duplicadas = [erro for erro in erros if "referência duplicada" in erro]
        self.assertEqual(len(duplicadas), 1, erros)
        self.assertIn(
            "knowledge/guia-a.md: referência duplicada: docs/sub/../referencia.md",
            duplicadas[0],
        )
        self.assertFalse(any("referência quebrada" in erro for erro in erros), erros)
        self.assertFalse(
            any("knowledge/guia-b.md: referência duplicada" in erro for erro in erros),
            erros,
        )


if __name__ == "__main__":
    unittest.main()
