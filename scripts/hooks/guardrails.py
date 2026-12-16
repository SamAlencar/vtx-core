#!/usr/bin/env python3
"""Guardrails locais do Cursor (VTX-139); não substituem sandbox ou revisão."""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ENV_ALLOWLIST = {".env.example", ".env.sample", ".env.template", ".env.test.example"}
SENSITIVE_NAMES = {"id_rsa", "id_ed25519", "id_ecdsa", "credentials.json", "service-account.json", "secrets.json", "credentials", ".envrc", ".npmrc", ".pypirc", ".netrc"}
SECRET_VALUE = re.compile(
    r"""(?ix)(?:api[_-]?key|access[_-]?key|client[_-]?secret|password|passwd|secret|token)\s*=\s*["']?[^\s"'$]{8,}|\bBearer\s+[A-Za-z0-9._~+/=-]{16,}|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{20,}\b|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"""
)
NO_VERIFY = re.compile(r"(?<![\w-])--no-verify(?![\w-])")
FORCE_PUSH = re.compile(
    r"""(?ix)\bgit(?:(?:\s+(?:-C|-c|--git-dir|--work-tree)\s+\S+)|(?:\s+-[^\s]+))*\s+push\b[^;&|\n]*(?:--force(?:-with-lease)?\b|--mirror\b|(?<!\S)-f(?!\S)|(?<!\S)\+[^\s]+)"""
)
COMMAND_BOUNDARY = {";", "&&", "||", "|", "|&", "(", "{", "\n"}


def _json_input() -> dict[str, Any]:
    value = json.load(sys.stdin)
    if not isinstance(value, dict):
        raise ValueError("entrada do hook deve ser um objeto JSON")
    return value


def _reply(permission: str, message: str) -> int:
    print(json.dumps({"permission": permission, "user_message": message}, ensure_ascii=False))
    return 2 if permission == "deny" else 0


def _repo_root(cwd: str | None) -> Path | None:
    start = Path(cwd or os.getcwd()).resolve()
    try:
        result = subprocess.run(
            ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
            check=True, capture_output=True, text=True, timeout=2,
        )
        return Path(result.stdout.strip()).resolve()
    except (OSError, subprocess.SubprocessError):
        for candidate in (start, *start.parents):
            if (candidate / ".git").exists():
                return candidate.resolve()
    return None


def _is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (OSError, ValueError):
        return False


PREFIX_COMMANDS = {"sudo", "env", "command", "xargs", "nice", "time"}


def _rm_rf_targets(command: str, cwd: Path) -> list[Path] | None:
    """Alvos de rm recursivo/forçado; None indica remoção ambígua."""
    try:
        tokens = shlex.split(command, posix=True)
    except ValueError:
        return None
    targets: list[Path] = []
    for index, token in enumerate(tokens):
        if token != "rm":
            continue
        previous = tokens[index - 1] if index else None
        assignment = bool(previous and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", previous))
        if index and previous not in COMMAND_BOUNDARY and previous not in PREFIX_COMMANDS and not assignment:
            continue
        flags: set[str] = set()
        args: list[str] = []
        literal = False
        for item in tokens[index + 1:]:
            if item in COMMAND_BOUNDARY:
                break
            if item == "--" and not literal:
                literal = True
                continue
            if not literal and item.startswith("-") and item != "-":
                flags.update(item[1:])
                if item.startswith("--"):
                    flags.add(item)
            else:
                args.append(item)
        if ("r" in flags or "R" in flags or "--recursive" in flags) and ("f" in flags or "--force" in flags):
            if not args:
                return None
            for raw in args:
                target = Path(raw)
                targets.append((cwd / target).resolve() if not target.is_absolute() else target.resolve())
    return targets


def inspect_shell(command: str, cwd: str | None) -> str | None:
    if NO_VERIFY.search(command):
        return "Uso de --no-verify é proibido."
    if FORCE_PUSH.search(command):
        return "Push forçado (incluindo --force-with-lease e refspec +) é proibido."
    if SECRET_VALUE.search(command):
        return "Possível segredo literal em argumento de shell; use o gerenciador de segredos."
    working = Path(cwd or os.getcwd()).resolve()
    targets = _rm_rf_targets(command, working)
    if targets is None:
        return "Comando rm recursivo/forçado ambíguo; revise e execute manualmente."
    root = _repo_root(cwd)
    if targets and root is None:
        return "Não foi possível identificar a raiz Git; rm -rf não será autorizado."
    if root is not None and any(
        not _is_inside(target, root) or target == root or _is_inside(target, root / ".git")
        for target in targets
    ):
        return "rm -rf fora da raiz do repositório, da própria raiz ou do .git é proibido."
    return None


def _sensitive_path(raw: str) -> bool:
    path = Path(raw.replace("\\", "/"))
    name = path.name.lower()
    if name in ENV_ALLOWLIST:
        return False
    if name == ".env" or name.startswith(".env.") or name.endswith(".env"):
        return True
    if name in SENSITIVE_NAMES or path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".keystore"}:
        return True
    return False


