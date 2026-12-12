"""Hook preToolUse (VTX-241): nega ferramenta que toque segredo ou force a main.

Espelha os guardrails já adotados em `.cursor/cli.json` (deny de leitura/escrita
de `.env`, chaves e credenciais; deny de push forçado, push direto em `main` e
comandos destrutivos). Payload ilegível resulta em allow (fail open), registrado
no mapa. Hook nunca aprova merge, deploy ou gasto — só nega o que já é proibido.
"""

from __future__ import annotations

import json
import re
import sys

PADROES_SEGREDO = (
    r"(^|[/\s\"'])\.env(?!\.example($|[\s\"']))(\.[\w-]+)?($|[\s\"'])",
    r"\.env\.[\w-]+\.local($|[\s\"'])",
    r"\.(pem|key|p12|pfx)($|[\s\"'])",
    r"id_(rsa|ed25519)",
    r"\.ssh/",
    r"\.aws/",
    r"\.config/gh/",
    r"\.docker/config\.json",
    r"\.(npmrc|netrc)($|[\s\"'])",
)
PADROES_GIT = (
    r"git\s+push\b.*(--force\b|--force-with-lease\b|\s-f\b)",
    r"git\s+push\b[^;&|]*\s\+[\w./:-]+",
    r"git\s+push\b[^;&|]*(--delete\b|\s:[\w./-]+)",
    r"git\s+push\b[^;&|]*[\s:](refs/heads/main|main)\s*($|[;&|])",
    r"git\s+reset\s+--hard\b",
    r"git\s+clean\b",
    r"git\s+commit\b[^;&|]*--no-verify\b",
    r"git\s+filter-branch\b",
    r"gh\s+secret\b",
    r"gh\s+auth\s+token\b",
    r"gh\s+repo\s+delete\b",
    r"(?m)(^|[;&|(`]|\$\()\s*(\S*/)?sudo\b",
    r"(?m)(^|[;&|(`]|\$\()\s*(\S*/)?rm\b[^;&|\n]*(\s-[a-zA-Z]*[rR][a-zA-Z]*\b|\s--recursive\b)",
    r"\bfind\b[^;&|]*-delete\b",
)


def _valores(obj) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        saida = []
        for valor in obj.values():
            saida.extend(_valores(valor))
        return saida
    if isinstance(obj, (list, tuple)):
        saida = []
        for valor in obj:
            saida.extend(_valores(valor))
        return saida
    return []


def _texto(payload: dict) -> str:
    bruto = payload.get("toolArgs")
    if bruto is None:
        bruto = payload.get("tool_input")
    if isinstance(bruto, str):
        try:
            bruto = json.loads(bruto)
        except (json.JSONDecodeError, ValueError):
            return bruto
    return "\n".join(_valores(bruto or {}))


def decidir(payload: dict) -> dict:
    texto = _texto(payload)
    for padrao in PADROES_SEGREDO:
        if re.search(padrao, texto):
            return {
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    "VTX-241: segredo/credencial fora do alcance do agente "
                    "(guardrail de .cursor/cli.json). Peça ao Samuel se precisar."
                ),
            }
    for padrao in PADROES_GIT:
        if re.search(padrao, texto):
            return {
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    "VTX-241: comando destrutivo, push forçado, push direto em "
                    "main ou acesso a segredo do GitHub são proibidos; merge só "
                    "pela porta oficial."
                ),
            }
    return {"permissionDecision": "allow"}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            payload = {}
    except (json.JSONDecodeError, ValueError):
        payload = {}
    print(json.dumps(decidir(payload), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
