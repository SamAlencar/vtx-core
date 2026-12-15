"""VTX-249: contrato de segurança do watchdog agendado somente leitura."""
from pathlib import Path
import unittest

import yaml


RAIZ = Path(__file__).resolve().parents[1]
WORKFLOW = RAIZ / ".github" / "workflows" / "vtx-249-verificar-painel.yml"


class TestWorkflowVtx249(unittest.TestCase):
    def test_agendamento_e_somente_leitura(self):
        texto = WORKFLOW.read_text(encoding="utf-8")
        fluxo = yaml.load(texto, Loader=yaml.BaseLoader)

        self.assertEqual(fluxo["on"]["schedule"], [{"cron": "17,47 * * * *"}])
        self.assertEqual(set(fluxo["on"]), {"schedule"})
        self.assertEqual(fluxo["permissions"], {"contents": "read"})
        self.assertEqual(fluxo["jobs"]["verificar"]["permissions"], {"contents": "read"})
        comandos = "\n".join(
            passo.get("run", "") for passo in fluxo["jobs"]["verificar"]["steps"]
        )
        self.assertIn("scripts/verificar_painel.py --json", comandos)
        self.assertNotIn("secrets.", texto)
        self.assertNotIn("workflow_dispatch", texto)
        self.assertNotIn("curl ", comandos)
        self.assertNotIn("gh ", comandos)


if __name__ == "__main__":
    unittest.main()
