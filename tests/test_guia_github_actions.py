import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class TestGuiaGitHubActions(unittest.TestCase):
    def test_guia_reflete_governanca_atual_de_integracao(self):
        texto = (ROOT / "knowledge/ferramentas/ci-cd/github-actions.md").read_text(encoding="utf-8")
        self.assertIn("produtor não integra o próprio PR", texto)
        self.assertIn("verificador autorizado", texto)
        self.assertIn("revisão independente na HEAD exata", texto)
        self.assertIn("auto-merge nativo desabilitado", texto)
        self.assertNotIn("gh pr merge <n> --squash --delete-branch", texto)


if __name__ == "__main__":
    unittest.main()
