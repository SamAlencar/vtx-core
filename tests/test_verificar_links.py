from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from scripts.verificar_links import verificar


class VerificarLinksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        (self.raiz / "docs").mkdir()
        (self.raiz / "docs" / "guia.md").write_text(
            "# Instalação\n\n## Próximos passos\n\n## Próximos passos\n", encoding="utf-8"
        )

    def tearDown(self):
        self.tmp.cleanup()

    def _doc(self, texto: str) -> list[str]:
        (self.raiz / "README.md").write_text(texto, encoding="utf-8")
        return verificar(str(self.raiz))

    def test_aceita_ancora_existente_em_outro_markdown(self):
        self.assertEqual(self._doc("[guia](docs/guia.md#instalação)"), [])

    def test_aceita_ancora_duplicada_com_sufixo(self):
        self.assertEqual(self._doc("[guia](docs/guia.md#próximos-passos-1)"), [])

    def test_rejeita_ancora_inexistente(self):
        erros = self._doc("[guia](docs/guia.md#nao-existe)")
        self.assertEqual(len(erros), 1)
        self.assertIn("âncora inexistente", erros[0])

    def test_rejeita_ancora_inexistente_no_mesmo_arquivo(self):
        erros = self._doc("# Título\n\n[ir](#ausente)")
        self.assertEqual(len(erros), 1)
        self.assertIn("âncora inexistente", erros[0])

    def test_aceita_ancora_no_mesmo_arquivo(self):
        self.assertEqual(self._doc("# Título\n\n[ir](#título)"), [])

    def test_aceita_id_html_explicito(self):
        self.assertEqual(self._doc('<a id="matriz"></a>\n[ir](#matriz)'), [])

    def test_rejeita_caminho_que_escapa_da_raiz(self):
        erros = self._doc("[fora](../segredo.md)")
        self.assertEqual(len(erros), 1)
        self.assertIn("fora da raiz", erros[0])

    def test_rejeita_symlink_que_escapa_da_raiz(self):
        fora = Path(self.tmp.name).parent / (Path(self.tmp.name).name + "-fora.md")
        fora.write_text("# Externo\n", encoding="utf-8")
        try:
            os.symlink(fora, self.raiz / "docs" / "atalho.md")
            erros = self._doc("[fora](docs/atalho.md)")
            self.assertEqual(len(erros), 1)
            self.assertIn("fora da raiz", erros[0])
        finally:
            fora.unlink(missing_ok=True)

    def test_ignora_link_externo(self):
        self.assertEqual(self._doc("[site](https://example.com/#nao-validar)"), [])

    def test_detecta_destino_ausente(self):
        erros = self._doc("[ausente](docs/inexistente.md)")
        self.assertEqual(len(erros), 1)
        self.assertIn("link quebrado", erros[0])


if __name__ == "__main__":
    unittest.main()
