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


def executar(
    codigo: Path,
    imagem_digest: str,
    *,
    docker_bin: str = "docker",
    timeout_s: int = 30,
) -> int:
    """Executa um único arquivo Python; retorna o exit code do processo isolado."""
    if not _IMAGE_DIGEST.fullmatch(imagem_digest):
        raise SandboxError("imagem deve ser referenciada por repositório@sha256 imutável")
    if not 1 <= timeout_s <= 30:
        raise SandboxError("timeout deve estar entre 1 e 30 segundos")

    source = Path(codigo)
    if source.is_symlink() or not source.is_file():
        raise SandboxError("código deve ser arquivo regular, não symlink")
    with source.open("rb") as stream:
        payload = stream.read(_MAX_SOURCE_BYTES + 1)
    if not payload or len(payload) > _MAX_SOURCE_BYTES:
        raise SandboxError("código vazio ou acima do limite de 1 MiB")

    info = _run([docker_bin, "info", "--format", "{{.ServerVersion}}"], timeout=5)
    if info.returncode != 0:
        raise SandboxError("Docker Engine indisponível")

    inspected = _run(
        [
            docker_bin,
            "image",
            "inspect",
            "--format",
            "{{json .RepoDigests}}",
            imagem_digest,
        ],
        timeout=5,
        stdout=subprocess.PIPE,
    )
    if inspected.returncode != 0:
        raise SandboxError("imagem digestada não está disponível localmente")
    try:
        digests = json.loads(inspected.stdout or "[]")
    except (TypeError, json.JSONDecodeError) as exc:
        raise SandboxError("resposta inválida ao inspecionar digest local") from exc
    if not isinstance(digests, list) or imagem_digest not in digests:
        raise SandboxError("digest exato não consta na imagem local")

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
            "--pull=never",
            "--rm",
            f"--cidfile={cidfile}",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--pids-limit=64",
            "--memory=256m",
            "--cpus=1",
            "--user=65532:65532",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,nodev,size=16m",
            "--mount",
            f"type=bind,src={workspace},dst=/workspace,readonly",
            "--workdir=/workspace",
            "--entrypoint=/usr/bin/python3",
            imagem_digest,
            "/workspace/main.py",
        ]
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
