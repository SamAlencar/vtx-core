#!/usr/bin/env python3
"""Confere links relativos, âncoras Markdown e confinamento à raiz do repositório."""
from __future__ import annotations

import os
import re
import string
import sys
from urllib.parse import unquote, urlsplit

RE_LINK = re.compile(r"!??\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\)")
RE_HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$")
RE_HTML_ID = re.compile(r"""<a\b[^>]*\bid\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
PONTUACAO_SLUG = str.maketrans("", "", string.punctuation.replace("-", "").replace("_", ""))


def _eh_externo(url: str) -> bool:
    return url.lower().startswith(("//", "http://", "https://", "mailto:", "tel:", "data:"))


def _ancoras_markdown(caminho: str) -> set[str]:
    """Gera IDs de headings GitHub e inclui âncoras HTML explícitas."""
    with open(caminho, encoding="utf-8") as fh:
        texto = fh.read()

    ancoras = set(RE_HTML_ID.findall(texto))
    ocorrencias: dict[str, int] = {}
    for linha in texto.splitlines():
        match = RE_HEADING.match(linha)
        if not match:
            continue
        titulo = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", match.group(1))
        slug = re.sub(r"\s+", "-", titulo.lower().translate(PONTUACAO_SLUG).strip())
        if not slug:
            continue
        indice = ocorrencias.get(slug, 0)
        ocorrencias[slug] = indice + 1
        ancoras.add(slug if indice == 0 else f"{slug}-{indice}")
    return ancoras


def verificar(raiz: str) -> list[str]:
    erros: list[str] = []
    raiz = os.path.realpath(os.path.abspath(raiz))
    for dirpath, dirnames, arquivos in os.walk(raiz):
        dirnames[:] = [
            d for d in dirnames
            if d not in {".git", "node_modules", "__pycache__", ".venv", "dist", "build"}
            and os.path.commonpath([raiz, os.path.realpath(os.path.join(dirpath, d))]) == raiz
        ]
        for nome in arquivos:
            if not nome.endswith(".md"):
                continue
            caminho = os.path.join(dirpath, nome)
            rel_doc = os.path.relpath(caminho, raiz).replace("\\", "/")
            with open(caminho, encoding="utf-8") as fh:
                texto = fh.read()
            for match in RE_LINK.finditer(texto):
                url = (match.group(1) or match.group(2) or "").strip()
                if not url or _eh_externo(url):
                    continue
                partes = urlsplit(url)
                destino, fragmento = unquote(partes.path), unquote(partes.fragment)
                alvo = os.path.realpath(
                    os.path.normpath(os.path.join(os.path.dirname(caminho), destino))
                    if destino else caminho
                )
                try:
                    dentro_raiz = os.path.commonpath([raiz, alvo]) == raiz
                except ValueError:
                    dentro_raiz = False
                if not dentro_raiz:
                    erros.append(f"{rel_doc}: link fora da raiz {destino or url}")
                    continue
                if not os.path.exists(alvo):
                    erros.append(f"{rel_doc}: link quebrado {destino}")
                    continue
                if fragmento and os.path.isfile(alvo) and alvo.lower().endswith(".md"):
                    if fragmento not in _ancoras_markdown(alvo):
                        rel_alvo = os.path.relpath(alvo, raiz).replace("\\", "/")
                        erros.append(f"{rel_doc}: âncora inexistente #{fragmento} em {rel_alvo}")
    return erros


def main(argv=None) -> int:
    argv = list(argv or sys.argv[1:])
    raiz = os.path.abspath(argv[0] if argv else os.path.join(os.path.dirname(__file__), ".."))
    erros = verificar(raiz)
    if erros:
        print("\n".join(erros))
        return 1
    print("Links relativos, âncoras e limites da raiz ok.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
