#!/usr/bin/env python3
"""Confere retrospectivas de entrega (VTX-205): no máximo 3 ajustes na base, cada um tarefa VTX ou PR.

Uso: python scripts/verificar_retrospectiva.py [arquivo.md ...]
Sem argumentos, confere projects/*/docs/retrospectivas/*.md. Dentro do vtx-core, os ids
VTX citados precisam existir em backlog/projeto.yaml; fora dele (repositório de cliente),
basta o formato. Sai com código 1 e uma linha por erro.
"""
from __future__ import annotations

import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backlog_lib import carregar

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MAX_AJUSTES = 3
SECAO = "Ajustes na base"
COLUNA = "Tarefa ou PR"
RE_VTX = re.compile(r"\bVTX-\d{3}\b")
RE_PR = re.compile(r"(?:^|[\s(\[])#\d+\b|https://github\.com/[\w.-]+/[\w.-]+/pull/\d+")
RE_NENHUM = re.compile(r"^\s*Nenhum ajuste:\s*\S", re.MULTILINE)


def _secao(texto: str) -> str | None:
    linhas = texto.splitlines()
    for i, linha in enumerate(linhas):
        if linha.startswith("## ") and SECAO in linha:
            fim = next((j for j in range(i + 1, len(linhas)) if linhas[j].startswith("## ")), len(linhas))
            return "\n".join(linhas[i + 1 : fim])
    return None


def _celulas(linha: str) -> list[str]:
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def ajustes(texto: str) -> list[dict[str, str]]:
    """Linhas da tabela de ajustes como dicionários {coluna: valor}."""
    corpo = _secao(texto)
    if corpo is None:
        return []
    linhas = [linha for linha in corpo.splitlines() if linha.strip().startswith("|")]
    if len(linhas) < 2:
        return []
    cabecalho = _celulas(linhas[0])
    saida = []
    for linha in linhas[1:]:
        celulas = _celulas(linha)
        if all(set(c) <= set("-: ") for c in celulas):
            continue  # separador
        saida.append(dict(zip(cabecalho, celulas, strict=False)))
    return saida


def verificar_texto(texto: str, ids_backlog: set[str] | None) -> list[str]:
    corpo = _secao(texto)
    if corpo is None:
        return [f"falta a seção '## ... {SECAO} (máximo {MAX_AJUSTES})'"]
    itens = ajustes(texto)
    erros = []
    if not itens and not RE_NENHUM.search(corpo):
        erros.append("tabela de ajustes vazia: preencha até 3 ou escreva 'Nenhum ajuste: <motivo>'")
    if len(itens) > MAX_AJUSTES:
        erros.append(f"{len(itens)} ajustes: no máximo 3 por retrospectiva")
    for n, item in enumerate(itens, 1):
        ref = item.get(COLUNA, "")
        ids = RE_VTX.findall(ref)
        if not ids and not RE_PR.search(ref):
            erros.append(f"ajuste {n}: coluna '{COLUNA}' precisa citar tarefa VTX ou PR (#n ou link)")
        if ids_backlog is not None:
            for tid in ids:
                if tid not in ids_backlog:
                    erros.append(f"ajuste {n}: {tid} não existe em backlog/projeto.yaml")
    return erros


def _ids_backlog(raiz: str) -> set[str] | None:
    dir_backlog = os.path.join(raiz, "backlog")
    if not os.path.exists(os.path.join(dir_backlog, "projeto.yaml")):
        return None
    projeto, _ = carregar(dir_backlog)
    return {str(t["id"]) for t in projeto.get("tarefas", [])}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    arquivos = argv or sorted(glob.glob(os.path.join(RAIZ, "projects", "*", "docs", "retrospectivas", "*.md")))
    ids = _ids_backlog(RAIZ)
    erros = []
    for caminho in arquivos:
        with open(caminho, encoding="utf-8") as fh:
            texto = fh.read()
        rel = os.path.relpath(caminho, RAIZ).replace("\\", "/")
        erros += [f"{rel}: {e}" for e in verificar_texto(texto, ids)]
    if erros:
        print("\n".join(erros))
        return 1
    print(f"Retrospectivas ok ({len(arquivos)} arquivo(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
