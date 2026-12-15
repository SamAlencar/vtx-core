"""VTX-147: testes do runner (Docker simulado; não prova isolamento do kernel)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sandbox_codigo  # noqa: E402


DIGEST = "python@sha256:" + "a" * 64
CONTAINER_ID = "b" * 64


class TestSandboxExecucao(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.source = Path(self.temporary.name) / "entrada.py"
        self.source.write_text("print('nao capturar')\n", encoding="utf-8")

    def _docker_simulado(self, calls):
        def run(command, **kwargs):
            calls.append((command, kwargs))
            if command[1] == "info":
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["image", "inspect"]:
                return subprocess.CompletedProcess(
                    command, 0, stdout=json.dumps([DIGEST]).encode()
                )
            if command[1] == "run":
                cidfile = Path(next(arg.split("=", 1)[1] for arg in command if arg.startswith("--cidfile=")))
                cidfile.write_text(CONTAINER_ID, encoding="ascii")
                mount = next(arg for arg in command if arg.startswith("type=bind,"))
                workspace = Path(mount.split("src=", 1)[1].split(",dst=", 1)[0])
                self.assertEqual([p.name for p in workspace.iterdir()], ["main.py"])
                self.assertEqual((workspace / "main.py").read_text(encoding="utf-8"), "print('nao capturar')\n")
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["rm", "--force"]:
                return subprocess.CompletedProcess(command, 0)
            self.fail(f"comando Docker inesperado: {command}")
        return run

    def test_executa_somente_arquivo_em_perfil_restrito_e_limpa_container(self):
        calls = []
        with patch("sandbox_codigo.subprocess.run", side_effect=self._docker_simulado(calls)):
            code = sandbox_codigo.executar(self.source, DIGEST)
        self.assertEqual(code, 0)
        run_command = next(command for command, _ in calls if command[1] == "run")
        for flag in (
            "--pull=never", "--network=none", "--read-only", "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true", "--pids-limit=64",
            "--memory=256m", "--cpus=1", "--user=65532:65532",
            "/tmp:rw,noexec,nosuid,nodev,size=16m", "--entrypoint=/usr/bin/python3",
        ):
            self.assertIn(flag, run_command)
        self.assertIn(["docker", "rm", "--force", CONTAINER_ID], [c for c, _ in calls])

    def test_timeout_remove_container_e_preserva_falha(self):
        calls = []

        def run(command, **kwargs):
            if command[1] == "info":
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["image", "inspect"]:
                return subprocess.CompletedProcess(command, 0, stdout=json.dumps([DIGEST]).encode())
            if command[1] == "run":
                cidfile = Path(next(arg.split("=", 1)[1] for arg in command if arg.startswith("--cidfile=")))
                cidfile.write_text(CONTAINER_ID, encoding="ascii")
                raise subprocess.TimeoutExpired(command, 30)
            if command[1:3] == ["rm", "--force"]:
                calls.append(command)
                return subprocess.CompletedProcess(command, 0)
            self.fail(f"comando Docker inesperado: {command}")

        with patch("scripts.sandbox_codigo.subprocess.run", side_effect=run):
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_codigo.executar(self.source, DIGEST)
        self.assertIn(["docker", "rm", "--force", CONTAINER_ID], calls)

    def test_digest_invalido_rejeitado_antes_de_chamar_docker(self):
        with patch("scripts.sandbox_codigo.subprocess.run") as docker:
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_codigo.executar(self.source, "python:latest")
        docker.assert_not_called()

    def test_digest_ausente_na_imagem_local_falha_fechado(self):
        def run(command, **kwargs):
            if command[1] == "info":
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["image", "inspect"]:
                return subprocess.CompletedProcess(command, 0, stdout=b"[]")
            self.fail("não deveria iniciar contêiner")

        with patch("scripts.sandbox_codigo.subprocess.run", side_effect=run):
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_codigo.executar(self.source, DIGEST)

    def test_symlink_e_arquivo_vazio_sao_rejeitados(self):
        link = Path(self.temporary.name) / "link.py"
        link.symlink_to(self.source)
        with patch("scripts.sandbox_codigo.subprocess.run") as docker:
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_codigo.executar(link, DIGEST)
            self.source.write_text("", encoding="utf-8")
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_codigo.executar(self.source, DIGEST)
        docker.assert_not_called()


if __name__ == "__main__":
    unittest.main()
