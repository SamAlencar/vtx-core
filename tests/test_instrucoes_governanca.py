"""Regressão semântica das instruções locais contra a governança VTX."""
from __future__ import annotations

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
COPILOT = RAIZ / ".github/copilot-instructions.md"
CURSOR = RAIZ / ".cursor/rules/eficiencia-de-tokens.mdc"
TEMPLATES_CURSOR = (
    RAIZ / "templates/projeto/.cursor/rules/eficiencia-de-tokens.mdc",
    RAIZ / "templates/web-next/.cursor/rules/eficiencia-de-tokens.mdc",
)
GOVERNANCA = RAIZ / "knowledge/processos/governanca-e-aprovacoes.md"
FLUXO = RAIZ / "knowledge/processos/fluxo-entre-agentes.md"
PORTA = RAIZ / "knowledge/processos/porta-para-producao.md"
PROMPT_REVISOR = RAIZ / ".github/prompts/revisar-pr.prompt.md"


def normalizar(texto: str) -> str:
    return " ".join(texto.casefold().split())


class TestInstrucoesGovernanca(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.copilot = normalizar(COPILOT.read_text(encoding="utf-8"))
        cls.cursor_texto = CURSOR.read_text(encoding="utf-8")
        cls.cursor = normalizar(cls.cursor_texto)
        cls.governanca = normalizar(GOVERNANCA.read_text(encoding="utf-8"))
        cls.fluxo = normalizar(FLUXO.read_text(encoding="utf-8"))
        cls.porta = normalizar(PORTA.read_text(encoding="utf-8"))
        cls.prompt_revisor = normalizar(PROMPT_REVISOR.read_text(encoding="utf-8"))

    def test_copilot_reflete_regra_vigente_de_merge(self) -> None:
        for trecho in (
            "verificador autorizado pelo samuel",
            "após ci verde",
            "veredito aprovado na head exata revisada",
            "produtor não integra o próprio pr",
            "auto-merge é proibido/desabilitado",
            "scripts/mesclar_pr.sh",
            "auxiliar opcional",
            "merge manual do verificador pela api do github",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, self.copilot)
        self.assertIn("verificador autorizado", self.fluxo)
        self.assertIn("o produtor não integra o próprio pr", self.fluxo)
        self.assertIn("allow_auto_merge=false", self.porta)

    def test_prompt_revisor_preserva_autoridade_de_merge(self) -> None:
        for trecho in (
            "o produtor nunca integra o próprio pr",
            "somente o verificador autorizado integra manualmente pela api do github",
            "auto-merge é proibido",
            "ferramenta auxiliar opcional",
            "não é caminho exclusivo",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, self.prompt_revisor)

    def test_cursor_nao_flexibiliza_a2_a3_em_execucao_autonoma(self) -> None:
        for trecho in (
            "autonomia não flexibiliza os níveis a2/a3",
            "uma alternativa conservadora só pode resolver dúvidas operacionais a0/a1",
            "para qualquer ação a2, pare",
            "aguarde a aprovação exigida pela governança",
            "não execute a ação nem a contorne",
            "a3 é proibido: não execute",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, self.cursor)
        self.assertIn("aguarde a aprovação exigida", self.cursor)
        self.assertIn("agents.md", self.cursor)
        self.assertNotIn("knowledge/processos/governanca-e-aprovacoes.md", self.cursor)

    def test_dominios_a2_criticos_estao_explicitos_na_fonte_canonica(self) -> None:
        for trecho in (
            "comunicação externa",
            "dados pessoais",
            "credencial",
            "permissão",
            "pede aprovação",
            "silêncio nunca é aprovação",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, self.governanca)
        self.assertIn("a3", self.governanca)
        self.assertIn("proibido", self.governanca)
        self.assertIn("não execute", self.cursor)

    def test_templates_cursor_permanecem_sincronizados(self) -> None:
        for caminho in TEMPLATES_CURSOR:
            with self.subTest(caminho=str(caminho.relative_to(RAIZ))):
                self.assertEqual(
                    caminho.read_text(encoding="utf-8"),
                    self.cursor_texto,
                )


if __name__ == "__main__":
    unittest.main()
