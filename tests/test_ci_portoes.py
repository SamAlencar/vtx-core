"""Regressão dos portões de CI usados pela proteção da main."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
JOBS_OBRIGATORIOS = {
    "unittest",
    "lint-python",
    "lint-markdown",
    "ifc-web",
    "web-next",
    "web-gerado",
    "site",
    "site-gerado",
    "api",
    "api-gerado",
    "qualidade",
}


class TestCiPortoes(unittest.TestCase):
    def test_push_do_workflow_fica_restrito_a_main(self):
        texto = (RAIZ / ".github/workflows/testes.yml").read_text(encoding="utf-8")
        self.assertRegex(
            texto,
            r"(?ms)^on:\s*\n  push:\s*\n    branches:\s*\[main\]\s*\n  pull_request:",
        )

    def test_ci_required_agrega_todos_os_jobs_obrigatorios(self):
        caminho = RAIZ / ".github/workflows/testes.yml"
        workflow = yaml.safe_load(caminho.read_text(encoding="utf-8"))
        gate = workflow["jobs"]["ci-required"]
        self.assertEqual(gate["name"], "ci-required")
        self.assertEqual(gate["if"], "always()")
        self.assertEqual(set(gate["needs"]), JOBS_OBRIGATORIOS)
        etapa = gate["steps"][0]
        self.assertIn("NEEDS_JSON", etapa["env"])
        self.assertIn("toJSON(needs)", etapa["env"]["NEEDS_JSON"])
        self.assertIn('job["result"] != "success"', etapa["run"])
        self.assertIn("sys.exit(1)", etapa["run"])


if __name__ == "__main__":
    unittest.main()
