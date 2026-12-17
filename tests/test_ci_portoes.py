"""Regressão dos portões de CI usados pela proteção da main."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]


class TestCiPortoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        caminho = RAIZ / ".github/workflows/testes.yml"
        cls.workflow = yaml.safe_load(caminho.read_text(encoding="utf-8"))
        cls.jobs = cls.workflow["jobs"]
        cls.gate = cls.jobs["ci-required"]

    def test_push_do_workflow_fica_restrito_a_main(self):
        texto = (RAIZ / ".github/workflows/testes.yml").read_text(encoding="utf-8")
        self.assertRegex(
            texto,
            r"(?ms)^on:\s*\n  push:\s*\n    branches:\s*\[main\]\s*\n  pull_request:",
        )

    def test_concorrencia_cancela_apenas_execucoes_obsoletas_e_jobs_tem_timeout(self):
        workflow = self.workflow
        concorrencia = workflow.get("concurrency", {})
        self.assertIn("github.workflow", concorrencia.get("group", ""))
        self.assertIn("github.event.pull_request.number", concorrencia.get("group", ""))
        self.assertIn("github.ref", concorrencia.get("group", ""))
        self.assertIs(concorrencia.get("cancel-in-progress"), True)

        # Todo job, inclusive o agregador, tem limite explícito e positivo.
        # Os limites maiores ficam reservados aos pipelines gerados e Lighthouse/e2e.
        self.assertEqual(set(self.jobs), {
            "unittest", "lint-python", "lint-markdown", "npm-audit",
            "ifc-web", "web-next", "web-gerado", "site", "site-gerado",
            "api", "api-gerado", "app-expo", "app-expo-gerado",
            "qualidade", "ci-required",
        })
        for nome, job in self.jobs.items():
            with self.subTest(job=nome):
                self.assertIsInstance(job.get("timeout-minutes"), int)
                self.assertGreater(job["timeout-minutes"], 0)
                self.assertLessEqual(job["timeout-minutes"], 35)

        self.assertEqual(self.jobs["ci-required"]["timeout-minutes"], 5)
        self.assertGreaterEqual(self.jobs["web-gerado"]["timeout-minutes"], 30)
        self.assertGreaterEqual(self.jobs["site-gerado"]["timeout-minutes"], 30)

    def test_ci_required_depende_de_todos_os_outros_jobs(self):
        self.assertEqual(self.gate["name"], "ci-required")
        self.assertEqual(self.gate["if"], "always()")
        self.assertEqual(
            set(self.gate["needs"]),
            set(self.jobs) - {"ci-required"},
            "todo job novo deve ser incluído automaticamente no gate obrigatório",
        )

    def test_script_agregador_avalia_success_failure_skipped_e_cancelled(self):
        comando = self.gate["steps"][0]["run"]
        marcador = "python3 - <<'PY'\n"
        self.assertIn(marcador, comando)
        script = comando.split(marcador, maxsplit=1)[1].rsplit("\nPY", maxsplit=1)[0]
        resultados = {nome: {"result": "success"} for nome in self.gate["needs"]}

        cenarios = (
            ("success", None, 0, None),
            ("failure", "failure", 1, "unittest: failure"),
            ("skipped", "skipped", 1, "unittest: skipped"),
            ("cancelled", "cancelled", 1, "unittest: cancelled"),
        )
        for nome, resultado, esperado, mensagem in cenarios:
            with self.subTest(resultado=nome):
                dados = {chave: dict(valor) for chave, valor in resultados.items()}
                if resultado:
                    dados["unittest"]["result"] = resultado
                ambiente = os.environ.copy()
                ambiente["NEEDS_JSON"] = json.dumps(dados)
                processo = subprocess.run(
                    [sys.executable, "-c", script],
                    env=ambiente,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(processo.returncode, esperado, processo.stderr)
                if mensagem:
                    self.assertIn(mensagem, processo.stdout)


if __name__ == "__main__":
    unittest.main()
