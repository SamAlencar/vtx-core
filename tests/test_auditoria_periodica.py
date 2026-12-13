import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PROCEDIMENTO = (RAIZ / "knowledge/processos/auditoria-periodica.md").read_text(encoding="utf-8")
PROMPT = (RAIZ / ".github/prompts/auditar-repositorio.prompt.md").read_text(encoding="utf-8")


class TestAuditoriaPeriodica(unittest.TestCase):
    def test_cadencia_e_custo(self):
        self.assertIn("mensal", PROCEDIMENTO)
        self.assertIn("primeiro dia útil", PROCEDIMENTO)
        self.assertIn("Não criar workflow agendado", PROCEDIMENTO)
        self.assertIn("serviço externo", PROCEDIMENTO)

    def test_escopo_comandos_e_amostragem(self):
        for termo in ("100% dos arquivos alterados", "scripts/validar_backlog.py",
                      "scripts/verificar_links.py", "unittest discover", "ruff check"):
            self.assertIn(termo, PROCEDIMENTO)

    def test_severidade_e_disposicao(self):
        for nivel in ("Crítico (P0)", "Alto (P1)", "Médio (P2)", "Baixo (P3)", "Validar"):
            self.assertIn(nivel, PROCEDIMENTO)
        for campo in ("responsável", "critério de aceite", "descarte justificado",
                      "revisão independente", "referência de fechamento"):
            self.assertIn(campo, PROCEDIMENTO)

    def test_primeiro_ciclo_e_prompt_somente_leitura(self):
        self.assertIn("PR #154", PROCEDIMENTO)
        self.assertIn("somente leitura", PROMPT.lower())
        self.assertIn("não abra PR", PROMPT)
        self.assertIn("não altere arquivo", PROMPT)


if __name__ == "__main__":
    unittest.main()
