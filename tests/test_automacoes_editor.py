import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUGS = ["quadro-do-dia", "manutencao-da-base", "retrospectiva-de-etapa"]
SURFACES = [
    ".github/automations",
    ".cursor/automations",
    "templates/projeto/.github/automations",
    "templates/projeto/.cursor/automations",
]


class AutomacoesEditorTest(unittest.TestCase):
    def test_formato_e_paridade(self):
        for slug in SLUGS:
            contents = []
            for surface in SURFACES:
                path = ROOT / surface / f"{slug}.automation.md"
                text = path.read_text(encoding="utf-8")
                contents.append(text)
                self.assertTrue(text.startswith("---\nversion: 1\n"))
                self.assertIn(f"id: {slug}\n", text)
                self.assertRegex(text, r"name: .+\n")
                self.assertIn("kind: cron", text)
                self.assertRegex(text, r'expression: "[0-9* /,-]+"')
                self.assertIn("timeZone: local", text)
                body = text.split("---", 2)[2]
                self.assertIn("somente leitura", body)
                self.assertIn("Não altere arquivos", body)
                self.assertIn("não abra nem mescle PR", body)
                self.assertIn("não despache agentes", body)
                self.assertIn("registro estruturado de execução", body)
                self.assertIn("nunca mostra verde", body)
            self.assertEqual(len(set(contents)), 1, slug)

    def test_readme_importacao_dois_editores(self):
        for surface in SURFACES:
            text = (ROOT / surface / "README.md").read_text(encoding="utf-8")
            self.assertIn("Import Automation", text)
            self.assertIn("cursor.com/automations", text)
            self.assertIn("somente-leitura", text)
            self.assertIn("Bolinhas de status", text)
            self.assertIn("inventa verde", text)


if __name__ == "__main__":
    unittest.main()
