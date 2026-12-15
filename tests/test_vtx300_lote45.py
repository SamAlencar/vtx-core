"""VTX-300 lote 45: validar o tipo da coleção documentos."""

import unittest

from scripts.validar_catalogo import validar_documentos


class TestVtx300Lote45(unittest.TestCase):
    def test_documentos_com_tipo_invalido_geram_achado_sem_interromper(self):
        casos = (None, "knowledge/exemplo.md", {"caminho": "knowledge/exemplo.md"}, 7)
        for documentos in casos:
            with self.subTest(documentos=documentos):
                erros = validar_documentos({"documentos": documentos})
                self.assertIn("documentos: coleção deve ser uma lista", erros)


if __name__ == "__main__":
    unittest.main()
