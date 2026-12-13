import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class TestSegredos(unittest.TestCase):
    def test_documentos_existem(self):
        for caminho in [
            "knowledge/seguranca/cofre-de-segredos.md",
            "knowledge/seguranca/rotacao-de-segredos.md",
            "knowledge/seguranca/lgpd-por-projeto.md",
            "knowledge/operacao/contas-de-servico.md",
            "knowledge/seguranca/auditoria-de-acessos.md",
        ]:
            self.assertTrue((RAIZ / caminho).exists(), caminho)

    def test_decisao_citada(self):
        texto = (RAIZ / "knowledge/seguranca/cofre-de-segredos.md").read_text()
        self.assertIn("Bitwarden", texto)
        self.assertIn("1Password descartado", texto)


if __name__ == "__main__":
    unittest.main()
