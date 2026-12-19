"""VTX-147: testes do runner de agente (Docker simulado; CI roda o real)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sandbox_agente
import sandbox_codigo

DIGEST = "python@sha256:" + "a" * 64
CONTAINER_ID = "b" * 64
COMANDO = ["/usr/bin/python3", "/workspace/agente.py"]


class TestSandboxAgente(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.worktree = Path(self.temporary.name) / "worktree-descartavel"
        self.worktree.mkdir()
        (self.worktree / "agente.py").write_text("print('ok')\n", encoding="utf-8")
        (self.worktree / "tarefa.txt").write_text("tarefa\n", encoding="utf-8")

    def _docker_simulado(self, calls):
        def run(command, **kwargs):
            calls.append(command)
            if command[1] == "info":
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["image", "inspect"]:
                return subprocess.CompletedProcess(
                    command,
                    0,
                    stdout=json.dumps({"Id": "sha256:" + "c" * 64, "RepoDigests": [DIGEST], "Config": {"Env": ["PATH=/usr/local/bin", "PYTHON_VERSION=3.12.0"], "Volumes": None}}).encode(),
                )
            if command[1] == "run":
                cidfile = Path(
                    next(
                        arg.split("=", 1)[1]
                        for arg in command
                        if arg.startswith("--cidfile=")
                    )
                )
                cidfile.write_text(CONTAINER_ID, encoding="ascii")
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["rm", "--force"]:
                return subprocess.CompletedProcess(command, 0)
            self.fail(f"comando Docker inesperado: {command}")

        return run

    def test_executa_agente_so_no_worktree_gravavel_e_limpa_container(self):
        calls = []
        with patch(
            "sandbox_codigo.subprocess.run", side_effect=self._docker_simulado(calls)
        ):
            code = sandbox_agente.executar_agente(self.worktree, DIGEST, COMANDO)
        self.assertEqual(code, 0)
        run_command = next(command for command in calls if command[1] == "run")
        for flag in (
            "--pull=never",
            "--no-healthcheck",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--log-driver=none",
            "--ipc=private",
            "--cgroupns=private",
            "nofile=256:256",
            "fsize=67108864:67108864",
            "core=0:0",
            "--env=HOME=/tmp",
            "--env=PATH=/usr/bin:/bin",
            "--pids-limit=128",
            "--memory=1g",
            "--memory-swap=1g",
            "--shm-size=64m",
            "--cpus=2",
            "--user=65532:65532",
            "/tmp:rw,noexec,nosuid,nodev,size=64m,mode=1777",
            "--workdir=/workspace",
            "--entrypoint=/usr/bin/python3",
        ):
            self.assertIn(flag, run_command)
        mounts = [arg for arg in run_command if arg.startswith("type=bind,")]
        self.assertEqual(
            mounts,
            [f"type=bind,src={self.worktree.resolve()},dst=/workspace"],
        )
        self.assertEqual(run_command[-2:], ["sha256:" + "c" * 64, "/workspace/agente.py"])
        self.assertIn(["docker", "rm", "--force", CONTAINER_ID], calls)

    def test_recusa_segredo_git_symlink_e_especial_antes_do_docker(self):
        casos = []
        for nome, preparar in (
            ("env", lambda d: (d / ".env").write_text("x=1\n", encoding="utf-8")),
            ("env-exemplo", lambda d: (d / ".env.example").write_text("x=\n", encoding="utf-8")),
            ("git", lambda d: (d / ".git").mkdir()),
            ("ssh", lambda d: (d / ".ssh").mkdir()),
            ("chave", lambda d: (d / "chave.pem").write_text("x\n", encoding="utf-8")),
            ("symlink", lambda d: (d / "atalho").symlink_to(self.worktree / "tarefa.txt")),
            # Revisor: gitfile, .envrc e hardlink também falham fechado.
            ("gitfile", lambda d: (d / ".git").write_text("gitdir: /host/.git\n", encoding="utf-8")),
            ("envrc", lambda d: (d / ".envrc").write_text("export X=1\n", encoding="utf-8")),
            ("hardlink", lambda d: os.link(self.worktree / "tarefa.txt", d / "copia.txt")),
        ):
            copia = Path(self.temporary.name) / f"copia-{nome}"
            copia.mkdir()
            (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
            preparar(copia)
            casos.append(copia)
        with patch("sandbox_codigo.subprocess.run") as docker:
            for copia in casos:
                with self.subTest(copia=copia.name):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
        docker.assert_not_called()

    def test_recusa_credencial_por_caixa_e_nome_conhecido_antes_do_docker(self):
        # Endurecimento: caixa diferente não pode esconder diretório de
        # credencial/VCS, e nomes conhecidos de segredo falham fechado.
        relativos = (
            ".GIT/config",
            ".AWS/credentials",
            ".Ssh/config",
            ".kube/config",
            ".docker/config.json",
            ".hg/hgrc",
            ".config/gh/hosts.yml",
            ".config/gcloud/credentials.db",
            "prod.env",
            "app.env.local",
            ".pgpass",
            ".vault-token",
            "credentials",
            "chave.kdbx",
            "estado.tfstate",
        )
        with patch("sandbox_codigo.subprocess.run") as docker:
            for indice, relativo in enumerate(relativos):
                copia = Path(self.temporary.name) / f"copia-cred-{indice}"
                alvo = copia / relativo
                alvo.parent.mkdir(parents=True)
                (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
                alvo.write_text("sintetico\n", encoding="utf-8")
                with self.subTest(relativo=relativo):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
            # .config de ferramenta sem credencial continua permitido.
            copia = Path(self.temporary.name) / "copia-config-ok"
            (copia / ".config" / "ferramenta").mkdir(parents=True)
            (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
            (copia / ".config" / "ferramenta" / "config.toml").write_text(
                "x = 1\n", encoding="utf-8"
            )
            sandbox_agente.validar_worktree(copia)
        docker.assert_not_called()

    def test_recusa_forma_alternativa_e_backup_de_credencial_antes_do_docker(self):
        # Endurecimento: a forma XDG/backup do mesmo segredo já recusado
        # na forma clássica não pode passar — ".config/docker/config.json"
        # guarda o mesmo auth que ".docker/config.json", "cert.pem.bak"
        # expõe o mesmo conteúdo que "cert.pem" e diretório chamado
        # "credentials" esconderia o conteúdo atrás de nome interno.
        relativos = (
            ".config/docker/config.json",
            ".config/containers/auth.json",
            ".config/git/config",
            ".config/pip/pip.conf",
            ".local/share/keyrings/login.keyring",
            ".subversion/auth/svn.simple/x",
            ".oci/config",
            ".openstack/clouds.yaml",
            ".jj/repo/config.toml",
            "private-keys-v1.d/chave.key",
            ".gitconfig",
            "kubeconfig",
            "prod.kubeconfig",
            ".curlrc",
            ".authinfo",
            ".yarnrc.yml",
            "pip.conf",
            "auth.json",
            "credentials.toml",
            "credentials.yaml",
            "credentials.tfrc.json",
            "secrets.yaml",
            "terraform.tfvars",
            "cert.pem.bak",
            "private.key.old",
            "credentials.json.bak",
            ".netrc~",
            "credentials/interno.txt",
            "prod.env/interno.txt",
        )
        with patch("sandbox_codigo.subprocess.run") as docker:
            for indice, relativo in enumerate(relativos):
                copia = Path(self.temporary.name) / f"copia-alt-{indice}"
                alvo = copia / relativo
                alvo.parent.mkdir(parents=True)
                (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
                alvo.write_text("sintetico\n", encoding="utf-8")
                with self.subTest(relativo=relativo):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
            # Raiz da cópia dentro da forma XDG também falha fechado.
            raiz = Path(self.temporary.name) / "raiz-xdg" / ".config" / "docker"
            raiz.mkdir(parents=True)
            (raiz / "config.json").write_text("sintetico\n", encoding="utf-8")
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.executar_agente(raiz, DIGEST, COMANDO)
            # Sem sobrebloqueio: módulo "secrets.py", backup de arquivo
            # comum e ".config" de ferramenta continuam permitidos.
            copia = Path(self.temporary.name) / "copia-alt-ok"
            (copia / ".config" / "ferramenta").mkdir(parents=True)
            (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
            (copia / "secrets.py").write_text("x = 1\n", encoding="utf-8")
            (copia / "config.toml.bak").write_text("x = 1\n", encoding="utf-8")
            (copia / ".config" / "ferramenta" / "config.toml").write_text(
                "x = 1\n", encoding="utf-8"
            )
            sandbox_agente.validar_worktree(copia)
        docker.assert_not_called()

    def test_recusa_backup_rotacao_e_raiz_em_nome_proibido(self):
        # Correção do revisor: variantes do mesmo mecanismo ainda
        # passavam — backup ".backup"/".copy", rotação numerada, nome
        # conhecido com extensão extra, diretório de credencial em
        # forma de backup e raiz dentro de diretório com nome proibido.
        relativos = (
            "cert.pem.backup",
            "credentials.json.copy",
            "credentials.json.1",
            ".netrc.bak2",
            "cert.pem.swo",
            "credentials.json.txt",
            "private.key.txt",
            "prod.tfvars.json",
            "cert.pem.",
            ".config/docker.bak/config.json",
            ".config/gh.bak/hosts.yml",
            ".local/share/keyrings.bak/login.keyring",
        )
        with patch("sandbox_codigo.subprocess.run") as docker:
            for indice, relativo in enumerate(relativos):
                copia = Path(self.temporary.name) / f"copia-rev-{indice}"
                alvo = copia / relativo
                alvo.parent.mkdir(parents=True)
                (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
                alvo.write_text("sintetico\n", encoding="utf-8")
                with self.subTest(relativo=relativo):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
            for indice, trecho in enumerate(
                ("credentials/sub", "prod.env/sub", "cert.pem.bak/sub")
            ):
                raiz = Path(self.temporary.name) / f"raiz-rev-{indice}" / trecho
                raiz.mkdir(parents=True)
                (raiz / "agente.py").write_text("print(1)\n", encoding="utf-8")
                with self.subTest(raiz=trecho):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(raiz, DIGEST, COMANDO)
            # Sem sobrebloqueio: rotação/backup de arquivo comum e nome
            # comum com extensão extra continuam permitidos.
            copia = Path(self.temporary.name) / "copia-rev-ok"
            copia.mkdir(parents=True)
            (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
            (copia / "relatorio.1").write_text("x\n", encoding="utf-8")
            (copia / "notas.txt.bak").write_text("x\n", encoding="utf-8")
            sandbox_agente.validar_worktree(copia)
        docker.assert_not_called()

    def test_recusa_raiz_dentro_de_credencial_e_shell_com_caixa(self):
        # Correção do revisor: a raiz da cópia dentro de diretório de
        # credencial/VCS (".config/gh", ".ssh/sub") e shell com caixa
        # diferente ("/bin/BASH") também falham fechado.
        with patch("sandbox_codigo.subprocess.run") as docker:
            for indice, relativo in enumerate((".config/gh", "x/.ssh/sub")):
                copia = Path(self.temporary.name) / f"raiz-{indice}" / relativo
                copia.mkdir(parents=True)
                (copia / "config").write_text("sintetico\n", encoding="utf-8")
                with self.subTest(relativo=relativo):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
            copia = Path(self.temporary.name) / "copia-nome-proibido"
            copia.mkdir()
            (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
            (copia / ".kube").write_text("sintetico\n", encoding="utf-8")
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.validar_comando(["/bin/BASH", "-c", "x"])
        docker.assert_not_called()

    def test_recusa_caminho_com_virgula_antes_do_docker(self):
        # Vírgula separa opções do --mount e poderia injetar um segundo src.
        copia = Path(self.temporary.name) / "copia,src=etc"
        copia.mkdir()
        (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
        with patch("sandbox_codigo.subprocess.run") as docker:
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
        docker.assert_not_called()

    def test_recusa_home_vazio_e_comando_inseguro_antes_do_docker(self):
        vazio = Path(self.temporary.name) / "vazio"
        vazio.mkdir()
        with patch("sandbox_codigo.subprocess.run") as docker:
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.executar_agente(Path.home(), DIGEST, COMANDO)
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.executar_agente(vazio, DIGEST, COMANDO)
            for comando in (
                [],
                ["python3", "/workspace/agente.py"],
                ["/bin/sh", "-c", "echo oi"],
                ["/usr/bin/python3", "linha\nquebrada"],
                ["/usr/../bin/python3"],
            ):
                with self.subTest(comando=comando):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(
                            self.worktree, DIGEST, comando
                        )
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.executar_agente(
                    self.worktree, DIGEST, COMANDO, timeout_s=901
                )
        docker.assert_not_called()

    def test_recusa_variante_separador_invisivel_e_montagem_antes_do_docker(self):
        # Endurecimento: a mesma credencial com separador "-"/"_",
        # invisível partindo o nome ou ponto fullwidth passava —
        # ".env-backup", ".ssh-old/config", ".config/gh-old/hosts.yml"
        # (token do gh), "cert.pem-old", "cred\u200bentials". Ponto de
        # montagem/outro sistema de arquivos dentro da cópia também
        # expunha conteúdo de fora dela atrás de nome inocente.
        relativos = (
            ".env-backup",
            ".env_old",
            ".env2",
            "prod.env-old",
            "env.local",
            ".ssh-old/config",
            ".kube-old/config",
            ".aws_old/config",
            ".config/gh-old/hosts.yml",
            ".config/docker_old/config.json",
            ".config/git-backup/config",
            ".config/gh2/hosts.yml",
            "cert.pem-old",
            "private.key_backup",
            "credentials-old",
            "secrets-old.yaml",
            "auth-old.json",
            "kubeconfig-old",
            ".netrc-old",
            "id-rsa",
            "id-ed25519-old",
            "cred\u200bentials",
            ".e\u200bnv",
            ".ssh\u200b/config",
            "\uff0eenv",
            "credentials\uff0ejson",
        )
        with patch("sandbox_codigo.subprocess.run") as docker:
            for indice, relativo in enumerate(relativos):
                copia = Path(self.temporary.name) / f"copia-var-{indice}"
                alvo = copia / relativo
                alvo.parent.mkdir(parents=True)
                (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
                alvo.write_text("sintetico\n", encoding="utf-8")
                with self.subTest(relativo=relativo):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
            # Raiz da cópia na variante com separador também recusa.
            raiz = Path(self.temporary.name) / "raiz-var" / ".config" / "gh-old"
            raiz.mkdir(parents=True)
            (raiz / "hosts.yml").write_text("sintetico\n", encoding="utf-8")
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.executar_agente(raiz, DIGEST, COMANDO)
            # Shell em variante de nome e controle no argumento recusam;
            # ferramenta com nome parecido continua permitida.
            comandos = (["/bin/bash5"], ["/bin/sh.exe"], ["/usr/bin/python3", "a\rb"])
            for comando in comandos:
                with self.subTest(comando=comando):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.validar_comando(comando)
            sandbox_agente.validar_comando(["/usr/bin/shellcheck", "x.sh"])
            # Sem sobrebloqueio: código sobre credencial, documento de
            # ambiente e chave pública com separador continuam permitidos.
            copia = Path(self.temporary.name) / "copia-var-ok"
            copia.mkdir(parents=True)
            (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
            for nome in (
                "credentials-helper.py",
                "notas-env.md",
                "environment.py",
                "id-rsa.pub",
                "auth-helper.json",
            ):
                (copia / nome).write_text("x\n", encoding="utf-8")
            sandbox_agente.validar_worktree(copia)
        docker.assert_not_called()

    def test_recusa_outro_sistema_de_arquivos_na_copia(self):
        # Diretório/arquivo em outro dispositivo (ponto de montagem
        # dentro da cópia) expõe conteúdo de fora da cópia descartável.
        lstat_real = os.lstat

        def lstat_outro_dispositivo(alvo_nome):
            def lstat(caminho):
                info = lstat_real(caminho)
                if Path(caminho).name == alvo_nome:
                    valores = list(info)
                    valores[2] = info.st_dev + 1
                    return os.stat_result(valores)
                return info

            return lstat

        for indice, alvo_nome in enumerate(("montado", "externo.txt")):
            copia = Path(self.temporary.name) / f"copia-montagem-{indice}"
            (copia / "montado").mkdir(parents=True)
            (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
            (copia / "externo.txt").write_text("sintetico\n", encoding="utf-8")
            with self.subTest(alvo=alvo_nome):
                with patch(
                    "sandbox_agente.os.lstat",
                    side_effect=lstat_outro_dispositivo(alvo_nome),
                ):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.validar_worktree(copia)

    def test_revisor_recusa_homoglifo_prefixo_numerico_e_bind_mount(self):
        # Correção do revisor: variantes do mesmo mecanismo ainda
        # passavam — homóglifo cirílico no nome/shell, separador "+"/"=",
        # prefixo de variante, sufixo numérico colado e bind mount do
        # mesmo sistema de arquivos (mesmo st_dev) dentro da cópia.
        relativos = (
            ".\u0435nv",
            "cred\u0435ntials",
            ".\u0455sh/config",
            "auth.j\u0455on",
            "cert.p\u0435m",
            ".env+",
            ".env=",
            "credentials+old",
            "secrets+old.yaml",
            "cert.pem+old",
            ".config/gh+old/hosts.yml",
            "old-credentials",
            "my-credentials.json",
            "old-secrets.yaml",
            "credentials2",
            "secrets2.yaml",
            "auth2.json",
            # Continuação da revisão: qualificador final/versão/ano,
            # chave privada numerada/sem separador, envrc com prefixo
            # e prefixo com ponto ainda passavam.
            "credentials-final",
            "credentials-v2",
            "secrets-final.yaml",
            "auth-final.json",
            "kubeconfig-final",
            "secrets-2026.yaml",
            "credentials-prod2",
            "id-rsa2",
            "id.rsa",
            "my-id-rsa",
            "envrc",
            "prod.envrc",
            "my.secrets.yaml",
            "my.credentials.json",
            # Continuação da revisão sobre a HEAD 26498ca6: acento
            # pré-composto, separador de pontuação e shell em outra
            # grafia ainda passavam.
            "cr\u00e8dentials",
            ".\u00e8nv",
            "s\u00e8crets.yaml",
            ".\u015bsh/config",
            "credentials:old",
            ".env#backup",
            "credentials@prod",
            "secrets@prod.yaml",
            "auth@prod.json",
            ".env,old",
            "cert.pem:old",
            ".config/gh:old/hosts.yml",
        )
        with patch("sandbox_codigo.subprocess.run") as docker:
            for indice, relativo in enumerate(relativos):
                copia = Path(self.temporary.name) / f"copia-rev-{indice}"
                alvo = copia / relativo
                alvo.parent.mkdir(parents=True)
                (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
                alvo.write_text("sintetico\n", encoding="utf-8")
                with self.subTest(relativo=relativo):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.validar_comando(["/bin/b\u0430sh"])
            for comando in (
                ["/bin/rbash"],
                ["/bin/mksh"],
                ["/usr/bin/pwsh"],
                ["/bin/my-bash"],
            ):
                with self.subTest(comando=comando):
                    with self.assertRaises(sandbox_codigo.SandboxError):
                        sandbox_agente.validar_comando(comando)
            # Sem sobrebloqueio novo: código sobre credencial continua.
            copia = Path(self.temporary.name) / "copia-rev-ok"
            copia.mkdir(parents=True)
            (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
            for nome in (
                "test-credentials.py",
                "my-secrets.py",
                "auth-helper.json",
                "secrets-scan.yml",
                "relat\u00f3rio.md",
                "credenciais-guia.md",
            ):
                (copia / nome).write_text("x\n", encoding="utf-8")
            sandbox_agente.validar_worktree(copia)
            # Bind mount do mesmo dispositivo dentro da cópia recusa.
            (copia / "montado").mkdir()
            with patch(
                "sandbox_agente._pontos_de_montagem",
                return_value={copia.resolve() / "montado"},
            ):
                with self.assertRaises(sandbox_codigo.SandboxError):
                    sandbox_agente.validar_worktree(copia)
        docker.assert_not_called()

    def test_recusa_raiz_da_copia_como_ponto_de_montagem(self):
        # Achado da frente ChatGPT: a raiz da cópia ela própria como
        # ponto de montagem era aceita — só montagem estritamente
        # dentro recusava. Bind mount de diretório do host atrás de
        # nome inocente não é cópia descartável: a escrita do agente
        # iria para fora dela.
        copia = Path(self.temporary.name) / "copia-raiz-montagem"
        copia.mkdir(parents=True)
        (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
        with patch("sandbox_codigo.subprocess.run") as docker:
            with patch(
                "sandbox_agente._pontos_de_montagem",
                return_value={copia.resolve()},
            ):
                with self.assertRaises(sandbox_codigo.SandboxError):
                    sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
            # Sem mountinfo, raiz em outro dispositivo que o pai também
            # é ponto de montagem e recusa.
            lstat_real = os.lstat

            def lstat_raiz_outro_dispositivo(caminho):
                info = lstat_real(caminho)
                if Path(caminho).name == "copia-raiz-montagem":
                    valores = list(info)
                    valores[2] = info.st_dev + 1
                    return os.stat_result(valores)
                return info

            with patch(
                "sandbox_agente.os.lstat",
                side_effect=lstat_raiz_outro_dispositivo,
            ):
                with self.assertRaises(sandbox_codigo.SandboxError):
                    sandbox_agente.validar_worktree(copia)
            # Sem sobrebloqueio: cópia comum dentro de um ponto de
            # montagem (pai montado, raiz não) continua permitida.
            with patch(
                "sandbox_agente._pontos_de_montagem",
                return_value={Path(self.temporary.name).resolve()},
            ):
                sandbox_agente.validar_worktree(copia)
        docker.assert_not_called()

    def test_revisor_recusa_montagem_nao_utf8_e_mountinfo_mascarado(self):
        # Correção do revisor: o parser do mountinfo decodificava com
        # errors="replace", então ponto de montagem com byte não UTF-8
        # no nome virava U+FFFD, não casava com a raiz e bind mount do
        # mesmo dispositivo escapava; mountinfo presente mas vazio/
        # mascarado ou ilegível também não pode virar "sem montagem".
        bruto_raiz = os.fsencode(self.temporary.name) + b"/c\xf3pia-sintetica"
        os.mkdir(bruto_raiz)
        copia = Path(os.fsdecode(bruto_raiz))
        (copia / "agente.py").write_text("print(1)\n", encoding="utf-8")
        mountinfo = Path(self.temporary.name) / "mountinfo-sintetico"
        mountinfo.write_bytes(
            b"1 0 0:1 / / rw - ext4 /dev/sintetico rw\n"
            b"2 1 0:1 / " + os.fsencode(copia.resolve()) + b" rw - ext4 /dev/sintetico rw\n"
            b"3 1 0:1 / /tmp/com\\040espaco rw - ext4 /dev/sintetico rw\n"
        )
        pontos = sandbox_agente._pontos_de_montagem(mountinfo)
        self.assertIn(copia.resolve(), pontos)
        self.assertIn(Path("/tmp/com espaco"), pontos)
        with patch("sandbox_codigo.subprocess.run") as docker:
            with patch(
                "sandbox_agente._pontos_de_montagem", return_value=pontos
            ):
                with self.assertRaises(sandbox_codigo.SandboxError):
                    sandbox_agente.executar_agente(copia, DIGEST, COMANDO)
        docker.assert_not_called()
        # Mountinfo mascarado/vazio, sem a montagem da raiz ou ilegível
        # recusa; ausente (fora do Linux) segue conjunto vazio e o
        # dispositivo da raiz contra o pai continua valendo.
        vazio = Path(self.temporary.name) / "mountinfo-vazio"
        vazio.write_bytes(b"")
        with self.assertRaises(sandbox_codigo.SandboxError):
            sandbox_agente._pontos_de_montagem(vazio)
        sem_raiz = Path(self.temporary.name) / "mountinfo-sem-raiz"
        sem_raiz.write_bytes(b"1 0 0:1 / /tmp rw - ext4 /dev/sintetico rw\n")
        with self.assertRaises(sandbox_codigo.SandboxError):
            sandbox_agente._pontos_de_montagem(sem_raiz)
        with self.assertRaises(sandbox_codigo.SandboxError):
            sandbox_agente._pontos_de_montagem(Path(self.temporary.name))
        self.assertEqual(
            sandbox_agente._pontos_de_montagem(
                Path(self.temporary.name) / "mountinfo-ausente"
            ),
            set(),
        )

    def test_revisor_recusa_mountinfo_forjado_ou_mascarado(self):
        # Follow-up da revisão do PR #740: mountinfo mascarado/forjado
        # com a montagem de "/" presente escondia o bind mount da
        # cópia — symlink quebrado virava "ausente", linha curta/
        # malformada era pulada em silêncio e ponto de montagem
        # relativo, não canônico ou com escape octal fora dos quatro
        # do kernel não casava com a raiz resolvida.
        base = Path(self.temporary.name)
        raiz = b"1 0 0:1 / / rw - ext4 /dev/sintetico rw\n"
        forjados = [
            b"2 1 /tmp/copia-sintetica\n",
            b"lixo qualquer aqui mesmo agora\n",
            b"\n",
            b"2 1 0:1 / tmp/copia-sintetica rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / //tmp/copia-sintetica rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/x/../copia-sintetica rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia-sintetica/ rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp\\057copia-sintetica rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /\\164mp/copia-sintetica rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia-sintetica rw ext4 /dev/sintetico rw extra\n",
            b"2 1 0:1 / /tmp/copia-sintetica rw opcional:1 - ext4 /dev/sintetico rw\n",
            b"1 1 0:1 / /tmp/copia-sintetica rw - ext4 /dev/sintetico rw\n",
        ]
        for indice, linha in enumerate(forjados):
            mountinfo = base / f"mountinfo-forjado-{indice}"
            mountinfo.write_bytes(raiz + linha)
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente._pontos_de_montagem(mountinfo)
        quebrado = base / "mountinfo-quebrado"
        quebrado.symlink_to(base / "mountinfo-inexistente")
        with self.assertRaises(sandbox_codigo.SandboxError):
            sandbox_agente._pontos_de_montagem(quebrado)
        falso = base / "mountinfo-falso"
        falso.write_bytes(raiz)
        atalho = base / "mountinfo-atalho"
        atalho.symlink_to(falso)
        with self.assertRaises(sandbox_codigo.SandboxError):
            sandbox_agente._pontos_de_montagem(atalho)
        # Formas reais do kernel seguem aceitas, sem sobrebloqueio:
        # campo opcional, barra invertida, tabulação e quebra de
        # linha escapadas em octal no nome do ponto de montagem.
        legitimo = base / "mountinfo-legitimo"
        legitimo.write_bytes(
            raiz
            + b"2 1 0:1 / /tmp/copia-sintetica rw shared:1 - ext4 /dev/sintetico rw\n"
            + b"3 1 0:1 / /tmp/com\\134barra\\011tab\\012nl rw unbindable"
            b" - ext4 /dev/sintetico rw\n"
            + b"4 1 0:1 / /tmp/apagada-sintetica//deleted rw - ext4 /dev/sintetico rw\n"
        )
        pontos = sandbox_agente._pontos_de_montagem(legitimo)
        self.assertIn(Path("/tmp/copia-sintetica"), pontos)
        self.assertIn(Path("/tmp/com\\barra\ttab\nnl"), pontos)
        self.assertIn(Path("/tmp/apagada-sintetica"), pontos)

    def test_recusa_mountinfo_com_separador_forjado(self):
        # Separador fiel ao kernel: linha termina só em "\n" e campo
        # é separado só por espaço simples, porque o kernel escapa
        # espaço/tabulação/quebra/barra em octal e emite cru qualquer
        # outro caractere do nome. Com split()/splitlines(), linha
        # forjada com espaço, NBSP ou tabulação crus no ponto de
        # montagem e um campo omitido truncava o caminho e passava
        # como válida, escondendo o bind mount da cópia; e nome
        # legítimo com NBSP/U+2028/form feed era recusado.
        base = Path(self.temporary.name)
        raiz = b"1 0 0:1 / / rw - ext4 /dev/sintetico rw\n"
        forjados = [
            b"2 1 0:1 / /tmp/copia x - ext4 /dev/sintetico rw\n",
            "2 1 0:1 / /tmp/copia\u00a0x - ext4 /dev/sintetico rw\n".encode(),
            b"2 1 0:1 / /tmp/copia\tx - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia xx - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia nosuid,nodev - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - /dev/sintetico rw extra\n",
            "٢ 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw\n".encode(),
            b"01 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia  rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 /host/../etc /tmp/copia rw - ext4 /dev/sintetico rw\n",
            # Correção do revisor: sufixo de apagado sem caminho
            # viraria "/" e satisfaria a raiz sem ela existir;
            # NUL, super-opções forjadas, rw+ro contraditórios e
            # campo opcional repetido também recusam.
            b"2 1 0:1 / //deleted rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 //deleted /tmp/copia rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia\x00x rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico qualquer/coisa\n",
            b"2 1 0:1 / /tmp/copia rw,ro - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw shared:1 shared:2"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw\r\n",
            # Continuação da revisão: escape fora dos quatro do
            # kernel na fonte/opções/super-opções, tabulação crua
            # com todos os campos, tipo forjado, opções duplicadas
            # ou com valor vazio, opcional ":0" e id desmedido.
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/\\057sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,foo=\\057x - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw,foo=\\057x\n",
            b"2 1 0:1 / /tmp/copia\tx rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - .. /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - - /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - fuse..portal portal rw\n",
            b"2 1 0:1 / /tmp/copia rw,rw,relatime,relatime"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,foo= - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw shared:0"
            b" - ext4 /dev/sintetico rw\n",
            b"99999999999 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw\n",
            # Segunda continuação da revisão: id de montagem 0,
            # major:minor 0:0, campo opcional em combinação ou
            # ordem que o kernel não emite (unbindable exclusivo,
            # propagate_from só com master, ordem canônica) e
            # chave de opção começando com dígito/pontuação ou
            # terminando em pontuação.
            b"0 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:0 / /tmp/copia rw - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw unbindable shared:1"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw master:1 unbindable"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw propagate_from:1"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw shared:1 propagate_from:1"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw master:1 shared:2"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw propagate_from:1 master:1"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,123 - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,-foo - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,.foo - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,foo- - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw,foo.\n",
            # Correção do revisor (follow-up documental): rw/ro
            # são flags sem valor; modo contraditório codificado
            # em valor ("rw,ro=x", "ro,rw=x") em opções ou
            # super-opções e controle cru/CR/DEL em valor de
            # opção/super-opção também recusam.
            b"2 1 0:1 / /tmp/copia rw,ro=x - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia ro,rw=x - ext4 /dev/sintetico ro\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw,ro=x\n",
            b"2 1 0:1 / /tmp/copia ro - ext4 /dev/sintetico ro,rw=x\n",
            b"2 1 0:1 / /tmp/copia rw,foo=a\rb - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw,foo=a\rb\n",
            b"2 1 0:1 / /tmp/copia rw,foo=a\x01b - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,foo=a\x7fb - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw,foo=a\x0bb\n",
            b"2 1 0:1 / /tmp/copia rw,foo=a\x1bb - ext4 /dev/sintetico rw\n",
            # Revisão independente (rodada das 04:05): o mesmo
            # mecanismo nas demais flags genéricas sem valor —
            # flag com valor, caixa alta e par contraditório no
            # mesmo campo, em opções e em super-opções.
            b"2 1 0:1 / /tmp/copia rw,RW - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,Ro=x - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,NOSUID - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,nosuid=x - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,noexec=x - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,sync=x - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,relatime=x"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,seclabel=x"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw,nodev=x\n",
            b"2 1 0:1 / /tmp/copia rw,suid,nosuid"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,exec,noexec"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,dev,nodev"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,sync,async"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,relatime,noatime"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,relatime,strictatime"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,mand,nomand"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,lazytime,nolazytime"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,acl,noacl"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,private,shared"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,sync,async\n",
            # Revisão independente (rodada das 04:35): o eixo
            # diratime/nodiratime também é contraditório no
            # mesmo campo, em opções e em super-opções.
            b"2 1 0:1 / /tmp/copia rw,diratime,nodiratime"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,diratime,nodiratime\n",
            # Follow-up VTX-147 (rodada das 05:20): par
            # contraditório de sistema de arquivos específico no
            # mesmo campo, inclusive lado com valor
            # (discard=async, barrier=1, compress=zstd,
            # space_cache=v2, uuid=on, dax=always), flag
            # específica com valor ou em caixa alta, eixo de
            # sinônimos (user_xattr/userxattr, grpid/sysvgroups,
            # acl/posixacl, usrquota/uquota) e sinônimo NFS de
            # chave distinta (proto=tcp com udp, vers com
            # nfsvers), em opções e em super-opções.
            b"2 1 0:1 / /tmp/copia rw,discard,nodiscard"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,discard,nodiscard\n",
            b"2 1 0:1 / /tmp/copia rw,discard=async,nodiscard"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,nodiscard,discard=sync\n",
            b"2 1 0:1 / /tmp/copia rw,barrier,nobarrier"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,barrier=1,nobarrier"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,barrier=0,nobarrier\n",
            b"2 1 0:1 / /tmp/copia rw,hard,soft"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,soft,hard\n",
            b"2 1 0:1 / /tmp/copia rw,hard=x"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,soft=x\n",
            b"2 1 0:1 / /tmp/copia rw,nodiscard=x"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,DISCARD,NODISCARD"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,Discard,Nodiscard\n",
            b"2 1 0:1 / /tmp/copia rw,HARD,SOFT"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,ssd,nossd"
            b" - btrfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,space_cache=v2,nospace_cache"
            b" - btrfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,compress=zstd,nocompress"
            b" - btrfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,compress-force=zstd,nocompress\n",
            b"2 1 0:1 / /tmp/copia rw,autodefrag,noautodefrag"
            b" - btrfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,quota,noquota"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,usrquota,grpquota,noquota"
            b" - xfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,usrquota,uquota"
            b" - xfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,grpid,sysvgroups"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,user_xattr,nouserxattr"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,acl,noposixacl"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,mand,forcemand"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw,inode32,inode64"
            b" - xfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,uuid=on,nouuid"
            b" - overlay overlay rw\n",
            b"2 1 0:1 / /tmp/copia rw,dax=always,nodax"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,delalloc,nodelalloc"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,bg,fg"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,tcp,udp"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,lock,nolock"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,ac,noac"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,fsc,nofsc"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,serverino,noserverino"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw,sync,nosync"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw,proto=tcp,udp"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,proto=tcp,tcp\n",
            b"2 1 0:1 / /tmp/copia rw,vers=4.2,nfsvers=4"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,DATA=ordered"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,Errors=remount-ro"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,VERS=4.2"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,Hard"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,ssd=x"
            b" - btrfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,gc_merge,nogc_merge"
            b" - f2fs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,inline_data,noinline_data"
            b" - f2fs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,async_read,sync_read"
            b" - fuse.sintetico sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,dcache,nodcache"
            b" - ceph servidor:/ rw\n",
            b"2 1 0:1 / /tmp/copia rw,flush,noflush"
            b" - vfat /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,case,nocase"
            b" - ntfs3 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,rock,norock"
            b" - iso9660 /dev/sintetico ro\n",
            b"2 1 0:1 / /tmp/copia rw,tail,notail"
            b" - reiserfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,direct,indirect"
            b" - autofs systemd-1 rw\n",
            b"2 1 0:1 / /tmp/copia rw,fsync,nofsync"
            b" - fuse.sintetico sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,swap,noswap"
            b" - tmpfs tmpfs rw\n",
            b"2 1 0:1 / /tmp/copia rw,loose,fscache"
            b" - 9p hostshare rw\n",
            b"2 1 0:1 / /tmp/copia rw,volatile,novolatile"
            b" - overlay overlay rw\n",
            b"2 1 0:1 / /tmp/copia rw,xattr,noxattr"
            b" - cgroup cgroup rw\n",
            # Revisão independente: lado de par só no par com
            # valor (load=x, quota=x, swap=x), pares específicos
            # restantes (largeio/nolargeio, ikeep/noikeep,
            # sign/nosign), sinônimo do mesmo estado
            # (disable_roll_forward com norecovery, noquota com
            # uqnoenforce), flag específica com valor
            # (sign=x, allow_root=x), sinônimo NFS rdma/
            # mountproto e actimeo= com tempo individual, em
            # opções e em super-opções.
            b"2 1 0:1 / /tmp/copia rw,load=x"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,quota=x\n",
            b"2 1 0:1 / /tmp/copia rw,swap=x"
            b" - tmpfs tmpfs rw\n",
            b"2 1 0:1 / /tmp/copia rw,largeio,nolargeio"
            b" - xfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - xfs /dev/sintetico"
            b" rw,ikeep,noikeep\n",
            b"2 1 0:1 / /tmp/copia rw,sign,nosign"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw,sign=x"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw,disable_roll_forward,norecovery"
            b" - f2fs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,noquota,uqnoenforce"
            b" - xfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,allow_root=x"
            b" - fuse.sintetico sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,proto=rdma,rdma"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,proto=tcp,rdma\n",
            b"2 1 0:1 / /tmp/copia rw,mountproto=tcp,udp"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,actimeo=60,acregmin=30"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,MINORVERSION=1"
            b" - nfs4 servidor:/export rw\n",
            # Revisão independente rodada das 06:50: pares
            # específicos restantes (orphan_file/noorphan_file,
            # localio/nolocalio, rwpidforward/norwpidforward,
            # data_flush/nodata_flush, mfsymlinks/sfu), quota
            # ao lado do tipo de quota, flag nova com valor ou
            # caixa alta e chave FUSE com valor em caixa alta,
            # em opções e em super-opções.
            b"2 1 0:1 / /tmp/copia rw,orphan_file,noorphan_file"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,localio,nolocalio\n",
            b"2 1 0:1 / /tmp/copia rw,rwpidforward,norwpidforward"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,data_flush,nodata_flush\n",
            b"2 1 0:1 / /tmp/copia rw,mfsymlinks,sfu"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,quota,usrquota\n",
            b"2 1 0:1 / /tmp/copia rw,quota,grpquota"
            b" - xfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,orphan_file=x"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,localio=x\n",
            b"2 1 0:1 / /tmp/copia rw,LOCALIO"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw,Orphan_File"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw,FSNAME=sintetico"
            b" - fuse.sintetico sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - fuse.sintetico sintetico"
            b" rw,SUBTYPE=sintetico\n",
            # Follow-up rodada das 07:20: sinônimo de valor de
            # eixo em chave não enumerada (cache= do CIFS com
            # directio/forcedirectio/strictcache,
            # allow_other com allow_root, rescue=nologreplay
            # com a flag nologreplay) e domínio de valor
            # fechado (fsync=x, case=x, cache=x, rescue=x e
            # caixa alta no valor), em opções e super-opções.
            b"2 1 0:1 / /tmp/copia rw,cache=strict,directio"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento rw,cache=none,directio\n",
            b"2 1 0:1 / /tmp/copia rw,cache=loose,strictcache"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento"
            b" rw,cache=strict,forcedirectio\n",
            b"2 1 0:1 / /tmp/copia rw,directio,strictcache"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento"
            b" rw,forcedirectio,strictcache\n",
            b"2 1 0:1 / /tmp/copia rw,allow_other,allow_root"
            b" - fuse.sintetico sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - fuse.sintetico sintetico"
            b" rw,allow_root,allow_other\n",
            b"2 1 0:1 / /tmp/copia rw,rescue=nologreplay,nologreplay"
            b" - btrfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,nologreplay,rescue=nologreplay\n",
            b"2 1 0:1 / /tmp/copia rw,fsync=x"
            b" - overlay overlay rw\n",
            b"2 1 0:1 / /tmp/copia rw - overlay overlay"
            b" rw,fsync=x\n",
            b"2 1 0:1 / /tmp/copia rw,case=x"
            b" - vfat /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - vfat /dev/sintetico"
            b" rw,case=x\n",
            b"2 1 0:1 / /tmp/copia rw,cache=x"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,rescue=x\n",
            b"2 1 0:1 / /tmp/copia rw,cache=NONE"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw - overlay overlay"
            b" rw,fsync=VOLATILE\n",
            b"2 1 0:1 / /tmp/copia rw,case=LOWER"
            b" - vfat /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,rescue=NOLOGREPLAY\n",
            # Revisão independente rodada das 07:20: domínio
            # de valor das demais chaves enumeradas (data=x,
            # errors=x, compress=x, caixa alta no valor),
            # sinônimo valor/flag (cache= com loose/fscache/fsc,
            # rescue= com a flag de mesmo nome) e chave só com
            # valor em forma de flag, em opções e super-opções.
            b"2 1 0:1 / /tmp/copia rw,data=x"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,errors=x\n",
            b"2 1 0:1 / /tmp/copia rw,compress=x"
            b" - btrfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,compress-force=ZSTD\n",
            b"2 1 0:1 / /tmp/copia rw,proto=TCP"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,sec=x\n",
            b"2 1 0:1 / /tmp/copia rw,dax=x"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,space_cache=V2\n",
            b"2 1 0:1 / /tmp/copia rw,uuid=ON"
            b" - overlay overlay rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,barrier=2\n",
            b"2 1 0:1 / /tmp/copia rw,trans=x"
            b" - 9p hostshare rw\n",
            b"2 1 0:1 / /tmp/copia rw - overlay overlay"
            b" rw,redirect_dir=x\n",
            b"2 1 0:1 / /tmp/copia rw,vers=x"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - 9p hostshare"
            b" rw,cache=loose,loose\n",
            b"2 1 0:1 / /tmp/copia rw,cache=fscache,fscache"
            b" - 9p hostshare rw\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,rescue=usebackuproot,usebackuproot\n",
            b"2 1 0:1 / /tmp/copia rw,cache"
            b" - cifs //servidor/compartilhamento rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,data\n",
            b"2 1 0:1 / /tmp/copia rw,proto"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,rescue\n",
            # Revisão rodada das 08:05: domínio das chaves
            # enumeradas restantes, valor numérico/octal
            # forjado, sinônimo trans=/flag e chave só com
            # valor em forma de flag, nos dois campos.
            b"2 1 0:1 / /tmp/copia rw,xprtsec=x"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,minorversion=9\n",
            b"2 1 0:1 / /tmp/copia rw,recover_session=x"
            b" - ceph servidor:/ rw\n",
            b"2 1 0:1 / /tmp/copia rw - ceph servidor:/"
            b" rw,write_from_replica=x\n",
            b"2 1 0:1 / /tmp/copia rw,uid=x"
            b" - tmpfs tmpfs rw\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs"
            b" rw,gid=x\n",
            b"2 1 0:1 / /tmp/copia rw,mode=999"
            b" - tmpfs tmpfs rw\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs"
            b" rw,umask=888\n",
            b"2 1 0:1 / /tmp/copia rw,port=x"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,rsize=x\n",
            b"2 1 0:1 / /tmp/copia rw,commit=x"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - 9p hostshare"
            b" rw,trans=tcp,tcp\n",
            b"2 1 0:1 / /tmp/copia rw,xprtsec"
            b" - nfs4 servidor:/export rw\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs"
            b" rw,mode\n",
            # Follow-up rodada das 08:05: domínio das chaves
            # de valor livre nomeadas no PR #776
            # (cache_strategy=, threads=, type=, hash=) e das
            # demais do mesmo mecanismo, nos dois campos.
            b"2 1 0:1 / /tmp/copia rw,cache_strategy=x"
            b" - 9p hostshare rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,cache_strategy=READAROUND\n",
            b"2 1 0:1 / /tmp/copia rw,threads=x"
            b" - fuse.sintetico sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,threads=PERCPU\n",
            b"2 1 0:1 / /tmp/copia rw,threads=-1"
            b" - fuse.sintetico sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,hash=x\n",
            b"2 1 0:1 / /tmp/copia rw,hash=SHA256"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,type=x\n",
            b"2 1 0:1 / /tmp/copia rw,type=EXT4"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,cache_strategy\n",
            b"2 1 0:1 / /tmp/copia rw,threads"
            b" - fuse.sintetico sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,hash\n",
            b"2 1 0:1 / /tmp/copia rw,type"
            b" - ext4 /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,sb=x\n",
            b"2 1 0:1 / /tmp/copia rw,resize=x"
            b" - tmpfs tmpfs rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,tz=x\n",
            b"2 1 0:1 / /tmp/copia rw,iocharset=x"
            b" - vfat /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,ratio=x\n",
            b"2 1 0:1 / /tmp/copia rw,sbsector=x"
            b" - xfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,type=X\n",
            # Revisão rodada das 08:05: domínio restante do
            # mesmo mecanismo (mountvers=/addr= e afins,
            # afid/cruid/creator numéricos e forma de flag de
            # chave de nome/caminho/endereço), nos dois campos.
            b"2 1 0:1 / /tmp/copia rw,mountvers=x\n",
            # Endereços NFS malformados que a regex permissiva
            # aceitava: octeto IPv4 fora da faixa, IPv6 inválido
            # e grafia numérica Unicode.
            b"2 1 0:1 / /tmp/copia rw,addr=192.0.2.999\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,clientaddr=2001:db8::zz\n",
            b"2 1 0:1 / /tmp/copia rw,mountaddr=999.1.1.1\n",
            "2 1 0:1 / /tmp/copia rw,addr=\uff11\uff12\uff17.0.0.1\n".encode(),
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,addr=x\n",
            b"2 1 0:1 / /tmp/copia rw,clientaddr=x\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,mountaddr=x\n",
            b"2 1 0:1 / /tmp/copia rw,afid=x\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento rw,cruid=x\n",
            b"2 1 0:1 / /tmp/copia rw,creator=x\n",
            b"2 1 0:1 / /tmp/copia rw,addr\n",
            b"2 1 0:1 / /tmp/copia rw - overlay overlay"
            b" rw,lowerdir\n",
            b"2 1 0:1 / /tmp/copia rw,workdir\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,subvol\n",
            # Follow-up rodada das 09:50: domínio restante do
            # mesmo mecanismo (versão de protocolo, nível de
            # compressão, endereço, percentual, porta,
            # journal_ioprio, time_offset e forma de flag de
            # chave enumerada/de nome), nos dois campos.
            b"2 1 0:1 / /tmp/copia rw,vers=999\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,vers=4.9\n",
            b"2 1 0:1 / /tmp/copia rw,nfsvers=9\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,mountvers=9\n",
            b"2 1 0:1 / /tmp/copia rw,minproto=9\n",
            b"2 1 0:1 / /tmp/copia rw - autofs sintetico"
            b" rw,maxproto=1\n",
            b"2 1 0:1 / /tmp/copia rw,compress=zstd:999\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,compress=zlib:0\n",
            b"2 1 0:1 / /tmp/copia rw,compress=lzo:3\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,compress-force=no:3\n",
            b"2 1 0:1 / /tmp/copia rw,addr=999.999.999.999\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,addr=:::\n",
            b"2 1 0:1 / /tmp/copia rw,clientaddr=-exemplo.com\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,mountaddr=12345::1\n",
            b"2 1 0:1 / /tmp/copia rw,size=999%\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs"
            b" rw,nr_inodes=101%\n",
            b"2 1 0:1 / /tmp/copia rw,resize=999%\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,port=99999\n",
            b"2 1 0:1 / /tmp/copia rw,mountport=65536\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,journal_ioprio=8\n",
            b"2 1 0:1 / /tmp/copia rw,time_offset=9999\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,checkpoint\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs rw,mpol\n",
            b"2 1 0:1 / /tmp/copia rw,huge\n",
            b"2 1 0:1 / /tmp/copia rw - fuse.sintetico"
            b" sintetico rw,fsname\n",
            b"2 1 0:1 / /tmp/copia rw,subtype\n",
            b"2 1 0:1 / /tmp/copia rw - 9p hostshare rw,aname\n",
            b"2 1 0:1 / /tmp/copia rw,uname\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento rw,domain\n",
            b"2 1 0:1 / /tmp/copia rw,username\n",
            b"2 1 0:1 / /tmp/copia rw - ceph servidor:/"
            b" rw,snapdirname\n",
            b"2 1 0:1 / /tmp/copia rw,mds_namespace\n",
            b"2 1 0:1 / /tmp/copia rw - ceph servidor:/"
            b" rw,crush_location\n",
            b"2 1 0:1 / /tmp/copia rw,usrjquota\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,grpjquota\n",
            b"2 1 0:1 / /tmp/copia rw,compress_extension\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,nocompress_extension\n",
            b"2 1 0:1 / /tmp/copia"
            b" rw,compress_extension=so,nocompress_extension=so"
            b" - f2fs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,local_lock=none,lock\n",
            # Revisão independente rodada das 11:35: mesmo
            # mecanismo restante (eixo compress/compress-force,
            # mínimo acima do máximo, valor da flag desligada,
            # faixa de uid/tz/nconnect/logbufs, tamanho zero,
            # sufixo numérico fora da chave de tamanho — com
            # port=1k quebrando o int() —, último rótulo DNS
            # não alfabético e caminho/nome forjado), nos
            # dois campos.
            b"2 1 0:1 / /tmp/copia"
            b" rw,compress=zstd,compress-force=zlib"
            b" - btrfs /dev/sintetico rw\n",
            b"2 1 0:1 / /tmp/copia rw - autofs sintetico"
            b" rw,minproto=5,maxproto=2\n",
            b"2 1 0:1 / /tmp/copia rw,acregmin=60,acregmax=3\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,acdirmin=60,acdirmax=3\n",
            b"2 1 0:1 / /tmp/copia"
            b" rw,min_batch_time=100,max_batch_time=10\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,nodiscard,discard_unit=block\n",
            b"2 1 0:1 / /tmp/copia"
            b" rw,nocheck_int,check_int_print_mask=1\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs"
            b" rw,uid=4294967296\n",
            b"2 1 0:1 / /tmp/copia rw,gid=999999999999\n",
            b"2 1 0:1 / /tmp/copia rw - vfat /dev/sintetico"
            b" rw,tz=9999\n",
            b"2 1 0:1 / /tmp/copia rw,tz=-9999\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,nconnect=0\n",
            b"2 1 0:1 / /tmp/copia rw,nconnect=17\n",
            b"2 1 0:1 / /tmp/copia rw - fuse.sintetico"
            b" sintetico rw,threads=0\n",
            b"2 1 0:1 / /tmp/copia rw,ratio=999\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,metadata_ratio=999\n",
            b"2 1 0:1 / /tmp/copia rw,unusable_cap=999\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,subvol=relativo\n",
            b"2 1 0:1 / /tmp/copia rw,subvol=/../fora\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,device=x\n",
            b"2 1 0:1 / /tmp/copia rw,logdev=x\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,usrjquota=/etc/sintetico\n",
            b"2 1 0:1 / /tmp/copia rw,compress_extension=../x\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,compress_extension=.so\n",
            b"2 1 0:1 / /tmp/copia rw,codepage=0\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,rsize=0\n",
            b"2 1 0:1 / /tmp/copia rw,wsize=0\n",
            b"2 1 0:1 / /tmp/copia rw - xfs /dev/sintetico"
            b" rw,logbufs=99\n",
            b"2 1 0:1 / /tmp/copia rw,logbufs=1\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,subvolid=0\n",
            b"2 1 0:1 / /tmp/copia rw,thread_pool=0\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,port=1k\n",
            b"2 1 0:1 / /tmp/copia rw,port=2049%\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs"
            b" rw,uid=1000k\n",
            b"2 1 0:1 / /tmp/copia rw,uid=1000%\n",
            b"2 1 0:1 / /tmp/copia rw - vfat /dev/sintetico"
            b" rw,codepage=437k\n",
            b"2 1 0:1 / /tmp/copia rw,addr=192.0.2.1k\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,addr=a.b\n",
            b"2 1 0:1 / /tmp/copia rw,nr_inodes=50k\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento rw,echo_interval=0\n",
            # Revisão rodada das 12:05: mesmo mecanismo
            # restante (chave numérica/octal/enumerada com
            # valor livre, flag restante com valor, mesmo
            # eixo em duas grafias, dotsOK fora da grafia
            # canônica e porta zero), nos dois campos.
            b"2 1 0:1 / /tmp/copia rw,pipe_ino=x\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs"
            b" rw,nr_blocks=x\n",
            b"2 1 0:1 / /tmp/copia rw,nr_blocks=101%\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento rw,noforceuid=x\n",
            b"2 1 0:1 / /tmp/copia rw,noforcegid=x\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento"
            b" rw,strictsync,nostrictsync\n",
            b"2 1 0:1 / /tmp/copia rw,forceuid,noforceuid\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento rw,snapshot=x\n",
            b"2 1 0:1 / /tmp/copia rw,map=x\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,fatal_errors=x\n",
            b"2 1 0:1 / /tmp/copia rw,auto_unmount=x\n",
            b"2 1 0:1 / /tmp/copia rw - fuse.sintetico"
            b" sintetico rw,max_background=x\n",
            b"2 1 0:1 / /tmp/copia rw,congestion_threshold=x\n",
            b"2 1 0:1 / /tmp/copia rw - fuse.sintetico"
            b" sintetico rw,time_gran=x\n",
            b"2 1 0:1 / /tmp/copia rw,reserve_root=x\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,resuid=x,resgid=x\n",
            b"2 1 0:1 / /tmp/copia rw,journal_dev=x\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,max_dir_size_kb=x\n",
            b"2 1 0:1 / /tmp/copia rw,bsddf,minixdf\n",
            b"2 1 0:1 / /tmp/copia rw - xfs /dev/sintetico"
            b" rw,noalign=x\n",
            b"2 1 0:1 / /tmp/copia rw,allow_utime=999\n",
            b"2 1 0:1 / /tmp/copia rw - vfat /dev/sintetico"
            b" rw,dotsOK=x\n",
            b"2 1 0:1 / /tmp/copia rw,DOTSOK\n",
            b"2 1 0:1 / /tmp/copia rw - udf /dev/sintetico"
            b" rw,session=x,lastblock=x\n",
            b"2 1 0:1 / /tmp/copia rw,undelete=x\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,port=0\n",
            b"2 1 0:1 / /tmp/copia rw,mountport=0\n",
            # Revisão rodada das 12:35: mesmo mecanismo
            # restante (componente .. em caminho/nome,
            # faixa de namlen/rsize/wsize, zero em chave
            # de contagem, numérico acima de int64 e eixo
            # NFSv4/minorversion/montagem), nos dois
            # campos.
            b"2 1 0:1 / /tmp/copia rw,upperdir=../x\n",
            b"2 1 0:1 / /tmp/copia rw - overlay overlay"
            b" rw,lowerdir=/a/../b\n",
            b"2 1 0:1 / /tmp/copia rw,snapdirname=../x\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento rw,domain=../x\n",
            b"2 1 0:1 / /tmp/copia rw,fsname=../x\n",
            b"2 1 0:1 / /tmp/copia rw - cgroup cgroup"
            b" rw,name=../x\n",
            b"2 1 0:1 / /tmp/copia rw,context=../x\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,namlen=0\n",
            b"2 1 0:1 / /tmp/copia rw,namlen=99999\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,rsize=999999999\n",
            b"2 1 0:1 / /tmp/copia rw,wsize=999999999\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,timeo=0\n",
            b"2 1 0:1 / /tmp/copia rw,active_logs=0\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,fragment=0\n",
            b"2 1 0:1 / /tmp/copia rw,sbsector=0\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,block_unit=0\n",
            b"2 1 0:1 / /tmp/copia rw,max_connect=0\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,alloc_start=99999999999999999999\n",
            b"2 1 0:1 / /tmp/copia rw,afid=99999999999999999999\n",
            b"2 1 0:1 / /tmp/copia rw - nfs servidor:/export"
            b" rw,vers=3,minorversion=1\n",
            b"2 1 0:1 / /tmp/copia rw,nfsvers=3,minorversion=1\n",
            b"2 1 0:1 / /tmp/copia rw,vers=4,mountproto=tcp\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,vers=4,mountport=123\n",
            # Revisão rodada das 14:20 (redespacho): mesmo
            # mecanismo restante (zero à esquerda numérico,
            # minorversion fora do NFSv4,
            # resuid/resgid fora de 32 bits, overlay
            # upper/work, mesmo arquivo/dispositivo em
            # duas chaves, swidth não múltiplo de sunit,
            # congestion acima do máximo, active_logs/
            # fragment/codepage fora da faixa, máscara
            # octal acima de 0777, componente vazio ou
            # "." em caminho/nome, iocharset com separador
            # na borda, flag desligada com a chave do
            # mesmo estado e sign/nosign divergente do
            # sec=), nos dois campos.
            b"2 1 0:1 / /tmp/copia rw,uid=01000\n",
            b"2 1 0:1 / /tmp/copia rw - nfs4 servidor:/export"
            b" rw,port=02049\n",
            b"2 1 0:1 / /tmp/copia rw,size=050%\n",
            b"2 1 0:1 / /tmp/copia rw - fuse.sintetico"
            b" sintetico rw,threads=04\n",
            b"2 1 0:1 / /tmp/copia rw,tz=0180\n",
            b"2 1 0:1 / /tmp/copia rw - nfs servidor:/export"
            b" rw,vers=3,minorversion=0\n",
            b"2 1 0:1 / /tmp/copia rw,resuid=4294967296\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,resgid=9999999999\n",
            b"2 1 0:1 / /tmp/copia rw,upperdir=/a\n",
            b"2 1 0:1 / /tmp/copia rw - overlay overlay"
            b" rw,workdir=/b\n",
            b"2 1 0:1 / /tmp/copia"
            b" rw,lowerdir=/a,upperdir=/a,workdir=/c\n",
            b"2 1 0:1 / /tmp/copia rw - overlay overlay"
            b" rw,lowerdir=/a,upperdir=/b,workdir=/b\n",
            b"2 1 0:1 / /tmp/copia"
            b" rw,lowerdir=/a:/a,upperdir=/b,workdir=/c\n",
            b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico"
            b" rw,usrjquota=aquota.user,grpjquota=aquota.user\n",
            b"2 1 0:1 / /tmp/copia rw,logdev=/dev/x,rtdev=/dev/x\n",
            b"2 1 0:1 / /tmp/copia rw - xfs /dev/sintetico"
            b" rw,device=/dev/x,logdev=/dev/x\n",
            b"2 1 0:1 / /tmp/copia rw,sunit=8,swidth=12\n",
            b"2 1 0:1 / /tmp/copia rw - fuse.sintetico"
            b" sintetico rw,max_background=12,"
            b"congestion_threshold=99\n",
            b"2 1 0:1 / /tmp/copia rw,active_logs=3\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,fragment=101\n",
            b"2 1 0:1 / /tmp/copia rw,umask=1777\n",
            b"2 1 0:1 / /tmp/copia rw - tmpfs tmpfs"
            b" rw,fmask=7777\n",
            b"2 1 0:1 / /tmp/copia rw,subvol=/a//b\n",
            b"2 1 0:1 / /tmp/copia rw - btrfs /dev/sintetico"
            b" rw,subvol=/a/./b\n",
            b"2 1 0:1 / /tmp/copia rw,subvol=/a/\n",
            b"2 1 0:1 / /tmp/copia rw - overlay overlay"
            b" rw,lowerdir=/a//b\n",
            b"2 1 0:1 / /tmp/copia rw,fsname=./x\n",
            b"2 1 0:1 / /tmp/copia rw - cgroup cgroup rw,name=.\n",
            b"2 1 0:1 / /tmp/copia rw,codepage=99999\n",
            b"2 1 0:1 / /tmp/copia rw - vfat /dev/sintetico"
            b" rw,iocharset=utf8-\n",
            b"2 1 0:1 / /tmp/copia rw,nocheck_int,check_int_data\n",
            b"2 1 0:1 / /tmp/copia rw - f2fs /dev/sintetico"
            b" rw,nocheck_int_data,check_int_print_mask=1\n",
            b"2 1 0:1 / /tmp/copia rw,sign,sec=none\n",
            b"2 1 0:1 / /tmp/copia rw - cifs"
            b" //servidor/compartilhamento rw,nosign,sec=krb5p\n",
        ]
        for indice, linha in enumerate(forjados):
            mountinfo = base / f"mountinfo-separador-{indice}"
            mountinfo.write_bytes(raiz + linha)
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente._pontos_de_montagem(mountinfo)
        truncado = base / "mountinfo-separador-truncado"
        truncado.write_bytes(
            raiz + b"2 1 0:1 / /tmp/copia rw - ext4 /dev/sintetico rw"
        )
        with self.assertRaises(sandbox_codigo.SandboxError):
            sandbox_agente._pontos_de_montagem(truncado)
        # Diagnóstico da linha forjada cita linha, tipo e
        # chaves, sem ecoar caminho nem valor.
        diagnostico = base / "mountinfo-diagnostico"
        diagnostico.write_bytes(
            raiz
            + b"2 1 0:1 / /tmp/copia rw - autofs sintetico"
            b" rw,pipe_ino=x\n"
        )
        with self.assertRaises(
            sandbox_codigo.SandboxError,
        ) as contexto:
            sandbox_agente._pontos_de_montagem(diagnostico)
        mensagem = str(contexto.exception)
        self.assertIn("linha 2", mensagem)
        self.assertIn("autofs", mensagem)
        self.assertIn("pipe_ino", mensagem)
        self.assertNotIn("/tmp/copia", mensagem)
        # Sem sobrebloqueio: nome legítimo com caractere que o kernel
        # emite cru casa com o ponto de montagem real, opções ro/rw
        # do kernel e raiz de arquivo apagado seguem aceitos.
        legitimo = base / "mountinfo-separador-legitimo"
        legitimo.write_bytes(
            raiz
            + "2 1 0:1 / /tmp/copia\u00a0x rw - ext4 /dev/sintetico rw\n".encode()
            + "3 1 0:1 / /tmp/copia\u2028x rw,relatime - ext4 /dev/sintetico rw\n".encode()
            + b"4 1 0:1 / /tmp/copia\x0cx ro,nosuid,nodev,noexec"
            b" - fuse.portal portal ro\n"
            + b"5 1 0:1 /.#mascara//deleted /proc/mascara ro - proc proc ro\n"
            # Formas legítimas do kernel sem sobrebloqueio: NFS,
            # CIFS, overlay, 9p, autofs e binfmt_misc.
            + b"6 1 0:5 / /tmp/nfs rw,relatime - nfs4 servidor:/export"
            b" rw,vers=4.2\n"
            + b"7 1 0:5 / /tmp/cifs rw,relatime - cifs"
            b" //servidor/compartilhamento rw,vers=3.0\n"
            + b"8 1 0:5 / /tmp/overlay rw,relatime - overlay overlay"
            b" rw,lowerdir=/a:/b,upperdir=/c,workdir=/d,uuid=on\n"
            + b"9 1 0:5 / /tmp/9p rw,relatime - 9p hostshare"
            b" rw,trans=virtio\n"
            + b"10 1 0:5 / /tmp/autofs rw,relatime - autofs systemd-1"
            b" rw,fd=30,pgrp=1,timeout=0,minproto=5,maxproto=5,direct\n"
            + b"11 1 0:5 / /proc/sys/fs/binfmt_misc rw,relatime"
            b" - binfmt_misc binfmt_misc rw\n"
            # Propagação legítima do kernel sem sobrebloqueio:
            # shared e master coexistem, propagate_from acompanha
            # master e chave de opção com dígito/sublinhado vale.
            + b"12 1 0:5 / /tmp/compartilhada rw shared:12 master:3"
            b" - ext4 /dev/sintetico rw\n"
            + b"13 1 0:5 / /tmp/escrava rw master:3 propagate_from:1"
            b" - ext4 /dev/sintetico rw\n"
            + b"14 1 0:5 / /tmp/ambas rw shared:14 master:3"
            b" propagate_from:1 - ext4 /dev/sintetico rw\n"
            + b"15 1 0:5 / /tmp/memoria rw,nosuid,nodev - tmpfs tmpfs"
            b" rw,size=1024k,nr_inodes=1024,inode64\n"
            # Bind remount legítimo sem sobrebloqueio: o modo das
            # opções por-montagem diverge do superbloco (ro sobre
            # rw e rw sobre ro) e valor legítimo com pontuação,
            # inclusive "errors=remount-ro" e "discard=async",
            # segue aceito.
            + b"16 1 0:5 / /tmp/remount-ro ro,relatime - ext4"
            b" /dev/sintetico rw,errors=remount-ro,discard=async\n"
            + b"17 1 0:5 / /tmp/remount-rw rw,relatime - ext4"
            b" /dev/sintetico ro,data=ordered,commit=5\n"
            + b"18 1 0:5 / /tmp/contexto rw,relatime,seclabel"
            b" - ext4 /dev/sintetico"
            b" rw,context=system_u:object_r:tmp_t:s0\n"
            # Flags genéricas legítimas sem sobrebloqueio: eixo
            # atime único com nodiratime ao lado, sync com
            # dirsync, acl/user_xattr e discard com valor.
            + b"19 1 0:5 / /tmp/atime rw,relatime,nodiratime"
            b" - ext4 /dev/sintetico rw,acl,user_xattr\n"
            + b"20 1 0:5 / /tmp/sync rw,sync,dirsync"
            b" - ext4 /dev/sintetico rw,discard=async\n"
            + b"21 1 0:5 / /tmp/strict rw,strictatime,nodiratime"
            b" - ext4 /dev/sintetico rw\n"
            + b"22 1 0:5 / /tmp/diratime rw,relatime,diratime"
            b" - ext4 /dev/sintetico rw,noatime,nodiratime\n"
            # Opções específicas legítimas sem sobrebloqueio: um
            # lado só de cada par, valor legítimo (discard=async,
            # barrier=1, compress=zstd, space_cache=v2, uuid=on,
            # dax=always, data=ordered, errors=remount-ro) e
            # coexistências reais (ssd com ssd_spread, usrquota
            # com grpquota/prjquota, compress_extension com
            # nocompress_extension, dotsOK do vfat).
            + b"23 1 0:5 / /tmp/discard rw,relatime - ext4"
            b" /dev/sintetico rw,discard,data=ordered\n"
            + b"24 1 0:5 / /tmp/nodiscard rw,relatime - ext4"
            b" /dev/sintetico rw,nodiscard,barrier=1\n"
            + b"25 1 0:5 / /tmp/btrfs rw,relatime - btrfs"
            b" /dev/sintetico rw,ssd,ssd_spread,space_cache=v2,"
            b"subvolid=5,subvol=/,compress=zstd:3,discard=async\n"
            + b"26 1 0:5 / /tmp/btrfs2 rw,noatime - btrfs"
            b" /dev/sintetico rw,nossd,nospace_cache,nocompress,"
            b"autodefrag\n"
            + b"27 1 0:5 / /tmp/xfs rw,relatime - xfs"
            b" /dev/sintetico rw,attr2,inode64,logbufs=8,"
            b"logbsize=32k,usrquota,grpquota,prjquota\n"
            + b"28 1 0:5 / /tmp/xfs2 rw,relatime - xfs"
            b" /dev/sintetico rw,attr2,inode64,noquota\n"
            + b"29 1 0:5 / /tmp/nfs-hard rw,relatime - nfs4"
            b" servidor:/export rw,vers=4.2,rsize=1048576,"
            b"wsize=1048576,hard,proto=tcp,timeo=600,retrans=2,"
            b"sec=sys,local_lock=none\n"
            + b"30 1 0:5 / /tmp/cifs-soft rw,relatime - cifs"
            b" //servidor/compartilhamento rw,vers=3.0,soft,"
            b"cache=strict\n"
            + b"31 1 0:5 / /tmp/f2fs rw,relatime - f2fs"
            b" /dev/sintetico rw,background_gc=on,gc_merge,"
            b"discard,inline_data,compress_algorithm=lz4,"
            b"compress_extension=so,nocompress_extension=apk\n"
            + b"32 1 0:5 / /tmp/vfat rw,relatime - vfat"
            b" /dev/sintetico rw,dotsOK,utf8,shortname=mixed,"
            b"codepage=437,iocharset=utf8\n"
            + b"33 1 0:5 / /tmp/overlay2 rw,relatime - overlay"
            b" overlay rw,lowerdir=/a:/b,upperdir=/c,workdir=/d,"
            b"uuid=on,metacopy=on,index=on,xino=auto,"
            b"redirect_dir=on,nfs_export=on\n"
            + b"34 1 0:5 / /tmp/dax rw,relatime - ext4"
            b" /dev/sintetico rw,dax=always,errors=remount-ro\n"
            + b"35 1 0:5 / /tmp/fuse rw,relatime - fuse.sintetico"
            b" sintetico rw,user_id=1000,group_id=1000,"
            b"default_permissions,allow_other,max_read=131072,"
            b"blksize=4096\n"
            + b"36 1 0:5 / /tmp/cgroup rw,nosuid,nodev,noexec"
            b" - cgroup2 cgroup2 rw,nsdelegate,"
            b"memory_recursiveprot\n"
            + b"37 1 0:5 / /tmp/proc rw,nosuid,nodev,noexec"
            b" - proc proc rw,hidepid=2,subset=pid\n"
            + b"38 1 0:5 / /tmp/devpts rw,nosuid,noexec"
            b" - devpts devpts rw,gid=5,mode=620,ptmxmode=000\n"
            # Revisão independente sem sobrebloqueio: um lado só
            # dos pares novos, usrquota com uqnoenforce, NFS
            # proto=rdma/minorversion/mountaddr e actimeo=
            # sozinho ou tempos individuais, FUSE allow_root e
            # btrfs nologreplay seguem aceitos.
            + b"39 1 0:5 / /tmp/xfs2 rw,relatime - xfs"
            b" /dev/sintetico rw,largeio,ikeep,usrquota,uqnoenforce\n"
            + b"40 1 0:5 / /tmp/cifs2 rw,relatime - cifs"
            b" //servidor/compartilhamento"
            b" rw,sign,forcedirectio,mapposix\n"
            + b"41 1 0:5 / /tmp/nfs-rdma rw,relatime - nfs4"
            b" servidor:/export rw,vers=4.2,minorversion=1,"
            b"proto=rdma,mountaddr=192.0.2.1,actimeo=60\n"
            + b"42 1 0:5 / /tmp/nfs-ac rw,relatime - nfs4"
            b" servidor:/export rw,acregmin=30,acregmax=60\n"
            + b"43 1 0:5 / /tmp/fuse-root rw,relatime"
            b" - fuse.sintetico sintetico rw,allow_root\n"
            + b"44 1 0:5 / /tmp/btrfs2 rw,relatime - btrfs"
            b" /dev/sintetico rw,nologreplay,subvol=/a,subvolid=5\n"
            + b"45 1 0:5 / /tmp/overlay3 rw,relatime - overlay"
            b" overlay rw,lowerdir=/a,upperdir=/c,workdir=/d,"
            b"uuid=on,fsync=volatile,nouserxattr\n"
            # Revisão rodada das 06:50 sem sobrebloqueio: um
            # lado só dos pares novos e chave FUSE com valor
            # em caixa baixa seguem aceitos.
            + b"46 1 0:5 / /tmp/ext4-orphan rw,relatime - ext4"
            b" /dev/sintetico rw,orphan_file,usrquota,grpquota\n"
            + b"47 1 0:5 / /tmp/nfs-localio rw,relatime - nfs4"
            b" servidor:/export rw,vers=4.2,localio\n"
            + b"48 1 0:5 / /tmp/cifs-symlink rw,relatime - cifs"
            b" //servidor/compartilhamento"
            b" rw,vers=3.0,norwpidforward,mfsymlinks\n"
            + b"49 1 0:5 / /tmp/f2fs-flush rw,relatime - f2fs"
            b" /dev/sintetico rw,nodata_flush,gc_merge\n"
            + b"50 1 0:5 / /tmp/fuse-nome rw,relatime"
            b" - fuse.sintetico sintetico"
            b" rw,fsname=sintetico,subtype=sintetico\n"
            # Follow-up rodada das 07:20 sem sobrebloqueio: um
            # lado só de cada eixo de sinônimo de valor e valor
            # legítimo de cada domínio fechado seguem aceitos,
            # inclusive rescue=usebackuproot com a flag
            # nologreplay e directio com forcedirectio.
            + b"51 1 0:5 / /tmp/cifs-cache rw,relatime"
            b" - cifs //servidor/compartilhamento"
            b" rw,vers=3.0,cache=none\n"
            + b"52 1 0:5 / /tmp/cifs-directio rw,relatime"
            b" - cifs //servidor/compartilhamento"
            b" rw,vers=3.0,directio,forcedirectio\n"
            + b"53 1 0:5 / /tmp/cifs-strictcache rw,relatime"
            b" - cifs //servidor/compartilhamento"
            b" rw,vers=3.0,strictcache\n"
            + b"54 1 0:5 / /tmp/btrfs-rescue rw,relatime"
            b" - btrfs /dev/sintetico"
            b" rw,rescue=usebackuproot,nologreplay,subvol=/a\n"
            + b"55 1 0:5 / /tmp/btrfs-rescue2 rw,relatime"
            b" - btrfs /dev/sintetico rw,rescue=nologreplay\n"
            + b"56 1 0:5 / /tmp/vfat-case rw,relatime"
            b" - vfat /dev/sintetico rw,case=lower,utf8\n"
            + b"57 1 0:5 / /tmp/overlay-fsync rw,relatime"
            b" - overlay overlay"
            b" rw,lowerdir=/a,upperdir=/c,workdir=/d,fsync=volatile\n"
            + b"58 1 0:5 / /tmp/9p-cache rw,relatime - 9p hostshare"
            b" rw,trans=virtio,cache=mmap\n"
            # Revisão rodada das 07:20 sem sobrebloqueio: valor
            # legítimo dos domínios novos (inclusive
            # compress-force=zstd:3 e errors=continue do
            # mountinfo real) e flag legítima de chave de valor
            # (fsync, compress, discard) seguem aceitos.
            + b"59 1 0:5 / /tmp/ext4-dominio rw,relatime - ext4"
            b" /dev/sintetico rw,data=journal,errors=panic,barrier=0\n"
            + b"60 1 0:5 / /tmp/btrfs-dominio rw,relatime - btrfs"
            b" /dev/sintetico rw,compress-force=zstd:3,space_cache=v1\n"
            + b"61 1 0:5 / /tmp/nfs-dominio rw,relatime - nfs4"
            b" servidor:/export rw,vers=4.2,proto=udp,sec=krb5p,"
            b"lookupcache=pos,local_lock=flock\n"
            + b"62 1 0:5 / /tmp/overlay-dominio rw,relatime"
            b" - overlay overlay rw,uuid=off,metacopy=off,"
            b"redirect_dir=nofollow,xino=off,nfs_export=off\n"
            + b"63 1 0:5 / /tmp/f2fs-dominio rw,relatime - f2fs"
            b" /dev/sintetico rw,background_gc=sync,alloc_mode=reuse,"
            b"fsync_mode=nobarrier,checkpoint=disable,"
            b"compress_algorithm=zstd,memory=low,"
            b"discard_unit=segment\n"
            + b"64 1 0:5 / /tmp/flag-valor rw,relatime - xfs"
            b" /dev/sintetico rw,fsync,compress,discard,dax\n"
            # Revisão rodada das 08:05 sem sobrebloqueio:
            # valor legítimo dos domínios novos, numérico com
            # sufixo/percentual e octal seguem aceitos.
            + b"65 1 0:5 / /tmp/nfs-dominio2 rw,relatime"
            b" - nfs4 servidor:/export"
            b" rw,vers=4.2,minorversion=2,xprtsec=tls,port=2049\n"
            + b"66 1 0:5 / /tmp/ceph-dominio rw,relatime"
            b" - ceph servidor:/"
            b" rw,recover_session=clean,write_from_replica=balance\n"
            + b"67 1 0:5 / /tmp/tmpfs-dominio rw,relatime"
            b" - tmpfs tmpfs"
            b" rw,size=50%,nr_inodes=50%,mode=1777,uid=1000,gid=1000\n"
            + b"68 1 0:5 / /tmp/vfat-dominio rw,relatime"
            b" - vfat /dev/sintetico rw,umask=022,codepage=437\n"
            # Follow-up rodada das 08:05 sem sobrebloqueio:
            # valor legítimo das chaves de valor livre
            # (inclusive cache_strategy=readaround e
            # threads=percpu do mountinfo real) segue aceito.
            + b"69 1 0:5 / /tmp/virtiofs-dominio rw,relatime"
            b" - fuse.virtiofs sintetico"
            b" rw,dax=always,cache_strategy=readaround,"
            b"threads=percpu\n"
            + b"70 1 0:5 / /tmp/fuse-threads rw,relatime"
            b" - fuse.sintetico sintetico rw,threads=4\n"
            + b"71 1 0:5 / /tmp/hash-dominio rw,relatime"
            b" - ext4 /dev/sintetico rw,hash=siphash,type=ext4\n"
            + b"72 1 0:5 / /tmp/vfat-dominio2 rw,relatime"
            b" - vfat /dev/sintetico"
            b" rw,tz=UTC,iocharset=utf8,type=9p\n"
            + b"73 1 0:5 / /tmp/tmpfs-dominio2 rw,relatime"
            b" - tmpfs tmpfs rw,resize=50%,hash=sha256\n"
            # Revisão rodada das 08:05 sem sobrebloqueio:
            # mountvers numérico, endereço IP, afid/cruid/
            # creator numéricos e valor de nome/caminho
            # legítimo seguem aceitos.
            + b"74 1 0:5 / /tmp/nfs-dominio3 rw,relatime"
            b" - nfs4 servidor:/export"
            b" rw,mountvers=3,addr=192.0.2.1,"
            b"clientaddr=2001:db8::1,mountaddr=192.0.2.1\n"
            + b"75 1 0:5 / /tmp/9p-dominio rw,relatime"
            b" - 9p hostshare rw,afid=1,cruid=1000,creator=1000\n"
            + b"76 1 0:5 / /tmp/nome-dominio rw,relatime"
            b" - overlay overlay"
            b" rw,lowerdir=/a:/b,subvol=/a,name=sintetico,"
            b"device=/dev/sintetico\n"
            + b"77 1 0:5 / /tmp/nfs-dns rw,relatime"
            b" - nfs4 servidor:/export"
            b" rw,addr=storage.example.test,"
            b"clientaddr=2001:db8::1,mountaddr=192.0.2.1\n"
            # Follow-up rodada das 09:50 sem sobrebloqueio:
            # versão/nível/endereço/percentual/porta legítimos,
            # time_offset negativo, iocharset=utf8 com a flag
            # utf8 e valor das chaves de nome seguem aceitos.
            + b"85 1 0:5 / /tmp/vers-dominio rw,relatime"
            b" - nfs4 servidor:/export"
            b" rw,vers=4.2,mountvers=3,port=2049,"
            b"addr=servidor.exemplo\n"
            + b"86 1 0:5 / /tmp/cifs-vers rw,relatime"
            b" - cifs //servidor/compartilhamento"
            b" rw,vers=3.1.1,domain=sintetico,"
            b"username=sintetico\n"
            + b"87 1 0:5 / /tmp/compress-nivel rw,relatime"
            b" - btrfs /dev/sintetico"
            b" rw,compress=zstd:15,subvol=/a\n"
            + b"88 1 0:5 / /tmp/compress-nivel2 rw,relatime"
            b" - btrfs /dev/sintetico"
            b" rw,compress-force=zlib:9,subvol=/a\n"
            + b"89 1 0:5 / /tmp/tmpfs-percentual rw,relatime"
            b" - tmpfs tmpfs"
            b" rw,size=100%,nr_inodes=50%,mpol=bind,"
            b"huge=always\n"
            + b"90 1 0:5 / /tmp/vfat-offset rw,relatime"
            b" - vfat /dev/sintetico"
            b" rw,dotsOK,utf8,iocharset=utf8,time_offset=-180\n"
            + b"93 1 0:5 / /sys/fs/cgroup/memory rw,relatime"
            b" - cgroup cgroup rw,memory\n"
            + b"91 1 0:5 / /tmp/f2fs-nome rw,relatime"
            b" - f2fs /dev/sintetico"
            b" rw,checkpoint=disable,memory=low,"
            b"compress_extension=so,nocompress_extension=apk\n"
            + b"92 1 0:5 / /tmp/ext4-quota-arquivo rw,relatime"
            b" - ext4 /dev/sintetico"
            b" rw,journal_ioprio=3,usrjquota=aquota.user,"
            b"grpjquota=aquota.group\n"
            # Revisão rodada das 11:35 sem sobrebloqueio: um
            # lado só do eixo, mínimo até o máximo, faixa
            # legítima, sufixo só na chave de tamanho e
            # caminho/nome legítimos seguem aceitos.
            + b"94 1 0:5 / /tmp/eixo-faixa rw,relatime"
            b" - btrfs /dev/sintetico"
            b" rw,compress=zstd,subvol=/a/b,subvolid=5,"
            b"device=/dev/sintetico\n"
            + b"95 1 0:5 / /tmp/min-max rw,relatime"
            b" - nfs4 servidor:/export"
            b" rw,minproto=2,maxproto=5,acregmin=30,"
            b"acregmax=60,acdirmin=30,acdirmax=60,"
            b"nconnect=4,rsize=1048576,wsize=1048576,"
            b"port=2049,addr=servidor.exemplo\n"
            + b"96 1 0:5 / /tmp/faixa-legitima rw,relatime"
            b" - tmpfs tmpfs"
            b" rw,size=1024k,nr_inodes=1024,uid=1000,gid=1000\n"
            + b"97 1 0:5 / /tmp/xfs-faixa rw,relatime"
            b" - xfs /dev/sintetico"
            b" rw,logbufs=8,logbsize=32k,"
            b"min_batch_time=10,max_batch_time=100\n"
            + b"98 1 0:5 / /tmp/f2fs-faixa rw,relatime"
            b" - f2fs /dev/sintetico"
            b" rw,discard,discard_unit=segment,"
            b"compress_extension=so,nocompress_extension=apk\n"
            + b"99 1 0:5 / /tmp/vfat-faixa rw,relatime"
            b" - vfat /dev/sintetico"
            b" rw,codepage=437,tz=-180\n"
            # Revisão rodada das 12:05 sem sobrebloqueio:
            # valor legítimo das chaves restantes, um lado
            # só de cada eixo e dotsOK canônico seguem
            # aceitos.
            + b"100 1 0:5 / /tmp/autofs-pipe rw,relatime"
            b" - autofs sintetico"
            b" rw,fd=30,pgrp=1,timeout=0,minproto=5,"
            b"maxproto=5,direct,pipe_ino=12345\n"
            + b"101 1 0:5 / /tmp/tmpfs-blocos rw,relatime"
            b" - tmpfs tmpfs"
            b" rw,size=1024k,nr_blocks=1024,nr_inodes=50%\n"
            + b"102 1 0:5 / /tmp/cifs-forca rw,relatime"
            b" - cifs //servidor/compartilhamento"
            b" rw,vers=3.0,noforceuid,noforcegid,strictsync,"
            b"snapshot=123456\n"
            + b"103 1 0:5 / /tmp/fuse-limites rw,relatime"
            b" - fuse.sintetico sintetico"
            b" rw,auto_unmount,max_background=12,"
            b"congestion_threshold=9,time_gran=1\n"
            + b"104 1 0:5 / /tmp/ext4-journal rw,relatime"
            b" - ext4 /dev/sintetico"
            b" rw,bsddf,journal_dev=8,max_dir_size_kb=1024\n"
            + b"105 1 0:5 / /tmp/btrfs-fatal rw,relatime"
            b" - btrfs /dev/sintetico"
            b" rw,fatal_errors=panic,subvol=/a\n"
            + b"106 1 0:5 / /tmp/udf-sessao rw,relatime"
            b" - udf /dev/sintetico"
            b" rw,session=0,lastblock=123,undelete,nostrict\n"
            # Revisão rodada das 12:35 sem sobrebloqueio:
            # caminho/nome legítimo, faixa de namlen/
            # rsize/wsize/timeo e eixo NFS legítimo
            # (vers=4.2 com minorversion, vers=3 com UDP)
            # seguem aceitos.
            + b"107 1 0:5 / /tmp/overlay-nome rw,relatime"
            b" - overlay overlay"
            b" rw,lowerdir=/a:/b,upperdir=/c,workdir=/d\n"
            + b"108 1 0:5 / /tmp/nfs-faixa2 rw,relatime"
            b" - nfs4 servidor:/export"
            b" rw,vers=4.2,minorversion=2,proto=tcp,"
            b"namlen=255,rsize=1048576,wsize=1048576,"
            b"timeo=600,max_connect=4\n"
            + b"109 1 0:5 / /tmp/nfs3-udp rw,relatime"
            b" - nfs servidor:/export"
            b" rw,vers=3,proto=udp,mountproto=udp,"
            b"mountport=123\n"
            + b"110 1 0:5 / /tmp/nome-legitimo rw,relatime"
            b" - cgroup cgroup rw,name=systemd\n"
            + b"111 1 0:5 / /tmp/fuse-nome rw,relatime"
            b" - fuse.sintetico sintetico"
            b" rw,fsname=portal,subtype=portal\n"
            # Revisão rodada das 14:20 sem sobrebloqueio:
            # octal com zero à esquerda, eixo NFS coerente,
            # overlay completo ou só lower, arquivo/
            # dispositivo distinto, faixa legítima e nome
            # legítimo seguem aceitos.
            + b"112 1 0:5 / /tmp/octal-legitimo rw,relatime"
            b" - tmpfs tmpfs rw,mode=1777,umask=0022,uid=0\n"
            + b"113 1 0:5 / /tmp/nfs-coerente rw,relatime"
            b" - nfs4 servidor:/export"
            b" rw,vers=4.2,minorversion=2,proto=tcp,port=2049,"
            b"addr=servidor.exemplo\n"
            + b"114 1 0:5 / /tmp/nfs3-montagem rw,relatime"
            b" - nfs servidor:/export"
            b" rw,vers=3,proto=udp,mountproto=udp,mountport=123,"
            b"mountvers=3\n"
            + b"115 1 0:5 / /tmp/overlay-completo rw,relatime"
            b" - overlay overlay"
            b" rw,lowerdir=/a:/b,upperdir=/c,workdir=/d\n"
            + b"116 1 0:5 / /tmp/quota-distinta rw,relatime"
            b" - ext4 /dev/sintetico"
            b" rw,usrjquota=aquota.user,grpjquota=aquota.group,"
            b"resuid=1000,resgid=1000\n"
            + b"117 1 0:5 / /tmp/xfs-stripe rw,relatime"
            b" - xfs /dev/sintetico"
            b" rw,sunit=8,swidth=16,device=/dev/x,logdev=/dev/y,"
            b"rtdev=/dev/z\n"
            + b"118 1 0:5 / /tmp/f2fs-faixa2 rw,relatime"
            b" - f2fs /dev/sintetico"
            b" rw,active_logs=8,fragment=50,check_int,"
            b"check_int_data\n"
            + b"119 1 0:5 / /tmp/vfat-charset rw,relatime"
            b" - vfat /dev/sintetico"
            b" rw,codepage=65001,iocharset=iso8859-1\n"
            + b"120 1 0:5 / /tmp/cifs-sign rw,relatime"
            b" - cifs //servidor/compartilhamento"
            b" rw,sign,sec=krb5p\n"
            + b"121 1 0:5 / /tmp/btrfs-raiz rw,relatime"
            b" - btrfs /dev/sintetico rw,subvol=/\n"
            + b"122 1 0:5 / /tmp/squashfs-threads ro,relatime"
            b" - squashfs /dev/sintetico"
            b" ro,errors=continue,threads=single\n"
        )
        pontos = sandbox_agente._pontos_de_montagem(legitimo)
        self.assertIn(Path("/tmp/copia\u00a0x"), pontos)
        self.assertIn(Path("/tmp/copia\u2028x"), pontos)
        self.assertIn(Path("/tmp/copia\x0cx"), pontos)
        self.assertIn(Path("/proc/mascara"), pontos)
        self.assertIn(Path("/tmp/nfs"), pontos)
        self.assertIn(Path("/tmp/overlay"), pontos)
        self.assertIn(Path("/tmp/compartilhada"), pontos)
        self.assertIn(Path("/tmp/escrava"), pontos)
        self.assertIn(Path("/tmp/ambas"), pontos)
        self.assertIn(Path("/tmp/memoria"), pontos)
        self.assertIn(Path("/tmp/remount-ro"), pontos)
        self.assertIn(Path("/tmp/remount-rw"), pontos)
        self.assertIn(Path("/tmp/contexto"), pontos)
        self.assertIn(Path("/tmp/atime"), pontos)
        self.assertIn(Path("/tmp/sync"), pontos)
        self.assertIn(Path("/tmp/strict"), pontos)
        self.assertIn(Path("/tmp/diratime"), pontos)
        self.assertIn(Path("/tmp/discard"), pontos)
        self.assertIn(Path("/tmp/btrfs"), pontos)
        self.assertIn(Path("/tmp/xfs"), pontos)
        self.assertIn(Path("/tmp/nfs-hard"), pontos)
        self.assertIn(Path("/tmp/f2fs"), pontos)
        self.assertIn(Path("/tmp/vfat"), pontos)
        self.assertIn(Path("/tmp/overlay2"), pontos)
        self.assertIn(Path("/tmp/cgroup"), pontos)
        self.assertIn(Path("/tmp/ext4-orphan"), pontos)
        self.assertIn(Path("/tmp/nfs-localio"), pontos)
        self.assertIn(Path("/tmp/cifs-symlink"), pontos)
        self.assertIn(Path("/tmp/f2fs-flush"), pontos)
        self.assertIn(Path("/tmp/fuse-nome"), pontos)
        self.assertIn(Path("/tmp/cifs-cache"), pontos)
        self.assertIn(Path("/tmp/cifs-directio"), pontos)
        self.assertIn(Path("/tmp/btrfs-rescue"), pontos)
        self.assertIn(Path("/tmp/vfat-case"), pontos)
        self.assertIn(Path("/tmp/overlay-fsync"), pontos)
        # O mountinfo real do ambiente segue aceito, sem sobrebloqueio.
        if sys.platform.startswith("linux") and Path(
            "/proc/self/mountinfo"
        ).exists():
            self.assertIn(Path("/"), sandbox_agente._pontos_de_montagem())

    def test_timeout_remove_container_e_preserva_falha(self):
        calls = []

        def run(command, **kwargs):
            if command[1] == "info":
                return subprocess.CompletedProcess(command, 0)
            if command[1:3] == ["image", "inspect"]:
                return subprocess.CompletedProcess(
                    command,
                    0,
                    stdout=json.dumps({"Id": "sha256:" + "c" * 64, "RepoDigests": [DIGEST], "Config": {"Env": ["PATH=/usr/local/bin", "PYTHON_VERSION=3.12.0"], "Volumes": None}}).encode(),
                )
            if command[1] == "run":
                cidfile = Path(
                    next(
                        arg.split("=", 1)[1]
                        for arg in command
                        if arg.startswith("--cidfile=")
                    )
                )
                cidfile.write_text(CONTAINER_ID, encoding="ascii")
                raise subprocess.TimeoutExpired(command, 300)
            if command[1:3] == ["rm", "--force"]:
                calls.append(command)
                return subprocess.CompletedProcess(command, 0)
            self.fail(f"comando Docker inesperado: {command}")

        with patch("sandbox_codigo.subprocess.run", side_effect=run):
            with self.assertRaises(sandbox_codigo.SandboxError):
                sandbox_agente.executar_agente(self.worktree, DIGEST, COMANDO)
        self.assertIn(["docker", "rm", "--force", CONTAINER_ID], calls)


if __name__ == "__main__":
    unittest.main()
