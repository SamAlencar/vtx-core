"""Regressão da política de atualização automática de dependências."""
from __future__ import annotations

import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DEPENDABOT = RAIZ / ".github/dependabot.yml"
WORKFLOW = RAIZ / ".github/workflows/testes.yml"
POLITICA = RAIZ / "knowledge/processos/atualizacao-dependencias.md"


class TestDependabot(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = yaml.safe_load(DEPENDABOT.read_text(encoding="utf-8"))
        cls.workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
        cls.politica = POLITICA.read_text(encoding="utf-8")

    def test_ecossistemas_semanais_com_limite_de_prs(self) -> None:
        updates = self.config["updates"]
        self.assertEqual(
            {item["package-ecosystem"] for item in updates},
            {"pip", "npm", "github-actions"},
        )
        for item in updates:
            with self.subTest(ecossistema=item["package-ecosystem"]):
                self.assertEqual(item["schedule"]["interval"], "weekly")
                self.assertEqual(item["open-pull-requests-limit"], 5)

    def test_agrupamentos_separam_major_de_minor_patch(self) -> None:
        for item in self.config["updates"]:
            with self.subTest(ecossistema=item["package-ecosystem"]):
                grupos = item["groups"]
                self.assertTrue(grupos)
                tipos = {
                    tipo
                    for grupo in grupos.values()
                    for tipo in grupo.get("update-types", [])
                }
                self.assertIn("minor", tipos)
                self.assertIn("patch", tipos)
                if item["package-ecosystem"] == "npm":
                    self.assertNotIn(
                        "major",
                        tipos,
                        "major npm deve continuar em PR individual",
                    )
                else:
                    self.assertIn("major", tipos)

    def test_pr_executa_ci_e_gate_agrega_todos_os_jobs(self) -> None:
        workflow = self.workflow
        triggers = workflow.get("on", workflow.get(True, {}))
        self.assertIn("pull_request", triggers)
        jobs = workflow["jobs"]
        gate = jobs["ci-required"]
        self.assertEqual(gate["if"], "always()")
        self.assertEqual(set(gate["needs"]), set(jobs) - {"ci-required"})

    def test_politica_exige_ci_aprovacao_e_merge_pelo_verificador(self) -> None:
        texto = self.politica.lower()
        self.assertIn("ci verde", texto)
        self.assertIn("veredito de aprovação", texto)
        self.assertIn("na head exata revisada", texto)
        self.assertIn("não habilitar auto-merge", texto)
        self.assertIn("não integra o próprio pr", texto)
        self.assertIn("executa o merge manual", texto)
        self.assertIn("auto-merge e aprovação automática desativados", texto)


if __name__ == "__main__":
    unittest.main()
