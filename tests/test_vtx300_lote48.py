"""VTX-300 lote 48: referências simbólicas respeitam a raiz do repositório."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote48(unittest.TestCase):
    def test_referencia_simbolica_externa_e_rejeitada_e_interna_e_aceita(self):
        with tempfile.TemporaryDirectory() as temporario:
            base = Path(temporario)
            root = base / "repositorio"
            (root / "knowledge").mkdir(parents=True)
            (root / "docs").mkdir()
            (root / "knowledge/guia.md").write_text(
                "Guia sintético.\\n", encoding="utf-8"
            )
            (root / "docs/alvo-interno.md").write_text(
                "Alvo interno sintético.\\n", encoding="utf-8"
            )
            (base / "alvo-externo.md").write_text(
                "Alvo externo sintético.\\n", encoding="utf-8"
            )
            (root / "docs/referencia-interna.md").symlink_to(
                root / "docs/alvo-interno.md"
            )
            (root / "docs/referencia-externa.md").symlink_to(
                base / "alvo-externo.md"
            )

            catalogo = {
                "documentos": [
                    {
                        "caminho": "knowledge/guia.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 48",
                        "referencias": [
                            "docs/referencia-interna.md",
                            "docs/referencia-externa.md",
                        ],
                    }
                ]
            }
            erros = validar_documentos(catalogo, root=root)

        self.assertEqual(
            sum("referência fora do repositório" in erro for erro in erros),
            1,
            erros,
        )
        self.assertTrue(
            any(
                "referência fora do repositório: docs/referencia-externa.md" in erro
                for erro in erros
            ),
            erros,
        )
        self.assertFalse(
            any(
                "referência fora do repositório: docs/referencia-interna.md" in erro
                for erro in erros
            ),
            erros,
        )
        self.assertFalse(
            any("referência quebrada" in erro for erro in erros),
            erros,
        )


if __name__ == "__main__":
    unittest.main()