def _format_file(raw_path: str, cwd: str | None) -> int:
    if not raw_path:
        return 0
    root = _repo_root(cwd)
    if root is None:
        return 0
    candidate = Path(raw_path)
    if not candidate.is_absolute():
        candidate = Path(cwd or os.getcwd()) / candidate
    if candidate.is_symlink():
        return 0
    candidate = candidate.resolve()
    if not _is_inside(candidate, root) or not candidate.is_file():
        return 0
    suffix = candidate.suffix.lower()
    if suffix == ".py":
        formatter = shutil.which("ruff")
        argv = [formatter, "format", str(candidate)] if formatter else None
    elif suffix in {".js", ".jsx", ".ts", ".tsx", ".json", ".md", ".yaml", ".yml", ".css", ".scss"}:
        formatter = shutil.which("prettier")
        if formatter is None:
            local = root / "node_modules" / ".bin" / ("prettier.cmd" if os.name == "nt" else "prettier")
            formatter = str(local) if local.is_file() else None
        argv = [formatter, "--write", str(candidate)] if formatter else None
    else:
        return 0
    if argv is None:
        print("VTX hooks: formatador local indisponível; arquivo não alterado.", file=sys.stderr)
        return 0
    try:
        result = subprocess.run(argv, cwd=root, capture_output=True, text=True, timeout=20, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"VTX hooks: formatador não executado: {exc}", file=sys.stderr)
        return 1
    if result.returncode:
        print(result.stderr[-2000:], file=sys.stderr)
    return result.returncode


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1 or args[0] not in {"before-shell", "before-read", "after-edit"}:
        print("uso: guardrails.py {before-shell|before-read|after-edit}", file=sys.stderr)
        return 2
    try:
        payload = _json_input()
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"entrada inválida do hook: {exc}", file=sys.stderr)
        return 2 if args[0] != "after-edit" else 0
    if args[0] == "before-shell":
        command = payload.get("command")
        if not isinstance(command, str):
            return _reply("deny", "Payload sem comando de shell válido.")
        reason = inspect_shell(command, payload.get("cwd"))
        return _reply("deny", reason) if reason else _reply("allow", "Comando liberado pelas verificações locais.")
    if args[0] == "before-read":
        file_path = payload.get("file_path")
        if not isinstance(file_path, str):
            return _reply("deny", "Payload sem caminho de arquivo válido.")
        if _sensitive_path(file_path):
            return _reply("deny", "Leitura de arquivo de ambiente ou chave privada bloqueada.")
        return _reply("allow", "Leitura liberada.")
    file_path = payload.get("file_path")
    return _format_file(file_path, payload.get("cwd")) if isinstance(file_path, str) else 0


if __name__ == "__main__":
    raise SystemExit(main())
