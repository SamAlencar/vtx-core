import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from doctor import ARQUIVOS, diagnosticar


class TestQualidadeExemplos(unittest.TestCase):
    def test_doctor_ambiente_real(self):
        self.assertEqual(diagnosticar(), [])

    def test_doctor_detecta_falta(self):
        import tempfile
        with tempfile.TemporaryDirectory() as pasta:
            problemas = diagnosticar(Path(pasta))
        faltas = [p for p in problemas if p.startswith("falta")]
        # Arquivos base da VTX-270 + arquivos do health check do editor (VTX-284).
        editor = [".githooks/pre-push", "scripts/instalar_hooks.sh",
                  ".github/hooks/guardrails.json", ".github/hooks/bloquear_segredo.py",
                  ".vscode/mcp.json"]
        self.assertEqual(len(faltas), len(ARQUIVOS) + len(editor))
        for caminho in editor:
            self.assertTrue(any(caminho in p for p in faltas), caminho)

    def test_documentos_existem(self):
        for nome in ["golden-paths.md", "verificacao-rapida.md", "evals-de-ambiente.md"]:
            self.assertTrue((RAIZ / "knowledge/engenharia" / nome).exists(), nome)


if __name__ == "__main__":
    unittest.main()
