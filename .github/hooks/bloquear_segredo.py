"""Hook preToolUse (VTX-241): nega ferramenta que toque segredo ou force a main.

Espelha os guardrails já adotados em `.cursor/cli.json` (deny de leitura/escrita
de `.env`, chaves e credenciais; deny de push forçado e push direto em `main`).
Falha fechado só nesses casos; qualquer outra chamada é permitida. Hook nunca
aprova merge, deploy ou gasto — só nega o que já é proibido.
"""

from __future__ import annotations

import json
import re
import sys

PADROES_SEGREDO = (
    r"(^|[/\s\"'])\.env(\.[\w-]+)?($|[\s\"'])",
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
    r"git\s+push\b.*\b(main|HEAD:main)\b",
    r"git\s+reset\s+--hard\b",
    r"gh\s+secret\b",
    r"gh\s+auth\s+token\b",
)


def decidir(payload: dict) -> dict:
    texto = json.dumps(payload.get("toolArgs") or payload.get("tool_input") or {})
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
                    "VTX-241: push forçado, push direto em main ou acesso a "
                    "segredo do GitHub são proibidos; merge só pela porta oficial."
                ),
            }
    return {"permissionDecision": "allow"}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        payload = {}
    print(json.dumps(decidir(payload), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
