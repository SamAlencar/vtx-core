"""VTX-034: modelo de história de usuário e critérios de aceite."""
import os
import re
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOC = os.path.join(RAIZ, "knowledge", "templates", "historia-de-usuario.md")
INDEX = os.path.join(RAIZ, "knowledge", "INDEX.md")
PRD_MED_HUB = os.path.join(RAIZ, "projects", "med-hub", "docs", "produto", "PRD.md")


def _ler(caminho: str) -> str:
    with open(caminho, encoding="utf-8") as f:
        return f.read()


class TestHistoriaDeUsuario(unittest.TestCase):
    def setUp(self):
        self.assertTrue(os.path.exists(DOC), "falta knowledge/templates/historia-de-usuario.md")
        self.texto = _ler(DOC)

    def test_no_index_como_template(self):
        self.assertRegex(
            _ler(INDEX),
            r"\| 68 \| \[[^\]]+\]\(templates/historia-de-usuario\.md\) \| Templates \|",
        )

    def test_secoes(self):
        for secao in ("## Como usar", "## Pronta para desenvolver", "## Feita", "## Exemplo", "## Fontes"):
            self.assertIn(secao, self.texto)

    def test_formato_da_historia_e_invest(self):
        self.assertIn("Como <perfil>, quero <ação> para <benefício>.", self.texto)
        for letra in ("Independente", "Negociável", "Valiosa", "Estimável", "Pequena", "Testável"):
            self.assertIn(letra, self.texto)

    def test_gherkin_em_portugues(self):
        blocos = re.findall(r"```gherkin\n(.*?)```", self.texto, re.DOTALL)
        self.assertTrue(blocos, "sem bloco gherkin")
        modelo = blocos[0]
        self.assertTrue(modelo.startswith("# language: pt"), "o bloco deve declarar o idioma")
        for chave in ("Funcionalidade:", "Cenário:", "Esquema do Cenário:", "Exemplos:", "Dado ", "Quando ", "Então "):
            self.assertIn(chave, modelo)

    def test_exemplo_e_a_hu04_real_do_med_hub(self):
        prd = _ler(PRD_MED_HUB)
        frase = "Como médico, quero ler e aceitar os termos de uso"
        self.assertIn(frase, prd)
        self.assertIn("HU-04", self.texto)
        self.assertIn(frase, self.texto)

    def test_fontes_conferidas(self):
        self.assertGreaterEqual(len(set(re.findall(r"https://[^\s)>]+", self.texto))), 5)
        self.assertIn("Conferidas em 05/12/2026", self.texto)


if __name__ == "__main__":
    unittest.main()
