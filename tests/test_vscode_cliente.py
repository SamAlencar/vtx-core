"""VTX-242: superfície VS Code no cliente, sem caminho só do vtx-core."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from sincronizar_regras import GERIDOS

PROIBIDOS = ("knowledge/", "templates/projeto", "backlog/", "agents/orquestrador.md")


class TestVscodeCliente(unittest.TestCase):
    def test_geridos_cobre_vscode_e_skills(self):
        destinos = {destino for _, destino in GERIDOS}
        for esperado in (
            ".github/copilot-instructions.md",
            ".github/instructions/testes-api.instructions.md",
            ".github/prompts/executar-tarefa.prompt.md",
            ".github/agents/revisor.agent.md",
            ".github/skills/brainstorming/SKILL.md",
            ".github/hooks/guardrails.json",
            ".vscode/mcp.json",
            ".cursor/skills/brainstorming/SKILL.md",
        ):
            self.assertIn(esperado, destinos)
        for origem, _ in GERIDOS:
            self.assertTrue((RAIZ / origem).is_file(), origem)

    def test_sem_caminho_so_do_vtx_core(self):
        for origem, destino in GERIDOS:
            if destino.startswith((".github/", ".vscode/")):
                texto = (RAIZ / origem).read_text(encoding="utf-8", errors="ignore")
                for proibido in PROIBIDOS:
                    self.assertNotIn(proibido, texto, f"{origem}: {proibido}")

    def test_cliente_simulado_verificar_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            cliente = Path(tmp)
            script = RAIZ / "scripts" / "sincronizar_regras.py"
            r = subprocess.run(
                [sys.executable, str(script), str(cliente)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((cliente / ".github" / "copilot-instructions.md").is_file())
            self.assertTrue((cliente / ".vscode" / "mcp.json").is_file())
            r = subprocess.run(
                [sys.executable, str(script), "--verificar", str(cliente)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_agents_template_duas_superficies(self):
        texto = (RAIZ / "templates" / "projeto" / "AGENTS.md").read_text(
            encoding="utf-8"
        )
        self.assertIn(".cursor/rules/", texto)
        self.assertIn(".github/copilot-instructions.md", texto)


if __name__ == "__main__":
    unittest.main()
