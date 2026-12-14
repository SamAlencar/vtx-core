"""VTX-241: hooks determinísticos e MCP sem segredo, menor privilégio."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HOOKS = RAIZ / ".github" / "hooks" / "guardrails.json"
MCP = RAIZ / ".vscode" / "mcp.json"
SCRIPT = RAIZ / ".github" / "hooks" / "bloquear_segredo.py"
SCRIPT_TEMPLATE = RAIZ / "templates/projeto/.github/hooks/bloquear_segredo.py"


def _decidir(payload) -> dict:
    spec = importlib.util.spec_from_file_location("bloquear_segredo", SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo.decidir(payload)


class TestVscodeHooksMcp(unittest.TestCase):
    def test_json_valido_e_estrutura(self):
        hooks = json.loads(HOOKS.read_text(encoding="utf-8"))
        self.assertEqual(hooks["version"], 1)
        self.assertIn("preToolUse", hooks["hooks"])
        comando = hooks["hooks"]["preToolUse"][0]["bash"]
        self.assertIn(".github/hooks/bloquear_segredo.py", comando)
        self.assertTrue(SCRIPT.is_file())
        mcp = json.loads(MCP.read_text(encoding="utf-8"))
        self.assertEqual(mcp, {"servers": {}})

    def test_sem_segredo_versionado(self):
        for caminho in (HOOKS, MCP):
            texto = caminho.read_text(encoding="utf-8")
            self.assertIsNone(
                re.search(r"(ghp_|github_pat_|sk-|AKIA|-----BEGIN)", texto), str(caminho)
            )

    def test_copia_do_hook_no_template_permanece_identica(self):
        self.assertEqual(SCRIPT.read_bytes(), SCRIPT_TEMPLATE.read_bytes())

    def test_hook_nega_segredo_e_git_perigoso(self):
        negados = [
            {"toolArgs": {"path": ".env"}},
            {"toolArgs": {"path": "certs/producao.pem"}},
            {"toolArgs": {"command": "cat ~/.ssh/id_ed25519"}},
            {"toolArgs": {"command": "git push --force origin branch"}},
            {"toolArgs": {"command": "git push origin main"}},
            {"tool_input": {"command": "gh secret list"}},
        ]
        for payload in negados:
            with self.subTest(payload=payload):
                decisao = _decidir(payload)
                self.assertEqual(decisao["permissionDecision"], "deny")
                self.assertTrue(decisao["permissionDecisionReason"])

    def test_hook_permite_trabalho_normal_com_envelope_valido(self):
        permitidos = [
            {"toolArgs": {"path": "knowledge/INDEX.md"}},
            {"toolArgs": {"command": "python3 -m unittest"}},
            {"toolArgs": {"command": "git push origin vtx-241-hooks"}},
            {"toolArgs": {}},
            {"tool_input": {"command": "python3 -m unittest"}},
        ]
        for payload in permitidos:
            with self.subTest(payload=payload):
                self.assertEqual(_decidir(payload)["permissionDecision"], "allow")

    def test_payload_ausente_ou_estruturalmente_invalido_falha_fechado(self):
        invalidos = [
            None,
            [],
            "x",
            7,
            {},
            {"toolArgs": None},
            {"toolArgs": []},
            {"toolArgs": "não é JSON"},
            {"toolArgs": "[]"},
            {"tool_input": None},
            {"tool_input": "{"},
            {"toolArgs": {}, "tool_input": {}},
        ]
        for payload in invalidos:
            with self.subTest(payload=payload):
                decisao = _decidir(payload)
                self.assertEqual(decisao["permissionDecision"], "deny")
                self.assertIn("payload", decisao["permissionDecisionReason"])
                self.assertIn("fail-closed", decisao["permissionDecisionReason"])

    def test_mapa_registra_dono_permissao_e_desligar(self):
        mapa = (RAIZ / "knowledge" / "templates" / "vscode" / "README.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Hooks e MCP na VTX-241", mapa)
        self.assertIn("guardrails.json", mapa)
        self.assertIn("mcp.json", mapa)
        self.assertIn("payload inválido resulta em deny (fail closed)", mapa)


class TestHookFormatoOficial(unittest.TestCase):
    def _rodar(self, payload):
        r = subprocess.run(
            [sys.executable, ".github/hooks/bloquear_segredo.py"],
            input=json.dumps(payload), capture_output=True, text=True, check=True,
        )
        return json.loads(r.stdout)["permissionDecision"]

    def _rodar_bruto(self, entrada):
        r = subprocess.run(
            [sys.executable, ".github/hooks/bloquear_segredo.py"],
            input=entrada, capture_output=True, text=True, check=True,
        )
        return json.loads(r.stdout)["permissionDecision"]

    def test_toolArgs_string_json(self):
        self.assertEqual("deny", self._rodar({"toolArgs": json.dumps({"command": "cat .env"})}))
        self.assertEqual("deny", self._rodar({"toolArgs": json.dumps({"path": ".env"})}))
        self.assertEqual("allow", self._rodar({"toolArgs": json.dumps({"command": "cat .env.example"})}))
        self.assertEqual("allow", self._rodar({"toolArgs": json.dumps({"command": "git rm -r --cached x"})}))
        self.assertEqual("allow", self._rodar({"toolArgs": json.dumps({"command": "git push origin fix/main-menu"})}))
        self.assertEqual("deny", self._rodar({"toolArgs": json.dumps({"command": "git push origin main"})}))
        self.assertEqual("deny", self._rodar({"toolArgs": json.dumps({"command": "sudo ls"})}))
        for cmd in ("rm -R build", "rm -f -r build", "rm --recursive build",
                    "git push origin HEAD:refs/heads/main", "git push origin feature:main",
                    "cat .env.example.local", " rm -rf build", "echo a\\nrm -rf build",
                    "/bin/rm -rf x", "$(rm -rf x)", " sudo ls", "echo a\\nsudo ls", "(sudo ls)", "$(sudo ls)"):
            self.assertEqual("deny", self._rodar({"toolArgs": json.dumps({"command": cmd})}), cmd)

    def test_entrada_stdin_ilegivel_falha_fechado(self):
        self.assertEqual("deny", self._rodar_bruto("{"))
        self.assertEqual("deny", self._rodar_bruto("null"))
        self.assertEqual("deny", self._rodar_bruto("[]"))


if __name__ == "__main__":
    unittest.main()
