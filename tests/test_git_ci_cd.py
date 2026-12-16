"""VTX-019: consistência do guia Git/CI/CD e do exercício sintético."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge" / "engenharia" / "git-e-ci-cd.md"
EVIDENCIA = ROOT / "docs" / "evidencias" / "vtx-019-exercicio-git-ci-cd-2026-12-16.md"
GOVERNANCA = ROOT / "knowledge" / "processos" / "governanca-e-aprovacoes.md"
PONTOS = ROOT / "knowledge" / "processos" / "pontos-de-aprovacao.md"
FLUXO = ROOT / "knowledge" / "processos" / "fluxo-entre-agentes.md"


class TestGitCiCd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = DOC.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")
        cls.governanca = GOVERNANCA.read_text(encoding="utf-8")
        cls.pontos = PONTOS.read_text(encoding="utf-8")
        cls.fluxo = FLUXO.read_text(encoding="utf-8")

    def test_guia_separa_ci_revisao_merge_e_deploy(self):
        for trecho in (
            "CI, merge, release e deploy são marcos diferentes",
            "veredito independente aprovado na HEAD exata",
            "produtor não mescla",
            "A2 explícita do Samuel",
            "Não presuma deploy automático após merge",
        ):
            self.assertIn(trecho, self.doc)

    def test_guia_nao_afirma_aprovacao_administrativa_inexistente(self):
        self.assertIn("zero aprovações obrigatórias", self.doc)
        self.assertIn("revisão independente é regra do processo", self.doc)
        self.assertIn("não se deve afirmar que o ruleset a impõe", self.doc)
        self.assertIn("required_approving_review_count", self.pontos)
        self.assertIn("repo.allow_auto_merge=false", self.fluxo)

    def test_regras_de_processo_e_governanca_sao_referenciadas(self):
        self.assertIn("verificador autorizado", self.doc)
        self.assertIn("O produtor não aprova nem integra o próprio PR", self.doc)
        self.assertIn("deploy em produção", self.governanca)
        self.assertIn("silêncio nunca é aprovação", self.governanca)

    def test_exercicio_cobre_cenarios_de_controle(self):
        for trecho in (
            "PR documental, CI verde",
            "check pendente ou cancelado",
            "Novo commit após o veredito",
            "Diff contém credencial ou dado pessoal",
            "publicar em produção após merge",
            "Ruleset não exige aprovação obrigatória",
        ):
            self.assertIn(trecho, self.evidencia)

    def test_exercicio_nao_afirma_execucao_real(self):
        for trecho in (
            "não executa deploy",
            "não altera regras do GitHub",
            "não houve tentativa de push direto",
        ):
            self.assertIn(trecho, self.evidencia)

    def test_links_e_arquivos_de_aceite_existentes(self):
        self.assertTrue(DOC.is_file())
        self.assertTrue(EVIDENCIA.is_file())
        self.assertIn("vtx-019-exercicio-git-ci-cd-2026-12-16.md", self.doc)


if __name__ == "__main__":
    unittest.main()
