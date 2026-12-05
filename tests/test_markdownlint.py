"""VTX-181: markdownlint no CI com 0 erros; config e ignores justificados."""

from __future__ import annotations

import json
import re
import subprocess
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
CONFIG = RAIZ / ".markdownlint-cli2.jsonc"
FERRAMENTA = RAIZ / "scripts" / "markdownlint"
BINARIO = FERRAMENTA / "node_modules" / ".bin" / "markdownlint-cli2"
WORKFLOW = RAIZ / ".github" / "workflows" / "testes.yml"
VERSAO = "0.24.2"

# Regras de estilo desligadas (justificativa em knowledge/engenharia/padroes-de-codigo.md §2).
DESLIGADAS = {"MD013", "MD022", "MD028", "MD031", "MD032", "MD034", "MD036", "MD049", "MD050", "MD058", "MD060"}


class TestMarkdownlint(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = json.loads(CONFIG.read_text(encoding="utf-8"))

    def test_regras_desligadas_sao_as_documentadas(self) -> None:
        regras = self.cfg["config"]
        self.assertTrue(regras.get("default"))
        desligadas = {k for k, v in regras.items() if v is False}
        self.assertEqual(desligadas, DESLIGADAS)
        doc = (RAIZ / "knowledge/engenharia/padroes-de-codigo.md").read_text(encoding="utf-8")
        for regra in DESLIGADAS:
            self.assertIn(regra, doc)
        self.assertEqual(regras["MD033"], {"allowed_elements": ["a"]})

    def test_ignores_justificados(self) -> None:
        for padrao in self.cfg["ignores"]:
            if padrao == "**/node_modules/**":
                continue
            if padrao == "knowledge/ROADMAP.md":
                self.assertIn("gerar_roadmap.py", (RAIZ / padrao).read_text(encoding="utf-8"))
                continue
            m = re.fullmatch(r"(\.cursor/skills/[a-z-]+)/\*\*", padrao)
            self.assertIsNotNone(m, f"ignore sem justificativa: {padrao}")
            assert m is not None
            origem = (RAIZ / m.group(1) / "ORIGEM.md").read_text(encoding="utf-8")
            self.assertIn("github.com/obra/superpowers", origem)

    def test_versao_fixada(self) -> None:
        pacote = json.loads((FERRAMENTA / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(pacote["devDependencies"]["markdownlint-cli2"], VERSAO)
        lock = json.loads((FERRAMENTA / "package-lock.json").read_text(encoding="utf-8"))
        self.assertEqual(lock["packages"]["node_modules/markdownlint-cli2"]["version"], VERSAO)

    def test_job_no_ci(self) -> None:
        wf = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
        job = wf["jobs"]["lint-markdown"]
        self.assertEqual(job["permissions"], {"contents": "read"})
        comandos = "\n".join(p.get("run", "") for p in job["steps"])
        self.assertIn("npm ci --ignore-scripts", comandos)
        self.assertIn("markdownlint-cli2", comandos)

    def test_lint_sai_zero(self) -> None:
        if not BINARIO.exists():
            self.skipTest("markdownlint-cli2 não instalado (o job lint-markdown do CI roda)")
        r = subprocess.run([str(BINARIO)], cwd=RAIZ, capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
