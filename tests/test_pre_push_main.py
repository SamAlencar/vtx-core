"""VTX-225: hook local e contrato do ruleset declarativo da main."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
HOOK = RAIZ / ".githooks" / "pre-push"
INSTALADOR = RAIZ / "scripts" / "instalar_hooks.sh"
RULESET = RAIZ / ".github" / "rulesets" / "protecao-main.json"
WORKFLOW = RAIZ / ".github" / "workflows" / "testes.yml"

ENV_GIT = {
    "GIT_AUTHOR_NAME": "teste",
    "GIT_AUTHOR_EMAIL": "teste@example.invalid",
    "GIT_COMMITTER_NAME": "teste",
    "GIT_COMMITTER_EMAIL": "teste@example.invalid",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
}


class TestHookPrePush(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        tmp = Path(self._tmp.name)
        self.remoto = tmp / "remoto.git"
        self.clone = tmp / "clone"
        self.env = {**os.environ, **ENV_GIT}
        self._git("init", "-q", "--bare", "-b", "main", str(self.remoto), cwd=tmp)
        self._git("init", "-q", "-b", "main", str(self.clone), cwd=tmp)
        self._git("remote", "add", "origin", str(self.remoto))
        (self.clone / "a.txt").write_text("1\n", encoding="utf-8")
        self._git("add", "a.txt")
        self._git("commit", "-q", "-m", "inicial")
        # Semeia a main do remoto antes de instalar o hook (como o GitHub já tem a main).
        self._git("push", "-q", "origin", "main")
        self._git("branch", "--set-upstream-to=origin/main", "main")
        r = subprocess.run(
            ["bash", str(INSTALADOR)], cwd=self.clone, env=self.env,
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        (self.clone / "a.txt").write_text("2\n", encoding="utf-8")
        self._git("commit", "-q", "-am", "mudanca")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _git(self, *args: str, cwd: Path | None = None) -> None:
        subprocess.run(
            ["git", *args], cwd=cwd or self.clone, env=self.env,
            check=True, capture_output=True, text=True,
        )

    def _push(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "push", *args], cwd=self.clone, env=self.env,
            capture_output=True, text=True, check=False,
        )

    def _sha_remoto(self, ref: str) -> str:
        r = subprocess.run(
            ["git", "--git-dir", str(self.remoto), "rev-parse", "--verify", "-q", ref],
            env=self.env, capture_output=True, text=True, check=False,
        )
        return r.stdout.strip()

    def assertRecusado(self, *args: str) -> None:
        antes = self._sha_remoto("refs/heads/main")
        r = self._push(*args)
        self.assertNotEqual(r.returncode, 0, f"push {args} deveria falhar")
        self.assertIn("VTX-225", r.stderr)
        self.assertEqual(self._sha_remoto("refs/heads/main"), antes)

    def test_recusa_push_origin_main(self) -> None:
        self.assertRecusado("origin", "main")

    def test_recusa_head_main(self) -> None:
        self.assertRecusado("origin", "HEAD:main")

    def test_recusa_refs_heads_main(self) -> None:
        self.assertRecusado("origin", "HEAD:refs/heads/main")

    def test_recusa_push_sem_argumentos_com_upstream_main(self) -> None:
        self.assertRecusado()

    def test_recusa_apagar_main(self) -> None:
        self.assertRecusado("origin", ":main")

    def test_recusa_all(self) -> None:
        self.assertRecusado("--all", "origin")

    def test_branch_do_pr_passa(self) -> None:
        self._git("switch", "-q", "-c", "vtx-999-teste")
        r = self._push("-u", "origin", "vtx-999-teste")
        self.assertEqual(r.returncode, 0, r.stderr)
        # Depois do -u, `git push` sem argumentos também passa (upstream não é main).
        (self.clone / "a.txt").write_text("3\n", encoding="utf-8")
        self._git("commit", "-q", "-am", "outra")
        r = self._push()
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_nome_parecido_e_tag_passam(self) -> None:
        r = self._push("origin", "HEAD:main-hotfix")
        self.assertEqual(r.returncode, 0, r.stderr)
        self._git("tag", "v0.0.1")
        r = self._push("origin", "v0.0.1")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_limite_no_verify_pula_o_hook(self) -> None:
        # Limite documentado: --no-verify pula o hook (negado no .cursor/cli.json e
        # coberto no servidor só pelo ruleset, quando ativado).
        r = self._push("--no-verify", "origin", "main")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_instalador_idempotente_e_sem_hookspath(self) -> None:
        r = subprocess.run(
            ["bash", str(INSTALADOR)], cwd=self.clone, env=self.env,
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        cfg = subprocess.run(
            ["git", "config", "--get", "core.hooksPath"], cwd=self.clone,
            env=self.env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(cfg.stdout.strip(), "")

    def test_instalador_nao_sobrescreve_hook_alheio(self) -> None:
        destino = self.clone / ".git" / "hooks" / "pre-push"
        destino.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        r = subprocess.run(
            ["bash", str(INSTALADOR)], cwd=self.clone, env=self.env,
            capture_output=True, text=True, check=False,
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("exit 0", destino.read_text(encoding="utf-8"))


class TestRulesetMain(unittest.TestCase):
    """Testa o retrato versionado reconciliado com o ruleset vivo (VTX-250).

    Não consulta nem comprova aplicação no GitHub; a conferência
    somente-leitura está na evidência da VTX-250.
    """

    def setUp(self) -> None:
        self.ruleset = json.loads(RULESET.read_text(encoding="utf-8"))

    def test_alvo_e_regras(self) -> None:
        r = self.ruleset
        self.assertEqual(r["target"], "branch")
        self.assertEqual(r["enforcement"], "active")
        self.assertEqual(r["conditions"]["ref_name"]["include"], ["refs/heads/main"])
        tipos = {regra["type"] for regra in r["rules"]}
        self.assertEqual(
            tipos, {"deletion", "non_fast_forward", "pull_request", "required_status_checks"}
        )
        self.assertEqual(r.get("bypass_actors", []), [])

    def test_parametros_obrigatorios_da_api(self) -> None:
        regras = {regra["type"]: regra for regra in self.ruleset["rules"]}
        pr = regras["pull_request"]["parameters"]
        for chave in (
            "dismiss_stale_reviews_on_push",
            "require_code_owner_review",
            "require_last_push_approval",
            "required_approving_review_count",
            "required_review_thread_resolution",
        ):
            self.assertIn(chave, pr)
        # Conta única: o autor não aprova o próprio PR; o veredito do revisor fica no script.
        self.assertEqual(pr["required_approving_review_count"], 0)
        sc = regras["required_status_checks"]["parameters"]
        self.assertIn("strict_required_status_checks_policy", sc)
        self.assertTrue(sc["required_status_checks"])

    def test_checks_existem_no_workflow(self) -> None:
        jobs = set(yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"])
        regras = {regra["type"]: regra for regra in self.ruleset["rules"]}
        checks = regras["required_status_checks"]["parameters"]["required_status_checks"]
        contextos = {check["context"] for check in checks}
        self.assertEqual(contextos, {"unittest", "lint-python", "qualidade", "ci-required"})
        for check in checks:
            self.assertIn(check["context"], jobs)
            self.assertEqual(check["integration_id"], 15368)  # GitHub Actions (gh api /apps/github-actions)


class TestDocumentacao(unittest.TestCase):
    def test_cursor_md_e_agents_citam_o_hook(self) -> None:
        cursor = (RAIZ / "knowledge/ferramentas/ia-dev/cursor.md").read_text(encoding="utf-8")
        self.assertIn("scripts/instalar_hooks.sh", cursor)
        self.assertIn("--no-verify", cursor)
        self.assertIn("protecao-main.json", cursor)
        self.assertIn("scripts/instalar_hooks.sh", (RAIZ / "AGENTS.md").read_text(encoding="utf-8"))

    def test_hook_executavel(self) -> None:
        self.assertTrue(os.access(HOOK, os.X_OK))


if __name__ == "__main__":
    unittest.main()
