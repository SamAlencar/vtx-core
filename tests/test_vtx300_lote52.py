"""VTX-300 lote 52: referências equivalentes por caminho são detectadas."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote52(unittest.TestCase):
    def test_caminhos_distintos_para_o_mesmo_arquivo_sao_duplicidade(self):
        with tempfile.TemporaryDirectory() as temporario:
            root = Path(temporario) / "repositorio"
            (root / "knowledge").mkdir(parents=True)
            (root / "docs/sub").mkdir(parents=True)
            (root / "knowledge/guia.md").write_text(
                "Guia sintético.\n", encoding="utf-8"
            )
            (root / "docs/arquivo.md").write_text(
                "Referência sintética.\n", encoding="utf-8"
            )
            (root / "docs/outro.md").write_text(
                "Outra referência sintética.\n", encoding="utf-8"
            )
            catalogo = {
                "documentos": [
                    {
                        "caminho": "knowledge/guia.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 52",
                        "referencias": [
                            "docs/arquivo.md",
                            "docs/sub/../arquivo.md",
                            "docs/arquivo.md",
                            "docs/outro.md",
                        ],
                    }
                ]
            }
            erros = validar_documentos(catalogo, root=root)

        canonicas = [
            erro for erro in erros if "referência duplicada por destino" in erro
        ]
        textuais = [erro for erro in erros if "referência duplicada:" in erro]
        self.assertEqual(len(canonicas), 1, erros)
        self.assertEqual(
            canonicas[0],
            "knowledge/guia.md: referência duplicada por destino: "
            "docs/sub/../arquivo.md",
        )
        self.assertEqual(
            textuais,
            ["knowledge/guia.md: referência duplicada: docs/arquivo.md"],
        )
        self.assertFalse(any("referência quebrada" in erro for erro in erros), erros)
        self.assertFalse(
            any("referência duplicada por destino: docs/outro.md" in erro for erro in erros),
            erros,
        )


if __name__ == "__main__":
    unittest.main()
