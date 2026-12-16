"""Contrato de segurança do download do Gitleaks no workflow principal."""

from __future__ import annotations

import re
import unittest
from pathlib import Path


class TestGitleaksWorkflowContract(unittest.TestCase):
    def test_checksum_pinned_and_verified_before_extracting_or_running(self) -> None:
        workflow = (
            Path(__file__).resolve().parents[1]
            / ".github"
            / "workflows"
            / "testes.yml"
        ).read_text(encoding="utf-8")

        checksum_match = re.search(
            r'GITLEAKS_SHA256:\s*"([0-9a-f]{64})"', workflow
        )
        self.assertIsNotNone(checksum_match, "SHA-256 fixo de 64 caracteres ausente")
        self.assertEqual(
            checksum_match.group(1) if checksum_match else None,
            "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb",
        )

        bloco_match = re.search(
            r"      - name: Gitleaks no histórico completo\n"
            r"        env:\n(?P<env>(?:          .*\n)+)"
            r"        run: \|\n(?P<run>(?:          .*\n)+)",
            workflow,
        )
        self.assertIsNotNone(bloco_match, "Etapa principal do Gitleaks ausente")
        if bloco_match is None:
            return

        env = bloco_match.group("env")
        run = bloco_match.group("run")
        self.assertIn('GITLEAKS_VERSION: "8.30.1"', env)
        self.assertIn("set -euo pipefail", run)
        self.assertIn("curl -sSfL", run)
        self.assertIn("-o \"$arquivo_gitleaks\"", run)
        self.assertIn("sha256sum --check --strict", run)
        self.assertIn('tar -xzf "$arquivo_gitleaks"', run)
        self.assertIn('"$RUNNER_TEMP/gitleaks/gitleaks" detect', run)

        linhas = run.splitlines()
        verificacao = next(
            i for i, linha in enumerate(linhas) if "sha256sum --check --strict" in linha
        )
        extracao = next(i for i, linha in enumerate(linhas) if "tar -xzf" in linha)
        execucao = next(
            i
            for i, linha in enumerate(linhas)
            if '"$RUNNER_TEMP/gitleaks/gitleaks" detect' in linha
        )
        self.assertLess(verificacao, extracao)
        self.assertLess(extracao, execucao)
        self.assertNotIn("| tar", run)


if __name__ == "__main__":
    unittest.main()
