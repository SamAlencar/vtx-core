"""VTX-207: o papel do revisor reflete a governança decidida em 2026-12-15."""

from __future__ import annotations

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REVISOR = RAIZ / "agents" / "revisor.md"
EVIDENCIA = RAIZ / "docs" / "evidencias" / "vtx-207-lacuna-revisor-2026-12-15.md"


class TestPapelRevisor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = REVISOR.read_text(encoding="utf-8")

    def test_revisor_corrige_inclusive_ci_vermelho(self):
        for trecho in (
            "corrige o PR em revisão, inclusive CI vermelho",
            "sem devolver ao produtor",
            "sincroniza com a `main`",
            "ROADMAP somente pelo gerador oficial",
            "CI verdes na HEAD final exata",
            "registra cada correção no comentário de veredito",
            "mescla de forma sequencial, um PR por vez",
            "confirmando `merged=true`",
        ):
            self.assertIn(trecho, self.texto)

    def test_nao_volta_a_proibicao_antiga(self):
        self.assertNotIn("Não altera a implementação revisada", self.texto)
        self.assertNotIn("não faz merge manual", self.texto)

    def test_produtor_nao_revisa_nem_mescla_o_proprio_pr(self):
        self.assertIn("produtor não revisa nem mescla o próprio PR", self.texto)
        self.assertIn("Não aprova nem revisa o próprio trabalho", self.texto)

    def test_limites_preservados(self):
        for trecho in (
            "não amplia o escopo aprovado",
            "decisões A2/A3",
            "mantém a tarefa parcial",
            "veredito publicado com SHA",
        ):
            self.assertIn(trecho, self.texto)

    def test_evidencia_da_lacuna_existe(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("agents/revisor.md", texto)
        self.assertIn("VTX-039 a VTX-046 e VTX-182", texto)
        self.assertIn("cancelado", texto)


if __name__ == "__main__":
    unittest.main()
