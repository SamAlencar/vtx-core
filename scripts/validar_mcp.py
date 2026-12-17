#!/usr/bin/env python3
"""VTX-282: valida o estado aprovado do MCP — vazio, sem servidor adotado.

Decisão registrada de Samuel (A2-2026-002, 2026-12-14): "MCP permanece
vazio". Nenhum servidor MCP está adotado no vtx-core nem no template de
projeto, e o ambiente de nuvem do Cursor desliga todos os servidores
(`disableAllMcpServers: true`). Este validador falha fechado se qualquer
superfície versionada divergir desse estado: adotar um servidor exige
decisão A2 do Samuel e, no mesmo PR, atualizar este validador, o registro
de pin/riscos/remoção em `knowledge/templates/vscode/README.md` e os
testes de contrato. Credencial nova também é A2 e nunca entra versionada.

Uso: python scripts/validar_mcp.py [--raiz CAMINHO]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

_ILEGIVEL = object()  # sentinela: JSON null também reprova, não é "ausente"

# Superfícies MCP versionadas e o conteúdo exato aprovado para cada uma.
MCP_VAZIO = {"servers": {}}
ARQUIVOS_MCP = (".vscode/mcp.json", "templates/projeto/.vscode/mcp.json")
AMBIENTES_NUVEM = (".cursor/environment.json", "templates/web-next/.cursor/environment.json")


def _ler_json(caminho: Path, problemas: list[str]):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        problemas.append(f"{caminho}: arquivo ausente; restaure o MCP vazio aprovado")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as erro:
        problemas.append(f"{caminho}: JSON ilegível ({erro}); corrija para o MCP vazio aprovado")
    return _ILEGIVEL


def validar(raiz: Path) -> list[str]:
    """Retorna os problemas encontrados; lista vazia significa MCP vazio íntegro."""
    problemas: list[str] = []
    for relativo in ARQUIVOS_MCP:
        dados = _ler_json(raiz / relativo, problemas)
        if dados is _ILEGIVEL:
            continue
        if dados != MCP_VAZIO:
            problemas.append(
                f"{relativo}: esperado exatamente {{\"servers\": {{}}}} (MCP vazio, "
                "A2-2026-002); servidor adotado exige A2 do Samuel e registro de "
                "pin, riscos e remoção no mesmo PR"
            )
    for relativo in AMBIENTES_NUVEM:
        dados = _ler_json(raiz / relativo, problemas)
        if dados is _ILEGIVEL:
            continue
        if not isinstance(dados, dict) or dados.get("disableAllMcpServers") is not True:
            problemas.append(
                f"{relativo}: disableAllMcpServers deve ser true enquanto o MCP "
                "estiver vazio (A2-2026-002)"
            )
    return problemas


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", type=Path, default=RAIZ, help="raiz do repositório")
    args = parser.parse_args()
    problemas = validar(args.raiz)
    for problema in problemas:
        print(problema)
    if problemas:
        return 1
    print("MCP vazio íntegro: nenhum servidor adotado (A2-2026-002).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
