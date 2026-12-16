"""VTX-064: contrato dos pontos de aprovação do Samuel."""

from __future__ import annotations

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCUMENTO = RAIZ / "knowledge/processos/pontos-de-aprovacao.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-064-fechamento-2026-12-15.md"

SECOES = (
    "## Portões desejados (configuração-alvo)",
    "## Estado observado em 15/12/2026",
    "## Verificação",
    "## Marcos de aprovação: PR, release e produção",
    "## Referências normativas",
)

CHECKS_OBRIGATORIOS = ("unittest", "lint-python", "qualidade", "ci-required")

LACUNAS = (
    "required_approving_review_count: 0",
    "dismiss_stale_reviews_on_push: false",
    "required_review_thread_resolution: false",
)


class TestPontosDeAprovacao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.documento = DOCUMENTO.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")

    def test_secoes_obrigatorias_na_ordem(self):
        posicoes = [self.documento.index(secao) for secao in SECOES]
        self.assertEqual(posicoes, sorted(posicoes))

    def test_estado_observado_nomeia_protecao_e_ruleset(self):
        self.assertIn("protected: true", self.documento)
        self.assertIn("rulesets/29515867", self.documento)
        self.assertIn("enforcement: active", self.documento)
        self.assertIn("refs/heads/main", self.documento)

    def test_checks_obrigatorios_nomeados(self):
        for check in CHECKS_OBRIGATORIOS:
            self.assertIn(f"`{check}`", self.documento)

    def test_lacunas_administrativas_nao_maquiadas(self):
        for lacuna in LACUNAS:
            self.assertIn(lacuna, self.documento)
            self.assertIn(lacuna, self.evidencia)
        self.assertIn("VTX-250", self.documento)
        self.assertIn("recusa de push direto", self.documento)

    def test_merge_nao_e_release_nem_producao(self):
        self.assertIn("merge na `main` não é release", self.documento)
        self.assertIn("A2 individual do Samuel", self.documento)
        self.assertIn("silêncio não aprova", self.documento)
        self.assertIn("produtor não mescla o próprio PR", self.documento)

    def test_evidencia_registra_reverificacao_somente_leitura(self):
        self.assertIn("Reverificação somente-leitura", self.evidencia)
        self.assertIn("protected: true", self.evidencia)
        self.assertIn("29515867", self.evidencia)
        self.assertIn("Nenhuma alteração administrativa", self.evidencia)


if __name__ == "__main__":
    unittest.main()
