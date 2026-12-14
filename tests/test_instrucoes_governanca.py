"""Regressão semântica das instruções locais contra a governança VTX."""
from __future__ import annotations

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
COPILOT = RAIZ / ".github/copilot-instructions.md"
CURSOR = RAIZ / ".cursor/rules/eficiencia-de-tokens.mdc"
GOVERNANCA = RAIZ / "knowledge/processos/governanca-e-aprovacoes.md"
FLUXO = RAIZ / "knowledge/processos/fluxo-entre-agentes.md"
PORTA = RAIZ / "knowledge/processos/porta-para-producao.md"


def normalizar(texto: str) -> str:
    return " ".join(texto.casefold().split())


class TestInstrucoesGovernanca(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.copilot = normalizar(COPILOT.read_text(encoding="utf-8"))
        cls.cursor = normalizar(CURSOR.read_text(encoding="utf-8"))
        cls.governanca = normalizar(GOVERNANCA.read_text(encoding="utf-8"))
        cls.fluxo = normalizar(FLUXO.read_text(encoding="utf-8"))
        cls.porta = normalizar(PORTA.read_text(encoding="utf-8"))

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

    def test_cursor_nao_flexibiliza_a2_a3_em_execucao_autonoma(self) -> None:
        for trecho in (
            "autonomia não flexibiliza os níveis a2/a3",
            "uma alternativa conservadora só pode resolver dúvidas operacionais a0/a1",
            "para qualquer ação a2, pare",
            "aguarde aprovação explícita do samuel",
            "não execute a ação nem a contorne",
            "a3 é proibido: não execute",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, self.cursor)
        self.assertNotIn(
            "em execução autônoma (rotinas/agentes da vtx), onde a regra diz",
            self.cursor,
        )

    def test_dominios_a2_criticos_estao_explicitos_no_cursor(self) -> None:
        for trecho in (
            "comunicação externa",
            "dados pessoais",
            "criação ou ampliação de credenciais",
            "criação ou ampliação de permissões",
            "integrações com escrita",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, self.cursor)
        for fonte in (self.governanca, self.fluxo):
            self.assertIn("comunicação externa", fonte)
            self.assertIn("dados pessoais", fonte)
        self.assertIn("credencial", self.governanca)
        self.assertIn("permissão", self.governanca)


if __name__ == "__main__":
    unittest.main()
