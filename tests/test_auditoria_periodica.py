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
        for termo in (
            "100% dos arquivos alterados",
            "scripts/validar_backlog.py",
            "scripts/verificar_links.py",
            "unittest discover",
            "ruff check",
            "catálogo/INDEX",
            "VTX-300",
            "Duração/instabilidade do CI",
        ):
            self.assertIn(termo, PROCEDIMENTO)

    def test_severidade_e_disposicao(self):
        for nivel in ("Crítico (P0)", "Alto (P1)", "Médio (P2)", "Baixo (P3)", "Validar"):
            self.assertIn(nivel, PROCEDIMENTO)
        for campo in (
            "responsável",
            "critério de aceite",
            "descarte justificado",
            "revisão independente",
            "referência de fechamento",
        ):
            self.assertIn(campo, PROCEDIMENTO)

    def test_prompt_vinculado_ao_procedimento(self):
        self.assertIn("fonte normativa", PROCEDIMENTO)
        self.assertIn("porta de entrada operacional", PROCEDIMENTO)
        self.assertIn("knowledge/processos/auditoria-periodica.md", PROMPT)
        for termo in ("Crítico (P0)", "Alto (P1)", "Médio (P2)", "Baixo (P3)", "Validar"):
            self.assertIn(termo, PROMPT)
        for termo in ("100% dos arquivos alterados", "commit-base", "relatório anterior"):
            self.assertIn(termo, PROMPT)
        for campo in ("responsável/papel", "critério de aceite", "descarte", "referência de fechamento"):
            self.assertIn(campo, PROMPT)
        self.assertIn("docs/auditorias/auditoria-<escopo>-AAAA-MM-DD.md", PROMPT)

    def test_somente_leitura_e_fluxo_de_registro(self):
        self.assertIn("somente leitura", PROMPT.lower())
        self.assertIn("não abra PR", PROMPT)
        self.assertIn("não altere arquivos", PROMPT.lower())
        self.assertIn("orquestrador", PROMPT)
        self.assertIn("tarefa/PR separado", PROMPT)
        self.assertIn("auditor não atualiza diário/backlog", PROMPT)

    def test_primeiro_ciclo(self):
        self.assertIn("PR #154", PROCEDIMENTO)
        self.assertIn("não como certificação integral", PROCEDIMENTO)


if __name__ == "__main__":
    unittest.main()
