import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys

sys.path.insert(0, str(ROOT / "scripts"))
from validar_roteamento import validar


class TestValidarRoteamento(unittest.TestCase):
    def test_secao_ausente_e_rejeitada(self):
        self.assertEqual(
            validar("# Índice\\n\\n## Outros\\n", Path(".")),
            ["INDEX sem seção de roteiro por intenção"],
        )

    def test_destino_inexistente_e_rejeitado(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            texto = "## Roteiro por intenção\\n- [Guia](ausente.md)\\n"
            erros = validar(texto, base)
            self.assertEqual(
                erros,
                ["roteiro aponta para documento inexistente: ausente.md"],
            )

    def test_destino_existente_e_aceito(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "guia.md").write_text("# Guia\\n", encoding="utf-8")
            texto = "## Roteiro por intenção\\n- [Guia](guia.md)\\n"
            self.assertEqual(validar(texto, base), [])

    def test_roteiro_real_e_valido(self):
        texto = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertEqual(validar(texto, ROOT / "knowledge"), [])


if __name__ == "__main__":
    unittest.main()
