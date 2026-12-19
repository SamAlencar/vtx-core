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
true`. Servidor declarado dentro de arquivo de ajustes de outro cliente
(`.vscode/settings.json`, `.gemini/settings.json`, `.zed/settings.json`,
`.claude/settings.json`, `.amp/settings.json`, `opencode.json`,
`crush.json`/`.crush.json`, `.codex/config.toml`,
`.continue/config.yaml`/`config.json`) também
reprova, sem reprovar o arquivo de ajustes legítimo sem servidor. A
leitura é estrita: chave JSON duplicada, constante não JSON
(`NaN`/`Infinity`), arquivo acima do teto ou link simbólico na superfície
reprovam sem ecoar conteúdo.

Uso: python scripts/validar_mcp.py [--raiz CAMINHO]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

_ILEGIVEL = object()  # sentinela: JSON null também reprova, não é "ausente"

# Superfícies MCP versionadas e o conteúdo exato aprovado para cada uma.
MCP_VAZIO = {"servers": {}}
ARQUIVOS_MCP = (".vscode/mcp.json", "templates/projeto/.vscode/mcp.json")
AMBIENTES_NUVEM = (".cursor/environment.json", "templates/web-next/.cursor/environment.json")

# Nomes de arquivo que ligam servidor MCP num editor/cliente (VS Code,
# Cursor, Claude Code/Desktop, Windsurf, Copilot CLI, Cline, Roo/Kilo).
# Qualquer um deles fora de ARQUIVOS_MCP é superfície não registrada
# (fail-closed), mesmo vazio; exemplo em documentação usa outro nome.
NOMES_MCP = frozenset(
    {
        "mcp.json",
        ".mcp.json",
        "claude_desktop_config.json",
        "mcp_config.json",
        "mcp-config.json",
        "mcp_settings.json",
        "cline_mcp_settings.json",
        "mcp-servers.json",
    }
)
# Diretórios que nunca são superfície versionada do repositório.
IGNORAR = frozenset({".git", "node_modules", "__pycache__", ".venv", "venv"})
TETO_BYTES = 64 * 1024
# Arquivo de ajustes legítimo pode ser maior que a superfície mínima.
TETO_AJUSTES_BYTES = 1024 * 1024
# Diretórios de configuração de cliente: como link, escondem a superfície
# do versionado; dentro de um link genérico, guardam a declaração inline.
_DIRETORIOS_CONFIG = frozenset(
    {".cursor", ".vscode", ".codex", ".gemini", ".zed", ".continue",
     ".claude", ".amp"}
)
_ARQUIVOS_CONFIG = frozenset(
    {"config.toml", "settings.json", "settings.local.json", "config.yaml",
     "config.yml", "config.json", "mcpservers"}
)
# Ajustes na raiz de qualquer pasta: dentro de link genérico também ligam.
_AJUSTES_RAIZ = frozenset({"opencode.json", "opencode.jsonc", "crush.json",
                          ".crush.json"})


def _normalizar(nome: str) -> str:
    # Caixa não distingue superfície e o Windows apaga ponto/espaço final
    # no checkout: "mcp.json." vira "mcp.json" na máquina de quem abre.
    return nome.lower().rstrip(". ")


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


def _link_esconde_superficie(caminho: Path) -> bool:
    """Link de diretório cujo alvo guarda superfície MCP fora da varredura.

    A varredura não desce em link; um diretório ligado que contém, em
    qualquer subpasta, nome MCP, arquivo de ajustes que declara servidor
    (`opencode.json`, `crush.json`, `.continue/config.json` e afins) ou
    `.cursor/environment.json` ligaria servidor ao ser aberto como
    workspace. Link para conteúdo sem superfície MCP é legítimo; alvo
    ilegível, quebrado ou grande demais para conferir reprova
    (fail-closed). Profundidade e total de entradas têm teto para o link
    não virar varredura sem fim; ciclo de links é cortado pelo alvo real.
    """
    pilha = [(caminho, 0)]
    visitados: set[str] = set()
    entradas_vistas = 0
    while pilha:
        diretorio, profundidade = pilha.pop()
        try:
            real = str(diretorio.resolve())
            entradas = list(diretorio.iterdir())
        except (OSError, RuntimeError):
            return True
        if real in visitados:
            continue
        visitados.add(real)
        entradas_vistas += len(entradas)
        if entradas_vistas > 4096:
            return True
        pai = _normalizar(diretorio.name)
        for entrada in entradas:
            nome = _normalizar(entrada.name)
            if nome in NOMES_MCP or nome in _AJUSTES_RAIZ:
                return True
            if nome == "environment.json" and pai == ".cursor":
                return True
            if pai in _DIRETORIOS_CONFIG and nome in _ARQUIVOS_CONFIG:
                return True
            if pai == "mcpservers":
                return True
            try:
                eh_diretorio = entrada.is_dir()
            except OSError:
                return True
            if eh_diretorio and nome not in IGNORAR:
                if profundidade >= 6:
                    return True
                pilha.append((entrada, profundidade + 1))
    return False


def _tipo_ajustes(nome: str, pai: str, avo: str) -> str | None:
    """Cliente cujo arquivo de ajustes pode declarar servidor MCP inline."""
    if nome == "settings.json" and pai in {
        ".vscode", ".gemini", ".zed", ".claude", ".amp"
    }:
        return pai
    if nome == "settings.local.json" and pai == ".claude":
        return pai
    if nome in {"opencode.json", "opencode.jsonc"}:
        return "opencode"
    if nome in {"crush.json", ".crush.json"}:
        return "crush"
    if nome == "config.toml" and pai == ".codex":
        return "codex"
    if nome in {"config.yaml", "config.yml"} and pai == ".continue":
        return "continue"
    if nome == "config.json" and pai == ".continue":
        return "continue-json"
    return None


def _descobrir(raiz: Path) -> tuple[list[str], list[str], list[tuple[str, str]]]:
    """Superfícies MCP/ambiente/ajustes na árvore, fora das aprovadas."""
    mcp_extra: list[str] = []
    ambientes_extra: list[str] = []
    ajustes: list[tuple[str, str]] = []
    for diretorio, subdiretorios, arquivos in os.walk(raiz):
        base = Path(diretorio)
        subdiretorios[:] = [nome for nome in subdiretorios if nome not in IGNORAR]
        for nome in list(subdiretorios):
            caminho = base / nome
            relativo = caminho.relative_to(raiz).as_posix()
            normalizado = _normalizar(nome)
            # Diretório com nome de superfície: malformado, mas o nome
            # ocupado é a superfície que o editor procuraria.
            if normalizado in NOMES_MCP:
                mcp_extra.append(relativo + "/")
            elif (
                normalizado == "environment.json"
                and _normalizar(base.name) == ".cursor"
            ):
                if relativo not in AMBIENTES_NUVEM:
                    ambientes_extra.append(relativo)
            # Diretório como link: a varredura não desce nele e o editor
            # leria conteúdo fora do versionado ao abrir o alvo.
            if caminho.is_symlink() and (
                normalizado in _DIRETORIOS_CONFIG
                or (
                    normalizado == "mcpservers"
                    and _normalizar(base.name) == ".continue"
                )
                or _link_esconde_superficie(caminho)
            ):
                mcp_extra.append(relativo + "/")
        for nome in arquivos:
            caminho = base / nome
            relativo = caminho.relative_to(raiz).as_posix()
            normalizado = _normalizar(nome)
            pai = _normalizar(base.name)
            avo = _normalizar(base.parent.name) if base.parent != raiz.parent else ""
            if normalizado in NOMES_MCP:
                if relativo not in ARQUIVOS_MCP:
                    mcp_extra.append(relativo)
            elif normalizado == "environment.json" and pai == ".cursor":
                if relativo not in AMBIENTES_NUVEM:
                    ambientes_extra.append(relativo)
            elif pai == "mcpservers" and avo == ".continue":
                # Continue: cada arquivo em .continue/mcpServers declara
                # um servidor; existência já é superfície não registrada.
                mcp_extra.append(relativo)
            else:
                tipo = _tipo_ajustes(normalizado, pai, avo)
                if tipo is not None:
                    ajustes.append((relativo, tipo))
    return sorted(set(mcp_extra)), sorted(set(ambientes_extra)), sorted(ajustes)


def _objeto_nao_vazio(valor) -> bool:
    return isinstance(valor, dict) and bool(valor)


def _declara_servidor_json(tipo: str, dados) -> bool:
    if not isinstance(dados, dict):
        return False
    if tipo == ".vscode":
        mcp = dados.get("mcp")
        return _objeto_nao_vazio(dados.get("mcp.servers")) or (
            isinstance(mcp, dict) and _objeto_nao_vazio(mcp.get("servers"))
        )
    if tipo in {".gemini", ".claude"}:
        return _objeto_nao_vazio(dados.get("mcpServers"))
    if tipo == "continue-json":
        servidores = dados.get("mcpServers")
        return _objeto_nao_vazio(servidores) or (
            isinstance(servidores, list) and bool(servidores)
        )
    if tipo == ".amp":
        return _objeto_nao_vazio(dados.get("amp.mcpServers"))
    if tipo == ".zed":
        return _objeto_nao_vazio(dados.get("context_servers"))
    if tipo in {"opencode", "crush"}:
        return _objeto_nao_vazio(dados.get("mcp"))
    return False


# Reserva para JSONC (comentário/vírgula final) e chave duplicada, em que a
# leitura estrita falha mas o editor aceita: só a declaração não vazia
# reprova, ajuste legítimo com comentário continua passando.
# Espaço ou comentário JSONC entre chave, dois-pontos e objeto não muda
# a declaração para o editor: "mcpServers": /* nota */ {"x": ...}.
_SEP = r"(?:\s|//[^\n]*|/\*(?:.|\n)*?\*/)*"
_PADROES_JSONC = {
    ".vscode": (rf'"mcp\.servers"{_SEP}:{_SEP}\{{{_SEP}"',),
    ".gemini": (rf'"mcpServers"{_SEP}:{_SEP}\{{{_SEP}"',),
    ".claude": (rf'"mcpServers"{_SEP}:{_SEP}\{{{_SEP}"',),
    ".amp": (rf'"amp\.mcpServers"{_SEP}:{_SEP}\{{{_SEP}"',),
    ".zed": (rf'"context_servers"{_SEP}:{_SEP}\{{{_SEP}"',),
    "opencode": (rf'"mcp"{_SEP}:{_SEP}\{{{_SEP}"',),
    "crush": (rf'"mcp"{_SEP}:{_SEP}\{{{_SEP}"',),
    "continue-json": (rf'"mcpServers"{_SEP}:{_SEP}(?:\{{{_SEP}"|\[{_SEP}[{{"])',),
}


def _declara_servidor(raiz: Path, relativo: str, tipo: str) -> bool | None:
    """True declara servidor, False não declara, None não deu para conferir."""
    caminho = raiz / relativo
    if caminho.is_symlink() or not caminho.is_file():
        return None
    try:
        bruto = caminho.read_bytes()
    except OSError:
        return None
    if len(bruto) > TETO_AJUSTES_BYTES:
        return None
    texto = bruto.decode("utf-8", errors="replace")
    if tipo == "codex":
        # Chave TOML pode vir entre aspas e com espaços ao redor do ponto:
        # [ "mcp_servers" . x ] e 'mcp_servers'.x.command declaram igual.
        chave = r"""["']?mcp_servers["']?"""
        if re.search(rf"(?m)^\s*\[\s*{chave}\s*(?:\.|\])", texto):
            return True
        return bool(
            re.search(
                rf"(?m)^\s*{chave}\s*(?:\.|=\s*\{{\s*[^}}\s])", texto
            )
        )
    if tipo == "continue":
        linhas = texto.splitlines()
        for indice, linha in enumerate(linhas):
            achado = re.match(
                r"""(\s*)["']?mcpServers["']?\s*:\s*(\S.*)?$""", linha
            )
            if not achado:
                continue
            valor = (achado.group(2) or "").strip()
            if valor:
                return valor not in {"[]", "{}"}
            for seguinte in linhas[indice + 1 :]:
                if not seguinte.strip() or seguinte.lstrip().startswith("#"):
                    continue
                indentacao = len(seguinte) - len(seguinte.lstrip())
                return indentacao > len(achado.group(1)) or (
                    seguinte.lstrip().startswith("- ")
                )
            return False
        return False
    try:
        dados = json.loads(
            texto,
            object_pairs_hook=_sem_duplicadas,
            parse_constant=_constante_invalida,
        )
    except (json.JSONDecodeError, ValueError, RecursionError):
        # Chave com escape unicode ("mcp\u0053ervers") é a mesma chave
        # para o editor; normalizar antes da reserva por padrão.
        texto = re.sub(
            r"\\u([0-9a-fA-F]{4})",
            lambda m: chr(int(m.group(1), 16)),
            texto,
        )
        if any(re.search(padrao, texto) for padrao in _PADROES_JSONC[tipo]):
            return True
        if tipo == ".vscode":
            # "servers" só conta dentro do objeto "mcp" que o precede.
            mcp = re.search(rf'"mcp"{_SEP}:{_SEP}\{{', texto)
            return bool(
                mcp
                and re.search(
                    rf'"servers"{_SEP}:{_SEP}\{{{_SEP}"', texto[mcp.end() :]
                )
            )
        return False
    return _declara_servidor_json(tipo, dados)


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
    mcp_extra, ambientes_extra, ajustes = _descobrir(raiz)
    for relativo in mcp_extra:
        problemas.append(
            f"{relativo}: superfície MCP não registrada; só as aprovadas "
            f"{list(ARQUIVOS_MCP)} existem enquanto o MCP estiver vazio "
            "(A2-2026-002) — superfície nova exige A2 do Samuel e registro "
            "neste validador e no mapa do VS Code no mesmo PR"
        )
    for relativo, tipo in ajustes:
        declara = _declara_servidor(raiz, relativo, tipo)
        if declara:
            problemas.append(
                f"{relativo}: servidor MCP declarado em arquivo de ajustes "
                "fora das superfícies aprovadas (A2-2026-002); adoção exige "
                "A2 do Samuel e registro de pin, riscos e remoção no mesmo PR"
            )
        elif declara is None:
            problemas.append(
                f"{relativo}: arquivo de ajustes que pode declarar servidor "
                "MCP não pôde ser conferido (link, ilegível ou acima do "
                "teto); restaure arquivo regular conferível (A2-2026-002)"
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
