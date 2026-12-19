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
import sandbox_codigo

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
                    command, 0, stdout=json.dumps({"Id": "sha256:" + "c" * 64, "RepoDigests": [DIGEST], "Config": {"Env": ["PATH=/usr/local/bin", "PYTHON_VERSION=3.12.0"], "Volumes": None}}).encode()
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
            "--pull=never", "--no-healthcheck", "--network=none", "--read-only", "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true", "--pids-limit=64",
            "--memory=256m", "--memory-swap=256m", "--shm-size=16m",
            "--cpus=1", "--user=65532:65532",
            "--log-driver=none", "--ipc=private", "--cgroupns=private",
            "nofile=64:64", "fsize=16777216:16777216", "core=0:0",
            "--env=HOME=/tmp", "--env=PATH=/usr/bin:/bin",
            "--env=PYTHONNOUSERSITE=1", "--env=PYTHONDONTWRITEBYTECODE=1",
            "/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777", "--entrypoint=/usr/bin/python3",
        ):
            self.assertIn(flag, run_command)
        self.assertIn(["docker", "rm", "--force", CONTAINER_ID], [c for c, _ in calls])

    def test_timeout_remove_container_e_preserva_falha(self):
        calls = []

        def run(command, **kwargs):
            if command[1] == "info":
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["image", "inspect"]:
                return subprocess.CompletedProcess(command, 0, stdout=json.dumps({"Id": "sha256:" + "c" * 64, "RepoDigests": [DIGEST], "Config": {"Env": ["PATH=/usr/local/bin", "PYTHON_VERSION=3.12.0"], "Volumes": None}}).encode())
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
                return subprocess.CompletedProcess(
                    command, 0, stdout=json.dumps({"Id": "sha256:" + "d" * 64, "RepoDigests": [], "Config": {"Env": None, "Volumes": None}}).encode()
                )
            self.fail("não deveria iniciar contêiner")

        with patch("scripts.sandbox_codigo.subprocess.run", side_effect=run):
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_codigo.executar(self.source, DIGEST)

    def test_imagem_local_por_id_sem_repo_digests_executa_pelo_id(self):
        # Imagem construída localmente não tem RepoDigests; o digest é o
        # ID (hash da configuração) e a execução usa esse ID imutável.
        calls = []

        def run(command, **kwargs):
            calls.append(command)
            if command[1] == "info":
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["image", "inspect"]:
                if command[-1] == DIGEST:  # name@digest não resolve local
                    return subprocess.CompletedProcess(command, 1)
                return subprocess.CompletedProcess(
                    command, 0, stdout=json.dumps({"Id": "sha256:" + "a" * 64, "RepoDigests": []}).encode()
                )
            if command[1] == "run":
                cidfile = Path(next(arg.split("=", 1)[1] for arg in command if arg.startswith("--cidfile=")))
                cidfile.write_text(CONTAINER_ID, encoding="ascii")
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["rm", "--force"]:
                return subprocess.CompletedProcess(command, 0)
            self.fail(f"comando Docker inesperado: {command}")

        with patch("sandbox_codigo.subprocess.run", side_effect=run):
            self.assertEqual(sandbox_codigo.executar(self.source, DIGEST), 0)
        run_command = next(command for command in calls if command[1] == "run")
        self.assertIn("sha256:" + "a" * 64, run_command)
        self.assertNotIn(DIGEST, run_command)

    def test_ambiente_e_volume_da_imagem_falham_fechado(self):
        # Config.Env/Volumes da imagem sao herdados pelo container: as
        # flags so sobrescrevem HOME/PATH/PYTHONNOUSERSITE/
        # PYTHONDONTWRITEBYTECODE. Nome que redireciona codigo,
        # interpretador ou credencial, volume declarado e entrada
        # malformada recusam sem ecoar nome/valor; variavel comum de
        # imagem aprovada passa.
        def validar(env, volumes=None):
            def run(command, **kwargs):
                if command[1] == "info":
                    return subprocess.CompletedProcess(command, 0)
                saida = json.dumps({
                    "Id": "sha256:" + "c" * 64,
                    "RepoDigests": [DIGEST],
                    "Config": {"Env": env, "Volumes": volumes},
                })
                return subprocess.CompletedProcess(
                    command, 0, stdout=saida.encode()
                )
            with patch("sandbox_codigo.subprocess.run", side_effect=run):
                return sandbox_codigo.validar_imagem_local("docker", DIGEST)

        proibidas = [
            "LD_PRELOAD=/tmp/x.so", "ld_library_path=/tmp",
            "PYTHONPATH=/workspace", "PYTHONSTARTUP=/workspace/x.py",
            "NODE_OPTIONS=--require=/workspace/x.js",
            "JAVA_TOOL_OPTIONS=-javaagent:/tmp/x.jar",
            "GIT_SSH_COMMAND=ssh -i /tmp/x", "HTTPS_PROXY=http://x.invalid",
            # Variantes da mesma classe fechadas na revisao independente:
            # interpretador, config/exec do git, confianca, indice de
            # pacote, carregador e sinonimo de segredo.
            "PYTHONUSERBASE=/workspace", "CLASSPATH=/workspace",
            "GIT_CONFIG_COUNT=1", "GIT_EXEC_PATH=/workspace",
            "SSL_CERT_FILE=/workspace/ca.pem",
            "PIP_INDEX_URL=https://x.invalid",
            "NPM_CONFIG_REGISTRY=https://x.invalid",
            "GLIBC_TUNABLES=x", "MAVEN_OPTS=x", "TMPDIR=/workspace",
            "DOTNET_STARTUP_HOOKS=/workspace/x.dll",
            "OPENSSL_MODULES=/workspace", "KUBECONFIG=/workspace/cfg",
            "APP_API_KEY=sintetico", "APP_TOKEN=sintetico",
            "DB_PASSWORD=sintetico", "AWS_ACCESS_KEY_ID=sintetico",
            "APP_APIKEY=sintetico", "SSH_KEY=sintetico",
            "SESSION_COOKIE=sintetico",
            # Continuacao da revisao: execucao via editor/pager/askpass,
            # casa de toolchain, confianca desligada, indice alternativo
            # e segredo em outra grafia.
            "GIT_ASKPASS=/workspace/x", "PROMPT_COMMAND=x",
            "LESSOPEN=/workspace/x", "EDITOR=/workspace/x",
            "NODE_TLS_REJECT_UNAUTHORIZED=0", "GIT_SSL_NO_VERIFY=1",
            "PYTHONPYCACHEPREFIX=/workspace", "JAVA_HOME=/workspace",
            "GEM_HOME=/workspace", "GOPATH=/workspace",
            "UV_INDEX_URL=https://x.invalid", "FTP_PROXY=http://x.invalid",
            "DB_PASSPHRASE=sintetico", "APP_PASSCODE=sintetico",
            "SIGNING_KEY=sintetico", "DATABASE_URL=sintetico",
            "SSH_AUTH_SOCK=/workspace/sock", "VIRTUAL_ENV=/workspace",
            # Lista de permitidos (watchdog 16:20): nome desconhecido
            # tambem redireciona interpretador/carga e recusa, sem
            # precisar constar de lista de proibidos; metadado com
            # trecho de segredo e caixa fora do nome conhecido idem.
            "LUA_INIT=@/workspace/x.lua", "LUA_PATH=/workspace/?.lua",
            "BUN_OPTIONS=--preload /workspace/x",
            "PYTHONWARNINGS=ignore", "COMPlus_Profiler=1",
            "R_PROFILE_USER=/workspace/.Rprofile",
            "JULIA_LOAD_PATH=/workspace", "ERL_AFLAGS=-pa /workspace",
            "GHC_PACKAGE_PATH=/workspace", "OCAMLPATH=/workspace",
            "DOTNET_ADDITIONAL_DEPS=/workspace",
            "FOO_BAR=sintetico", "MINHA_VARIAVEL=sintetico",
            "TOKEN_VERSION=1", "SECRET_SHA256=abc", "lang=C.UTF-8",
            "JAVA_HOME=/usr/lib/jvm", "PHP_INI_DIR=/usr/local/etc/php",
        ]
        for entrada in proibidas:
            with self.subTest(entrada=entrada.split("=")[0]):
                with self.assertRaises(sandbox_codigo.SandboxError) as erro:
                    validar(["PATH=/usr/bin", entrada])
                self.assertNotIn("sintetico", str(erro.exception))
        for env, volumes in (
            (["PATH=/usr/bin"], {"/dados": {}}),
            (["PATH=/usr/bin"], ["/dados"]),
            (["SEM_IGUAL"], None),
            (["1NOME=x"], None),
            (["LANG=C", "LANG=C.UTF-8"], None),
            ("PATH=/usr/bin", None),
            # Controle no valor, teto de entradas e de tamanho.
            (["LANG=C\nLD_PRELOAD=/tmp/x.so"], None),
            (["LANG=" + "x" * 5000], None),
            (["LANG=C"] * 65, None),
        ):
            with self.subTest(env=env, volumes=volumes):
                with self.assertRaises(sandbox_codigo.SandboxError):
                    validar(env, volumes)
        self.assertEqual(
            validar([
                "PATH=/usr/local/bin", "HOME=/root", "LANG=C.UTF-8",
                "PYTHON_VERSION=3.12.0", "GPG_KEY=ABCDEF",
                "TZ=UTC", "NODE_ENV=production", "JAVA_VERSION=21",
                "PYTHON_GET_PIP_SHA256=abc", "LC_ALL=C.UTF-8",
                "PYTHON_PIP_VERSION=24.0", "NODE_VERSION=24.0.0",
                "YARN_VERSION=1.22.0", "DEBIAN_FRONTEND=noninteractive",
                "PYTHON_GET_PIP_URL=https://example.invalid/get-pip.py",
                "GPG_KEYS=ABCDEF", "container=oci",
            ], {}),
            "sha256:" + "c" * 64,
        )
        self.assertEqual(validar(None), "sha256:" + "c" * 64)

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
