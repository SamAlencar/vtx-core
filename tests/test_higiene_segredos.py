"""VTX-173: .gitignore, .env.example e pre-commit com gitleaks na raiz."""
from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _linhas_gitignore() -> set[str]:
    texto = (RAIZ / ".gitignore").read_text(encoding="utf-8")
    return {linha.strip() for linha in texto.splitlines() if linha.strip() and not linha.strip().startswith("#")}


def _ignorado(rel: str) -> bool:
    r = subprocess.run(
        ["git", "-C", str(RAIZ), "check-ignore", "-q", rel],
        check=False,
    )
    return r.returncode == 0


class TestHigieneSegredos(unittest.TestCase):
    def test_gitignore_cobre_segredos_e_artefatos(self):
        linhas = _linhas_gitignore()
        for trecho in (".env", ".env.*", "!.env.example", "node_modules/", "dist/", "*.db", "*.sqlite", ".venv/"):
            self.assertIn(trecho, linhas)
        for caminho in (".env", ".env.local", "segredo.db", "segredo.sqlite", "node_modules/x", "dist/x", ".venv/x"):
            self.assertTrue(_ignorado(caminho), caminho)
        self.assertFalse(_ignorado(".env.example"))

    def test_env_example_existe_e_sem_segredo(self):
        path = RAIZ / ".env.example"
        self.assertTrue(path.is_file())
        texto = path.read_text(encoding="utf-8")
        self.assertIn(".env", texto)
        for suspeito in ("sk-", "ghp_", "AKIA", "-----BEGIN"):
            self.assertNotIn(suspeito, texto)

    def test_pre_commit_usa_gitleaks_alinhado_ao_ci(self):
        pre = (RAIZ / ".pre-commit-config.yaml").read_text(encoding="utf-8")
        self.assertIn("gitleaks", pre)
        self.assertIn("v8.30.1", pre)
        ci = (RAIZ / ".github/workflows/testes.yml").read_text(encoding="utf-8")
        self.assertIn('GITLEAKS_VERSION: "8.30.1"', ci)
        readme = (RAIZ / "README.md").read_text(encoding="utf-8")
        self.assertIn("pre-commit install", readme)
        self.assertIn("gitleaks", readme)

    def test_ci_valida_o_hook_pre_commit(self):
        """VTX-191: o job qualidade valida a configuração e executa o hook Gitleaks."""
        ci = (RAIZ / ".github/workflows/testes.yml").read_text(encoding="utf-8")
        self.assertIn("pre-commit validate-config .pre-commit-config.yaml", ci)
        self.assertIn("pre-commit run gitleaks --files .pre-commit-config.yaml", ci)
        comando = '"$RUNNER_TEMP/gitleaks/gitleaks" detect --no-banner --redact'
        self.assertIn(comando, ci)
        self.assertLess(ci.index(comando), ci.index("pre-commit validate-config"))

    def test_ci_gitleaks_varre_historico_completo(self):
        """VTX-252: impede regressão para varredura limitada ao diff/último commit."""
        ci = (RAIZ / ".github/workflows/testes.yml").read_text(encoding="utf-8")
        job = re.search(r"(?ms)^  qualidade:\s*\n(.*?)(?=^  [A-Za-z0-9_-]+:\s*$|\Z)", ci)
        self.assertIsNotNone(job, "o workflow deve declarar o job qualidade")
        conteudo_job = job.group(1)
        checkout_com_historico = re.search(
            r"(?m)^\s*- uses: actions/checkout@[0-9a-f]{40}\s+# v[0-9]+\.[0-9]+\.[0-9]+\s*\n\s*with:\s*\n\s*fetch-depth: 0\s*$",
            conteudo_job,
        )
        self.assertIsNotNone(checkout_com_historico, "o checkout do job qualidade deve usar fetch-depth: 0")
        comando = next(
            (linha for linha in conteudo_job.splitlines() if 'gitleaks" detect' in linha),
            "",
        )
        self.assertTrue(comando, "o job qualidade deve executar Gitleaks")
        self.assertNotIn("--log-opts", comando)
        self.assertIn("--redact", comando)


if __name__ == "__main__":
    unittest.main()
