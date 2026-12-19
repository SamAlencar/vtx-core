"""VTX-147: execução de código Python em contêiner Docker descartável.

O wrapper não transforma Docker em uma VM. O daemon/kernel do host permanecem
na base de confiança. Nenhuma saída do código não confiável é repassada.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

_IMAGE_DIGEST = re.compile(
    r"^[a-z0-9]+(?:[._-][a-z0-9]+)*(?:/[a-z0-9]+(?:[._-][a-z0-9]+)*)*"
    r"(?::[0-9]+)?(?:/[a-z0-9]+(?:[._-][a-z0-9]+)*)*"
    r"@sha256:[0-9a-f]{64}$"
)
_CONTAINER_ID = re.compile(r"^[0-9a-f]{64}$")
_ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
# Variáveis da configuração da imagem são herdadas pelo contêiner: as
# flags só sobrescrevem HOME/PATH/PYTHONNOUSERSITE/PYTHONDONTWRITEBYTECODE.
# Nome que redireciona carregamento de código, interpretador, confiança
# ou credencial recusa a imagem, em vez de confiar no ambiente dela.
_ENV_PROIBIDAS = frozenset({
    "ALL_PROXY", "ANT_OPTS", "BASHOPTS", "BASH_ENV", "CARGO_HOME", "CC",
    "CLASSPATH", "CURL_CA_BUNDLE", "CURL_HOME", "CXX", "DOCKER_CONFIG",
    "ENV", "GCONV_PATH", "GIT_DIR", "GIT_EXEC_PATH", "GIT_SSL_CAINFO",
    "GIT_SSH", "GIT_SSH_COMMAND", "GIT_TEMPLATE_DIR", "GIT_WORK_TREE",
    "GLIBC_TUNABLES", "GOFLAGS", "GOPROXY", "GRADLE_OPTS", "HTTPS_PROXY",
    "HTTP_PROXY", "IFS", "JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS",
    "KRB5_CONFIG", "KUBECONFIG", "LD", "MAVEN_OPTS", "NODE_EXTRA_CA_CERTS",
    "DOTNET_STARTUP_HOOKS", "NPM_CONFIG_REGISTRY", "PIP_EXTRA_INDEX_URL",
    "PIP_FIND_LINKS", "PIP_INDEX_URL", "PIP_TRUSTED_HOST",
    "NODE_OPTIONS", "NODE_PATH", "NODE_REPL_EXTERNAL_MODULE", "OPENSSL_CONF",
    "OPENSSL_ENGINES", "OPENSSL_MODULES", "PERL5DB", "PERL5LIB", "PERL5OPT",
    "PERL5PERLRC", "PS4", "PYTHONBREAKPOINT", "PYTHONEXECUTABLE",
    "PYTHONHOME", "PYTHONINSPECT", "PYTHONPATH", "PYTHONSAFEPATH",
    "PYTHONSTARTUP", "PYTHONUSERBASE", "REQUESTS_CA_BUNDLE", "RUBYLIB",
    "RUBYOPT", "RUSTC_WORKSPACE_WRAPPER", "RUSTC_WRAPPER", "SBT_OPTS",
    "SHELLOPTS", "SSH_ASKPASS", "SSLKEYLOGFILE", "SSL_CERT_DIR",
    "SSL_CERT_FILE", "SUDO_ASKPASS", "TMPDIR", "WGETRC", "XDG_CONFIG_HOME",
    "XDG_DATA_HOME", "ZDOTDIR", "_JAVA_OPTIONS",
    # Continuação da revisão: execução via editor/pager/askpass, casa de
    # toolchain, confiança desligada, índice alternativo e URL com
    # credencial embutida são a mesma classe de redirecionamento.
    "APP_KEY", "AWS_CA_BUNDLE", "BROWSER", "BUNDLE_GEMFILE", "BUNDLE_PATH",
    "CARGO", "CONNECTION_STRING", "DATABASE_URL", "DOCKER_CERT_PATH",
    "DOCKER_HOST", "DOCKER_TLS_VERIFY", "DOTNET_ROOT", "EDITOR",
    "ENCRYPTION_KEY", "FTP_PROXY", "GEM_HOME", "GEM_PATH", "GIT_ASKPASS",
    "GIT_COMMON_DIR", "GIT_EDITOR", "GIT_EXTERNAL_DIFF", "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_PAGER", "GIT_PROXY_COMMAND", "GIT_SEQUENCE_EDITOR",
    "GIT_SSL_NO_VERIFY", "GNUPGHOME", "GNUPG_HOME", "GOCACHE", "GODEBUG",
    "GOENV", "GOMODCACHE", "GOPATH", "GOROOT", "GOSUMDB", "GOTOOLCHAIN",
    "HISTFILE", "INPUTRC", "JAVA_HOME", "JAVA_OPTS", "JDK_HOME", "JRE_HOME",
    "LESSCLOSE", "LESSOPEN", "LOCPATH", "MAKEFLAGS", "MALLOC_TRACE",
    "MANPAGER", "MASTER_KEY", "MFLAGS", "NODE_COMPILE_CACHE",
    "NODE_TLS_REJECT_UNAUTHORIZED", "NODE_V8_COVERAGE",
    "NPM_CONFIG_CACHE", "NPM_CONFIG_PREFIX", "NPM_CONFIG_USERCONFIG",
    "PAGER", "PERLLIB", "PHP_INI_SCAN_DIR", "PHPRC", "PIP_CACHE_DIR",
    "PIP_CONFIG_FILE", "PKG_CONFIG", "PKG_CONFIG_PATH", "PROMPT_COMMAND",
    "PYTHONHTTPSVERIFY", "PYTHONPYCACHEPREFIX", "REDIS_URL", "RSYNC_PROXY",
    "RUSTDOCFLAGS", "RUSTFLAGS", "RUSTUP_HOME", "RUSTUP_TOOLCHAIN",
    "SHELL", "SIGNING_KEY", "SOCKS_PROXY", "SSH_AUTH_SOCK",
    "UV_DEFAULT_INDEX", "UV_EXTRA_INDEX_URL", "UV_FIND_LINKS",
    "UV_INDEX_URL", "UV_TRUSTED_HOST", "VIRTUAL_ENV", "VISUAL",
    "XDG_RUNTIME_DIR",
})
_ENV_PREFIXOS_PROIBIDOS = ("CORECLR_", "DYLD_", "GIT_CONFIG_", "LD_")
_ENV_TRECHOS_PROIBIDOS = (
    "ACCESS_KEY", "APIKEY", "API_KEY", "BEARER", "COOKIE", "CREDENTIAL",
    "MNEMONIC", "PASSCODE", "PASSWORD", "PASSPHRASE", "PASSWD",
    "PRIVATE_KEY", "SECRET", "SESSION", "SSH_KEY", "TOKEN",
)
_MAX_SOURCE_BYTES = 1024 * 1024


class SandboxError(RuntimeError):
    """Falha segura de pré-condição ou execução do sandbox."""


def _run(
    command: list[str], *, timeout: int, stdout=subprocess.DEVNULL
) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            command,
            check=False,
            stdin=subprocess.DEVNULL,
            stdout=stdout,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            shell=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SandboxError("falha ao comunicar com o Docker Engine") from exc



def _validar_config_imagem(env: object, volumes: object) -> None:
    """Recusa ambiente/volume herdados da configuração da imagem.

    ``Config.Volumes`` criaria volume anônimo gravável fora do único
    mount permitido e dos limites de tmpfs. ``Config.Env`` é herdado:
    só os nomes sobrescritos pelas flags são neutros; carregador
    dinâmico, caminho de módulo, proxy, confiança ou nome de segredo
    na imagem recusam, sem ecoar nome nem valor. Variável comum de
    imagem aprovada (``PYTHON_VERSION``, ``GPG_KEY``, ``LANG``) passa.
    """
    if volumes is not None and volumes != {}:
        raise SandboxError("imagem declara volume; único mount é o do runner")
    if env is None:
        return
    if not isinstance(env, list):
        raise SandboxError("resposta inválida ao inspecionar ambiente da imagem")
    vistos: set[str] = set()
    for entrada in env:
        if not isinstance(entrada, str) or "=" not in entrada:
            raise SandboxError("resposta inválida ao inspecionar ambiente da imagem")
        nome = entrada.split("=", 1)[0]
        if not _ENV_NAME.fullmatch(nome) or nome in vistos:
            raise SandboxError("resposta inválida ao inspecionar ambiente da imagem")
        vistos.add(nome)
        maiusculo = nome.upper()
        if (
            maiusculo in _ENV_PROIBIDAS
            or maiusculo.startswith(_ENV_PREFIXOS_PROIBIDOS)
            or any(trecho in maiusculo for trecho in _ENV_TRECHOS_PROIBIDOS)
        ):
            raise SandboxError(
                "imagem declara variável de ambiente proibida no sandbox"
            )


def validar_imagem_local(docker_bin: str, imagem_digest: str) -> str:
    """Confirma o digest no inventário local e retorna o ID imutável.

    O digest pode ser o RepoDigest de imagem vinda de registry ou o ID
    (hash da configuração) de imagem construída localmente, que não tem
    RepoDigests. Nos dois casos a execução usa o ID imutável confirmado,
    com --pull=never: nada é baixado nem resolvido por tag mutável.
    """
    if not _IMAGE_DIGEST.fullmatch(imagem_digest):
        raise SandboxError("imagem deve ser referenciada por repositório@sha256 imutável")
    info = _run([docker_bin, "info", "--format", "{{.ServerVersion}}"], timeout=5)
    if info.returncode != 0:
        raise SandboxError("Docker Engine indisponível")
    digest = imagem_digest.rsplit("@", 1)[1]
    image_id = ""
    for alvo in (imagem_digest, digest):
        # JSON integral do inspect: imagem importada localmente pode não
        # trazer Config/Env/Volumes, e campo ausente no template faria o
        # inspect inteiro falhar; aqui ausente vira None e tipo
        # inesperado recusa fail-closed.
        inspected = _run(
            [docker_bin, "image", "inspect", "--format", "{{json .}}", alvo],
            timeout=5,
            stdout=subprocess.PIPE,
        )
        if inspected.returncode != 0:
            continue
        try:
            dados = json.loads((inspected.stdout or b"").decode())
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SandboxError("resposta inválida ao inspecionar digest local") from exc
        if not isinstance(dados, dict):
            raise SandboxError("resposta inválida ao inspecionar digest local")
        id_local = dados.get("Id")
        digests = dados.get("RepoDigests")
        config = dados.get("Config")
        if config is not None and not isinstance(config, dict):
            raise SandboxError("resposta inválida ao inspecionar digest local")
        env = config.get("Env") if isinstance(config, dict) else None
        volumes = config.get("Volumes") if isinstance(config, dict) else None
        if id_local == digest or (
            isinstance(digests, list) and imagem_digest in digests
        ):
            _validar_config_imagem(env, volumes)
            image_id = id_local if isinstance(id_local, str) else ""
            break
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image_id):
        raise SandboxError("imagem digestada não está disponível localmente")
    return image_id


def flags_isolamento(
    *,
    memoria: str,
    cpus: str,
    pids: int,
    tmpfs_mib: int,
    nofile: int,
    fsize_bytes: int,
) -> list[str]:
    """Perfil restritivo comum aos runners de código e de agente (VTX-147).

    Sem rede, rootfs somente leitura, UID não root, capabilities removidas,
    no-new-privileges, log do daemon desligado, namespaces de IPC/cgroup
    privados, ambiente mínimo sem herança do host, swap desligado
    (memory-swap igual à memória), /dev/shm limitado e healthcheck da
    imagem desligado: só o comando argv do runner executa, nenhum
    comando definido na configuração da imagem roda por fora dele. O
    mount do workspace e o entrypoint são responsabilidade de cada
    runner.
    """
    return [
        "--pull=never",
        "--rm",
        "--no-healthcheck",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges:true",
        "--log-driver=none",
        "--ipc=private",
        "--cgroupns=private",
        "--ulimit",
        f"nofile={nofile}:{nofile}",
        "--ulimit",
        f"fsize={fsize_bytes}:{fsize_bytes}",
        "--ulimit",
        "core=0:0",
        "--env=HOME=/tmp",
        "--env=PATH=/usr/bin:/bin",
        "--env=PYTHONNOUSERSITE=1",
        "--env=PYTHONDONTWRITEBYTECODE=1",
        f"--pids-limit={pids}",
        f"--memory={memoria}",
        f"--memory-swap={memoria}",
        f"--shm-size={tmpfs_mib}m",
        f"--cpus={cpus}",
        "--user=65532:65532",
        "--tmpfs",
        f"/tmp:rw,noexec,nosuid,nodev,size={tmpfs_mib}m,mode=1777",
    ]


def executar_container(
    docker_bin: str, command: list[str], cidfile: Path, *, timeout_s: int
) -> int:
    """Roda o contêiner e garante remoção explícita também no timeout."""
    try:
        result = _run(command, timeout=timeout_s)
        return result.returncode
    finally:
        # --rm cobre a saída normal; a remoção explícita cobre timeout/interrupção.
        try:
            container_id = cidfile.read_text(encoding="ascii").strip()
        except (OSError, UnicodeError):
            container_id = ""
        if _CONTAINER_ID.fullmatch(container_id):
            try:
                subprocess.run(
                    [docker_bin, "rm", "--force", container_id],
                    check=False,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=5,
                    shell=False,
                )
            except (OSError, subprocess.TimeoutExpired):
                # Não mascarar o resultado original; operador deve conferir o daemon.
                pass


def executar(
    codigo: Path,
    imagem_digest: str,
    *,
    docker_bin: str = "docker",
    timeout_s: int = 30,
) -> int:
    """Executa um único arquivo Python; retorna o exit code do processo isolado."""
    if not 1 <= timeout_s <= 30:
        raise SandboxError("timeout deve estar entre 1 e 30 segundos")

    source = Path(codigo)
    if source.is_symlink() or not source.is_file():
        raise SandboxError("código deve ser arquivo regular, não symlink")
    with source.open("rb") as stream:
        payload = stream.read(_MAX_SOURCE_BYTES + 1)
    if not payload or len(payload) > _MAX_SOURCE_BYTES:
        raise SandboxError("código vazio ou acima do limite de 1 MiB")

    image_id = validar_imagem_local(docker_bin, imagem_digest)

    with tempfile.TemporaryDirectory(prefix="vtx-sandbox-") as temporary:
        root = Path(temporary)
        os.chmod(root, 0o700)
        workspace = root / "workspace"
        workspace.mkdir(mode=0o755)
        os.chmod(workspace, 0o755)
        main = workspace / "main.py"
        # Cria um arquivo novo; não copia metadados, links ou diretórios de origem.
        with main.open("xb") as output:
            output.write(payload)
        os.chmod(main, 0o444)
        cidfile = root / "container.id"
        command = [
            docker_bin,
            "run",
            f"--cidfile={cidfile}",
            *flags_isolamento(
                memoria="256m",
                cpus="1",
                pids=64,
                tmpfs_mib=16,
                nofile=64,
                fsize_bytes=16777216,
            ),
            "--mount",
            f"type=bind,src={workspace},dst=/workspace,readonly",
            "--workdir=/workspace",
            "--entrypoint=/usr/bin/python3",
            image_id,
            "/workspace/main.py",
        ]
        return executar_container(docker_bin, command, cidfile, timeout_s=timeout_s)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codigo", type=Path, required=True)
    parser.add_argument(
        "--imagem",
        default=os.environ.get("VTX_SANDBOX_IMAGE", ""),
        help="imagem já local, no formato repositorio@sha256:<64 hex>",
    )
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args(argv)
    try:
        return executar(args.codigo, args.imagem, timeout_s=args.timeout)
    except SandboxError as exc:
        print(f"sandbox: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
