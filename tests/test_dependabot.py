"""Regressão da política de atualização automática de dependências."""
from __future__ import annotations

import re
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
            {"uv", "npm", "github-actions"},
        )
        for item in updates:
            with self.subTest(ecossistema=item["package-ecosystem"]):
                self.assertEqual(item["schedule"]["interval"], "weekly")
                self.assertEqual(item["open-pull-requests-limit"], 5)

    def test_diretorios_npm_sao_exatos_unicos_e_existentes(self) -> None:
        npm = next(
            item for item in self.config["updates"]
            if item["package-ecosystem"] == "npm"
        )
        esperados = [
            "/.cursor/skills/ifc-web",
            "/templates/api",
            "/templates/site",
            "/templates/web-next",
            "/scripts/markdownlint",
        ]
        diretorios = npm.get("directories", [])

        self.assertEqual(diretorios, esperados)
        self.assertEqual(len(diretorios), len(set(diretorios)))
        for diretorio in diretorios:
            with self.subTest(diretorio=diretorio):
                self.assertTrue(
                    (RAIZ / diretorio.lstrip("/")).is_dir(),
                    f"diretório npm configurado não existe: {diretorio}",
                )


    def test_escopo_de_diretorio_exato_por_ecossistema(self) -> None:
        updates = self.config["updates"]
        ecossistemas = [item["package-ecosystem"] for item in updates]
        self.assertCountEqual(ecossistemas, ["uv", "npm", "github-actions"])
        self.assertEqual(len(ecossistemas), len(set(ecossistemas)))

        por_ecossistema = {item["package-ecosystem"]: item for item in updates}
        for ecossistema in ("uv", "github-actions"):
            with self.subTest(ecossistema=ecossistema):
                self.assertEqual(por_ecossistema[ecossistema].get("directory"), "/")
                self.assertNotIn("directories", por_ecossistema[ecossistema])

        npm = por_ecossistema["npm"]
        self.assertNotIn("directory", npm)
        self.assertTrue(npm.get("directories"))

    def test_agrupamentos_separam_major_de_minor_patch(self) -> None:
        for item in self.config["updates"]:
            ecossistema = item["package-ecosystem"]
            with self.subTest(ecossistema=ecossistema):
                grupos = item["groups"]
                self.assertTrue(grupos)
                tipos_por_grupo = []
                for nome, grupo in grupos.items():
                    tipos = frozenset(grupo.get("update-types", []))
                    self.assertTrue(tipos, f"{nome} precisa declarar update-types")
                    self.assertTrue(grupo.get("patterns"), f"{nome} precisa declarar patterns")
                    self.assertFalse(
                        "major" in tipos and bool({"minor", "patch"} & tipos),
                        f"{nome} não pode misturar major com minor/patch",
                    )
                    tipos_por_grupo.append(tipos)

                esperado = (
                    [frozenset({"minor", "patch"})]
                    if ecossistema == "npm"
                    else [
                        frozenset({"minor", "patch"}),
                        frozenset({"major"}),
                    ]
                )
                self.assertCountEqual(tipos_por_grupo, esperado)

    def test_auditoria_npm_cobre_todos_os_lockfiles_versionados(self) -> None:
        job = self.workflow["jobs"]["npm-audit"]
        diretorios = job["strategy"]["matrix"]["directory"]
        esperados = sorted(
            str(caminho.parent.relative_to(RAIZ))
            for caminho in RAIZ.rglob("package-lock.json")
            if "node_modules" not in caminho.parts
        )
        self.assertEqual(sorted(diretorios), esperados)
        passo = job["steps"][-1]
        self.assertEqual(passo["run"], "npm audit --audit-level=low")
        self.assertEqual(passo["working-directory"], "${{ matrix.directory }}")


    def test_github_actions_fixadas_por_sha_com_versao(self) -> None:
        workflows = sorted(
            caminho
            for caminho in RAIZ.rglob("*.yml")
            if ".github" in caminho.parts
            and "workflows" in caminho.parts
            and "node_modules" not in caminho.parts
            and ".venv" not in caminho.parts
        )
        self.assertTrue(workflows, "ao menos um workflow GitHub Actions deve existir")
        padrao_linha = re.compile(
            r"^\\s*-\\s+uses:\\s+[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}"
            r"\\s+#\\s+v\\d+\\.\\d+\\.\\d+\\s*$"
        )
        for caminho in workflows:
            with self.subTest(workflow=caminho.relative_to(RAIZ)):
                conteudo = caminho.read_text(encoding="utf-8")
                yaml.safe_load(conteudo)
                linhas = [
                    linha for linha in conteudo.splitlines()
                    if re.match(r"^\\s*-\\s+uses:", linha)
                ]
                self.assertTrue(linhas, "workflow sem actions não precisa de pinagem")
                for linha in linhas:
                    self.assertRegex(
                        linha,
                        padrao_linha,
                        "cada action deve usar SHA completo e comentário de versão",
                    )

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
