"""Testes contratuais do Doctor de ambiente (VTX-270)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.doctor import ARQUIVOS_BASE, diagnosticar

VERSOES = {
    "--version": "uv 0.10.0",
    "node": "v24.1.0",
    "npm": "11.21.1",
    "git": "git version 2.50.1",
    "ruff": "ruff 0.17.7",
    "mypy": "mypy 2.4.1 (compiled: yes)",
    "coverage": "Coverage.py, version 7.10.6",
}


class TestDoctor(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        for nome in ARQUIVOS_BASE:
            caminho = self.raiz / nome
            if nome.endswith(("prompts", "rules")):
                caminho.mkdir(parents=True)
            else:
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_text("fixture\n", encoding="utf-8")
        (self.raiz / ".env.example").write_text(
            "# OPCIONAL=valor\n", encoding="utf-8"
        )
        (self.raiz / ".venv").mkdir()
        # Ambiente válido de editor para os testes do Doctor base.
        for pasta in (".githooks", "scripts", ".github/hooks", ".github/prompts",
                      ".github/agents", ".cursor/rules", ".vscode", "agents"):
            (self.raiz / pasta).mkdir(parents=True, exist_ok=True)
        (self.raiz / ".githooks/pre-push").write_text("#!/bin/sh\n", encoding="utf-8")
        (self.raiz / ".githooks/pre-push").chmod(0o755)
        (self.raiz / "scripts/instalar_hooks.sh").write_text("#!/bin/sh\n", encoding="utf-8")
        (self.raiz / "scripts/instalar_hooks.sh").chmod(0o755)
        (self.raiz / ".github/hooks/bloquear_segredo.py").write_text("pass\n", encoding="utf-8")
        (self.raiz / ".github/hooks/guardrails.json").write_text(
            json.dumps({"version": 1, "hooks": {"preToolUse": [{"bash": "python3 .github/hooks/bloquear_segredo.py"}]}}),
            encoding="utf-8")
        (self.raiz / ".github/prompts/exec.prompt.md").write_text("# Prompt\n", encoding="utf-8")
        (self.raiz / ".github/agents/qa.agent.md").write_text("# QA\n", encoding="utf-8")
        (self.raiz / ".cursor/rules/base.mdc").write_text("# Regra\n", encoding="utf-8")
        (self.raiz / "agents/qa.md").write_text("# QA\n", encoding="utf-8")
        (self.raiz / ".vscode/mcp.json").write_text('{"servers": {}}', encoding="utf-8")
        self.caminhos = {
            "uv": "/bin/uv",
            "node": "/bin/node",
            "npm": "/bin/npm",
            "git": "/bin/git",
        }

    def tearDown(self):
        self.tmp.cleanup()

    def localizar(self, nome):
        return self.caminhos.get(nome)

    def executar_ok(self, comando):
        executavel = Path(comando[0]).name
        if executavel == "uv" and len(comando) == 2:
            saida = VERSOES["--version"]
        elif executavel == "uv":
            saida = VERSOES.get(comando[-2], "")
        else:
            saida = VERSOES.get(executavel, "")
        return SimpleNamespace(returncode=0, stdout=saida, stderr="")

    def test_toolchain_compativel_passa(self):
        self.assertEqual(
            diagnosticar(
                self.raiz,
                ambiente={},
                localizar=self.localizar,
                executar=self.executar_ok,
                versao_python=(3, 12, 1),
            ),
            [],
        )

    def test_python_node_e_ferramenta_com_versao_errada_falham(self):
        def executar(comando):
            resultado = self.executar_ok(comando)
            executavel = Path(comando[0]).name
            if executavel == "node":
                return SimpleNamespace(returncode=0, stdout="v22.4.0", stderr="")
            if executavel == "npm":
                return SimpleNamespace(returncode=0, stdout="10.9.4", stderr="")
            if executavel == "uv" and len(comando) > 2 and comando[-2] == "ruff":
                return SimpleNamespace(returncode=0, stdout="ruff 0.16.0", stderr="")
            return resultado

        problemas = diagnosticar(
            self.raiz,
            ambiente={},
            localizar=self.localizar,
            executar=executar,
            versao_python=(3, 11, 9),
        )
        texto = "\n".join(problemas)
        self.assertIn("Python 3.11.9", texto)
        self.assertIn("Node.js v22.4.0", texto)
        self.assertIn("npm 10.9.4", texto)
        self.assertIn("ruff 0.16.0", texto)

    def test_ferramentas_ausentes_falham_com_instrucao(self):
        self.caminhos.pop("node")
        self.caminhos.pop("npm")

        def executar(comando):
            if comando[-2:] == ["mypy", "--version"]:
                return SimpleNamespace(returncode=127, stdout="", stderr="not found")
            return self.executar_ok(comando)

        problemas = diagnosticar(
            self.raiz,
            ambiente={},
            localizar=self.localizar,
            executar=executar,
            versao_python=(3, 12, 0),
        )
        texto = "\n".join(problemas)
        self.assertIn("Node.js não encontrado", texto)
        self.assertIn("npm não encontrado", texto)
        self.assertIn("mypy indisponível", texto)
        self.assertIn("uv sync --locked --extra dev", texto)

    def test_variaveis_ativas_sao_exigidas_sem_expor_valores(self):
        (self.raiz / ".env.example").write_text(
            "# TOKEN_OPCIONAL=\nAPI_ENDPOINT=https://example.invalid\n"
            "export OUTRA_OBRIGATORIA=\n",
            encoding="utf-8",
        )
        problemas = diagnosticar(
            self.raiz,
            ambiente={"API_ENDPOINT": ""},
            localizar=self.localizar,
            executar=self.executar_ok,
            versao_python=(3, 12, 0),
        )
        texto = "\n".join(problemas)
        self.assertIn("API_ENDPOINT", texto)
        self.assertIn("OUTRA_OBRIGATORIA", texto)
        self.assertNotIn("example.invalid", texto)
        self.assertNotIn("TOKEN_OPCIONAL", texto)

    def test_valor_de_variavel_presente_nao_aparece_na_saida(self):
        segredo = "nao-imprimir-este-valor"
        (self.raiz / ".env.example").write_text("API_TOKEN=\n", encoding="utf-8")
        problemas = diagnosticar(
            self.raiz,
            ambiente={"API_TOKEN": segredo},
            localizar=self.localizar,
            executar=self.executar_ok,
            versao_python=(3, 12, 0),
        )
        self.assertEqual(problemas, [])
        self.assertNotIn(segredo, "\n".join(problemas))

    def test_ferramentas_python_usam_projeto_da_raiz(self):
        comandos = []

        def executar(comando):
            comandos.append(list(comando))
            return self.executar_ok(comando)

        problemas = diagnosticar(
            self.raiz,
            ambiente={},
            localizar=self.localizar,
            executar=executar,
            versao_python=(3, 12, 0),
        )
        self.assertEqual(problemas, [])
        comandos_uv = [c for c in comandos if Path(c[0]).name == "uv" and len(c) > 2]
        self.assertTrue(comandos_uv)
        for comando in comandos_uv:
            self.assertIn("--project", comando)
            self.assertIn(str(self.raiz), comando)
            self.assertIn("--no-sync", comando)

    def test_ausencia_de_arquivo_base_falha(self):
        (self.raiz / "AGENTS.md").unlink()
        problemas = diagnosticar(
            self.raiz,
            ambiente={},
            localizar=self.localizar,
            executar=self.executar_ok,
            versao_python=(3, 12, 0),
        )
        self.assertTrue(any("falta AGENTS.md" in item for item in problemas))


class TestDoctorEditor(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        for pasta in (".githooks", "scripts", ".github/hooks", ".github/prompts",
                      ".github/agents", ".cursor/rules", ".vscode", "agents"):
            (self.raiz / pasta).mkdir(parents=True, exist_ok=True)
        (self.raiz / ".githooks/pre-push").write_text("#!/bin/sh\n", encoding="utf-8")
        (self.raiz / ".githooks/pre-push").chmod(0o755)
        (self.raiz / "scripts/instalar_hooks.sh").write_text("#!/bin/sh\n", encoding="utf-8")
        (self.raiz / "scripts/instalar_hooks.sh").chmod(0o755)
        (self.raiz / ".github/hooks/bloquear_segredo.py").write_text("pass\n", encoding="utf-8")
        (self.raiz / ".github/hooks/guardrails.json").write_text(
            json.dumps({"version": 1, "hooks": {"preToolUse": [{"bash": "python3 .github/hooks/bloquear_segredo.py"}]}}),
            encoding="utf-8")
        (self.raiz / ".github/prompts/executar.prompt.md").write_text("# Prompt\n", encoding="utf-8")
        (self.raiz / ".github/agents/qa.agent.md").write_text("# QA\n", encoding="utf-8")
        (self.raiz / ".cursor/rules/base.mdc").write_text("# Regra\n", encoding="utf-8")
        (self.raiz / "agents/qa.md").write_text("# QA\n", encoding="utf-8")
        (self.raiz / ".vscode/mcp.json").write_text('{"servers": {}}', encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_cinco_categorias_validas_nao_geram_diagnostico(self):
        problemas = []
        from scripts.doctor import _diagnosticar_editor
        _diagnosticar_editor(self.raiz, problemas)
        self.assertEqual(problemas, [])

    def test_ausencia_de_cada_categoria_indica_correcao_exata(self):
        from scripts.doctor import _diagnosticar_editor
        casos = [
            (".githooks/pre-push", ".githooks/pre-push"),
            (".cursor/rules/base.mdc", ".cursor/rules"),
            (".github/prompts/executar.prompt.md", ".github/prompts"),
            (".github/agents/qa.agent.md", ".github/agents"),
            ("agents/qa.md", "agents"),
            (".vscode/mcp.json", ".vscode/mcp.json"),
        ]
        for arquivo, esperado in casos:
            with self.subTest(arquivo=arquivo):
                caminho = self.raiz / arquivo
                conteudo = caminho.read_bytes()
                caminho.unlink()
                problemas = []
                _diagnosticar_editor(self.raiz, problemas)
                self.assertTrue(any(esperado in item for item in problemas), problemas)
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_bytes(conteudo)

    def test_json_mcp_invalido_e_schema_invalido_sao_diagnosticados(self):
        from scripts.doctor import _diagnosticar_editor
        mcp = self.raiz / ".vscode/mcp.json"
        mcp.write_text("{", encoding="utf-8")
        problemas = []
        _diagnosticar_editor(self.raiz, problemas)
        self.assertTrue(any(".vscode/mcp.json contém JSON inválido" in item for item in problemas))
        mcp.write_text('{"servers": []}', encoding="utf-8")
        problemas = []
        _diagnosticar_editor(self.raiz, problemas)
        self.assertTrue(any("servers como objeto" in item for item in problemas))

    def test_hook_sem_permissao_de_execucao_indica_chmod(self):
        from scripts.doctor import _diagnosticar_editor
        (self.raiz / ".githooks/pre-push").chmod(0o644)
        problemas = []
        _diagnosticar_editor(self.raiz, problemas)
        self.assertTrue(any("chmod +x .githooks/pre-push" in item for item in problemas), problemas)

    def test_servidor_mcp_sem_command_ou_url_eh_diagnosticado(self):
        from scripts.doctor import _diagnosticar_editor
        (self.raiz / ".vscode/mcp.json").write_text(
            json.dumps({"servers": {"quebrado": {"args": []}, "ok": {"command": "uvx"}}}),
            encoding="utf-8")
        problemas = []
        _diagnosticar_editor(self.raiz, problemas)
        self.assertTrue(any("servidor MCP 'quebrado'" in item for item in problemas), problemas)
        self.assertFalse(any("servidor MCP 'ok'" in item for item in problemas), problemas)

    def test_hook_referencia_script_ausente(self):
        from scripts.doctor import _diagnosticar_editor
        (self.raiz / ".github/hooks/bloquear_segredo.py").unlink()
        problemas = []
        _diagnosticar_editor(self.raiz, problemas)
        self.assertTrue(any("bloquear_segredo.py" in item for item in problemas))


if __name__ == "__main__":
    unittest.main()
