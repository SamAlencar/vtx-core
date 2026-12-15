"""VTX-300 lote 47: entradas inválidas na lista de referências."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote47(unittest.TestCase):
    def test_referencias_invalidas_sao_reportadas_e_lista_prossegue(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            (raiz / "knowledge").mkdir()
            (raiz / "docs").mkdir()
            (raiz / "knowledge/guia.md").write_text(
                "Guia sintético.\\n", encoding="utf-8"
            )
            (raiz / "docs/referencia.md").write_text(
                "Referência sintética.\\n", encoding="utf-8"
            )

            catalogo = {
                "documentos": [
                    {
                        "caminho": "knowledge/guia.md",
                        "tipo": "guia",
                        "curadoria": "pendente",
                        "evidencia": "fixture sintético do lote 47",
                        "referencias": [
                            None,
                            "   ",
                            7,
                            "docs/referencia.md",
                        ],
                    }
                ]
            }

            erros = validar_documentos(catalogo, root=raiz)

        self.assertEqual(
            sum("referência inválida" in erro for erro in erros), 3, erros
        )
        self.assertFalse(
            any("referência quebrada" in erro for erro in erros), erros
        )
        self.assertFalse(
            any("referência fora do repositório" in erro for erro in erros),
            erros,
        )


if __name__ == "__main__":
    unittest.main()
