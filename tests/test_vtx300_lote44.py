"""VTX-300 lote 44: validar o tipo da coleção de referências."""

import tempfile
import unittest
from pathlib import Path

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote44(unittest.TestCase):
    def test_referencias_com_tipo_invalido_geram_achado_sem_interromper(self):
        casos = (None, "knowledge/arquivo.md", {"principal": "knowledge/arquivo.md"}, 7)
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            for referencias in casos:
                with self.subTest(referencias=referencias):
                    catalogo = {
                        "documentos": [
                            {
                                "caminho": "knowledge/exemplo.md",
                                "tipo": "guia",
                                "curadoria": "pendente",
                                "evidencia": "origem sintética para teste",
                                "referencias": referencias,
                            }
                        ]
                    }
                    erros = validar_documentos(catalogo, root=raiz)
                    self.assertIn(
                        "knowledge/exemplo.md: referências devem ser uma lista",
                        erros,
                    )
                    self.assertIn(
                        "knowledge/exemplo.md: curadoria pendente sem referências",
                        erros,
                    )


if __name__ == "__main__":
    unittest.main()
