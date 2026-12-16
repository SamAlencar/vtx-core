"""Contrato documental da VTX-019 — Git e CI/CD."""

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class GitCiCdDocTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = (ROOT / "knowledge/engenharia/git-e-ci-cd.md").read_text(encoding="utf-8")
        cls.workflow = (ROOT / ".github/workflows/testes.yml").read_text(encoding="utf-8")
        cls.sop = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")

    def test_document_covers_operational_lifecycle(self):
        for heading in (
            "## 1. Modelo de trabalho Git",
            "## 2. Revisão, CI e integração na VTX",
            "### Workflow real do núcleo",
            "### Controles do workflow",
            "## 3. CI não é CD: limites de publicação",
            "## 4. Versionamento e entrega",
            "## 5. Exemplo sintético de ponta a ponta",
            "## 6. Checklist de PR",
            "## 7. Fontes",
        ):
            with self.subTest(heading=heading):
                self.assertIn(heading, self.doc)

    def test_document_names_only_jobs_present_in_workflow(self):
        for job in (
            "unittest", "lint-python", "lint-markdown", "npm-audit",
            "ifc-web", "web-next", "web-gerado", "site", "site-gerado",
            "api", "api-gerado", "qualidade", "ci-required",
        ):
            with self.subTest(job=job):
                self.assertIn(f"  {job}:", self.workflow)
                self.assertIn(job, self.doc)

    def test_document_preserves_actual_merge_policy(self):
        self.assertIn("quem produz não aprova nem integra o próprio PR", self.doc)
        self.assertIn("Auto-merge permanece proibido", self.doc)
        self.assertIn("não exige aprovação formal", self.doc)
        self.assertIn("o verificador autorizado", self.doc)
        self.assertIn("o produtor não faz merge", self.doc.lower())
        self.assertIn("produtor não integra o próprio PR", self.sop)

    def test_document_does_not_claim_automatic_deploy(self):
        self.assertIn("não foi identificado workflow de deploy automático deste núcleo", self.doc)
        self.assertNotIn("CD homologação", self.doc)
        self.assertNotIn("CD produção", self.doc)

    def test_document_links_to_real_workflow_and_related_processes(self):
        for path in (
            "../../.github/workflows/testes.yml",
            "../processos/porta-para-producao.md",
            "../processos/governanca-e-aprovacoes.md",
        ):
            with self.subTest(path=path):
                self.assertIn(path, self.doc)


if __name__ == "__main__":
    unittest.main()
