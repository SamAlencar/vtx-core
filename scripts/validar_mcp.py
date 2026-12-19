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

Além das superfícies aprovadas, a árvore inteira é varrida: um arquivo de
configuração MCP novo fora da lista aprovada (por exemplo
`.cursor/mcp.json` do Cursor ou `.mcp.json` na raiz) reprova mesmo vazio,
porque superfície não registrada é adoção sem portão; e todo
`.cursor/environment.json` novo precisa manter `disableAllMcpServers:
true`. A leitura é estrita: chave JSON duplicada, constante não JSON
(`NaN`/`Infinity`), arquivo acima do teto ou link simbólico na superfície
reprovam sem ecoar conteúdo.

Uso: python scripts/validar_mcp.py [--raiz CAMINHO]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

_ILEGIVEL = object()  # sentinela: JSON null também reprova, não é "ausente"

# Superfícies MCP versionadas e o conteúdo exato aprovado para cada uma.
MCP_VAZIO = {"servers": {}}
ARQUIVOS_MCP = (".vscode/mcp.json", "templates/projeto/.vscode/mcp.json")
AMBIENTES_NUVEM = (".cursor/environment.json", "templates/web-next/.cursor/environment.json")

# Nomes de arquivo que ligam servidor MCP num editor/cliente. Qualquer um
# deles fora de ARQUIVOS_MCP é superfície não registrada (fail-closed).
NOMES_MCP = frozenset({"mcp.json", ".mcp.json", "claude_desktop_config.json"})
# Diretórios que nunca são superfície versionada do repositório.
IGNORAR = frozenset({".git", "node_modules", "__pycache__", ".venv", "venv"})
TETO_BYTES = 64 * 1024


def _sem_duplicadas(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("chave JSON duplicada")
        objeto[chave] = valor
    return objeto


def _constante_invalida(_nome):
    raise ValueError("constante não JSON")


def _ler_json(raiz: Path, relativo: str, problemas: list[str]):
    caminho = raiz / relativo
    # Link simbólico na superfície ou num diretório dela: o conteúdo lido
    # não é o arquivo versionado aprovado, mesmo apontando para dentro.
    parcial = raiz
    for parte in Path(relativo).parts:
        parcial = parcial / parte
        if parcial.is_symlink():
            problemas.append(
                f"{relativo}: link simbólico não é a superfície aprovada; "
                "restaure o arquivo versionado do MCP vazio (A2-2026-002)"
            )
            return _ILEGIVEL
    if not caminho.exists():
        problemas.append(f"{relativo}: arquivo ausente; restaure o MCP vazio aprovado")
        return _ILEGIVEL
    if not caminho.is_file():
        problemas.append(f"{relativo}: não é arquivo regular; restaure o MCP vazio aprovado")
        return _ILEGIVEL
    try:
        bruto = caminho.read_bytes()
    except OSError:
        problemas.append(f"{relativo}: arquivo ilegível; corrija para o MCP vazio aprovado")
        return _ILEGIVEL
    if len(bruto) > TETO_BYTES:
        problemas.append(
            f"{relativo}: acima do teto de {TETO_BYTES} bytes; "
            "superfície aprovada é mínima (A2-2026-002)"
        )
        return _ILEGIVEL
    try:
        return json.loads(
            bruto.decode("utf-8"),
            object_pairs_hook=_sem_duplicadas,
            parse_constant=_constante_invalida,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, RecursionError):
        problemas.append(
            f"{relativo}: JSON ilegível ou não estrito (chave duplicada, "
            "constante não JSON ou sintaxe inválida); corrija para o MCP "
            "vazio aprovado"
        )
    return _ILEGIVEL


def _descobrir(raiz: Path) -> tuple[list[str], list[str]]:
    """Superfícies MCP/ambiente encontradas na árvore, fora das aprovadas."""
    mcp_extra: list[str] = []
    ambientes_extra: list[str] = []
    for diretorio, subdiretorios, arquivos in os.walk(raiz):
        base = Path(diretorio)
        subdiretorios[:] = [nome for nome in subdiretorios if nome not in IGNORAR]
        for nome in list(subdiretorios):
            # Diretório de configuração como link: a varredura não desce
            # nele e o editor leria conteúdo fora do versionado.
            if nome.lower() in {".cursor", ".vscode"} and (base / nome).is_symlink():
                mcp_extra.append((base / nome).relative_to(raiz).as_posix() + "/")
        for nome in arquivos:
            relativo = (base / nome).relative_to(raiz).as_posix()
            if nome.lower() in NOMES_MCP:
                if relativo not in ARQUIVOS_MCP:
                    mcp_extra.append(relativo)
            elif nome.lower() == "environment.json" and base.name.lower() == ".cursor":
                if relativo not in AMBIENTES_NUVEM:
                    ambientes_extra.append(relativo)
    return sorted(mcp_extra), sorted(ambientes_extra)


def validar(raiz: Path) -> list[str]:
    """Retorna os problemas encontrados; lista vazia significa MCP vazio íntegro."""
    problemas: list[str] = []
    for relativo in ARQUIVOS_MCP:
        dados = _ler_json(raiz, relativo, problemas)
        if dados is _ILEGIVEL:
            continue
        if dados != MCP_VAZIO:
            problemas.append(
                f"{relativo}: esperado exatamente {{\"servers\": {{}}}} (MCP vazio, "
                "A2-2026-002); servidor adotado exige A2 do Samuel e registro de "
                "pin, riscos e remoção no mesmo PR"
            )
    mcp_extra, ambientes_extra = _descobrir(raiz)
    for relativo in mcp_extra:
        problemas.append(
            f"{relativo}: superfície MCP não registrada; só as aprovadas "
            f"{list(ARQUIVOS_MCP)} existem enquanto o MCP estiver vazio "
            "(A2-2026-002) — superfície nova exige A2 do Samuel e registro "
            "neste validador e no mapa do VS Code no mesmo PR"
        )
    for relativo in AMBIENTES_NUVEM + tuple(ambientes_extra):
        dados = _ler_json(raiz, relativo, problemas)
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
