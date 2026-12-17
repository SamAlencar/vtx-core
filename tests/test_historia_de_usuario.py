"""VTX-034: modelo de história de usuário e critérios de aceite."""
import os
import re
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOC = os.path.join(RAIZ, "knowledge", "templates", "historia-de-usuario.md")
INDEX = os.path.join(RAIZ, "knowledge", "INDEX.md")
PRD_MED_HUB = os.path.join(RAIZ, "projects", "med-hub", "docs", "produto", "PRD.md")
MESTRE = os.path.join(RAIZ, "backlog", "projeto.yaml")
DIARIO_FECHAMENTO = os.path.join(RAIZ, "backlog", "2026-12-07.yaml")
DIARIO_RECONCILIACAO = os.path.join(RAIZ, "backlog", "2026-12-17.yaml")
ROADMAP = os.path.join(RAIZ, "knowledge", "ROADMAP.md")
EVIDENCIA = "docs/evidencias/vtx-034-fechamento-template-2026-12-17.md"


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
        for secao in ("## Como usar", "## Pronta para desenvolver", "## Feita", "## Exemplo",
                      "## Exemplo sintético", "## Anti-padrões", "## Fontes"):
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

    def _secao(self, titulo: str, seguinte: str) -> str:
        inicio = self.texto.index(titulo)
        return self.texto[inicio:self.texto.index(seguinte, inicio)]

    def test_exemplo_sintetico_completo_sem_placeholder(self):
        secao = self._secao("## Exemplo sintético", "## Anti-padrões")
        placeholders = set(re.findall(r"<(\w+)>", secao))
        self.assertLessEqual(placeholders, {"ativas", "resultado"},
                             "só variáveis do Esquema, definidas nos Exemplos")
        self.assertIn("HU-S1", secao)
        for campo in ("Prioridade (MoSCoW)", "Épico", "Perfil", "Fonte",
                      "Depende de", "NFRs afetados", "Dados pessoais",
                      "Fora do escopo", "Dúvidas em aberto", "Rastreabilidade"):
            self.assertIn(campo, secao)
        blocos = re.findall(r"```gherkin\n(.*?)```", secao, re.DOTALL)
        self.assertEqual(len(blocos), 1, "exemplo sintético tem um bloco gherkin")
        bloco = blocos[0]
        self.assertTrue(bloco.startswith("# language: pt"))
        cenarios = re.split(r"\n  (?:Cenário|Esquema do Cenário): ", bloco)[1:]
        self.assertGreaterEqual(len(cenarios), 4, "principal, recusas e esquema")
        for cenario in cenarios:
            posicoes = [cenario.index(chave) for chave in ("Dado ", "Quando ", "Então ")]
            self.assertEqual(posicoes, sorted(posicoes),
                             "todo cenário sintético tem Dado/Quando/Então em ordem")
        self.assertIn("Exemplos:", bloco)
        self.assertIn("Mas ", bloco, "recusa declara o que não acontece")
        for vago in ("rápido", "fácil", "intuitivo", "adequado"):
            self.assertNotIn(vago, bloco.lower(), "critério sintético sem adjetivo vago")

    def test_anti_padroes_com_sinal_e_correcao(self):
        secao = self._secao("## Anti-padrões", "## Fontes")
        self.assertIn("| Anti-padrão | Sinal | Correção |", secao)
        linhas = [linha for linha in secao.splitlines()
                  if linha.startswith("| ") and "---" not in linha]
        self.assertGreaterEqual(len(linhas) - 1, 8, "pelo menos oito anti-padrões")
        for termo in ("Tarefa técnica disfarçada", "Solução embutida",
                      "Critério com adjetivo", "Cenário incompleto",
                      "Épico disfarçado de história", "Dependência escondida",
                      "Dado real no exemplo", "Fonte ausente"):
            self.assertIn(termo, secao)

    def test_reconciliacao_mestre_diarios_roadmap(self):
        mestre = _ler(MESTRE)
        bloco = re.search(r"^- id: VTX-034\n(.*?)(?=^- id: )", mestre,
                          re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(bloco, "VTX-034 no mestre")
        self.assertIn("status: concluído", bloco.group(1))
        self.assertIn(EVIDENCIA, bloco.group(1))
        for diario in (DIARIO_FECHAMENTO, DIARIO_RECONCILIACAO):
            entradas = re.findall(r"^  - id: VTX-034\n(.*?)(?=^  - id: |\Z)",
                                  _ler(diario), re.MULTILINE | re.DOTALL)
            self.assertEqual(len(entradas), 1, f"uma entrada VTX-034 em {diario}")
            self.assertIn('status: "concluído"', entradas[0])
        self.assertNotIn("**VTX-034**", _ler(ROADMAP),
                         "concluída não entra no ROADMAP de pendentes")


if __name__ == "__main__":
    unittest.main()
