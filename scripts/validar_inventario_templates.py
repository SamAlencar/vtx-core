#!/usr/bin/env python3
"""Valida inventário, classificação e versões dos quatro esqueletos VTX."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARQUIVO_INVENTARIO = RAIZ / "templates" / "INVENTARIO.json"
PADRAO_SEMVER = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\Z")
TIPOS = ("python", "api", "site", "web")


def carregar_inventario(caminho: Path = ARQUIVO_INVENTARIO) -> dict:
    """Carrega o manifesto de inventário."""
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if dados.get("schema") != 1 or set(dados.get("templates", {})) != set(TIPOS):
        raise ValueError("inventário deve declarar exatamente os quatro esqueletos")
    return dados


def arquivos_reais(diretorio: Path) -> set[str]:
    """Lista arquivos do esqueleto por caminho relativo POSIX."""
    return {
        p.relative_to(diretorio).as_posix()
        for p in diretorio.rglob("*")
        if p.is_file()
    }


def comparar_arquivos(esperados: set[str], reais: set[str]) -> tuple[set[str], set[str]]:
    """Retorna arquivos novos e arquivos removidos/ausentes."""
    return reais - esperados, esperados - reais


def validar(dados: dict, raiz: Path = RAIZ) -> list[str]:
    """Retorna divergências entre arquivos reais, GERIDOS e versões individuais."""
    from sincronizar_regras import GERIDOS

    erros: list[str] = []
    destinos_geridos = {destino for _, destino in GERIDOS}
    for tipo in TIPOS:
        item = dados["templates"][tipo]
        diretorio = raiz / "templates" / item["diretorio"]
        esperados_geridos = item["arquivos_geridos"]
        esperados_individuais = item["arquivos_versionados_individualmente"]
        if len(esperados_geridos) != len(set(esperados_geridos)):
            erros.append(f"{tipo}: caminhos duplicados em arquivos_geridos")
        if len(esperados_individuais) != len(set(esperados_individuais)):
            erros.append(f"{tipo}: caminhos duplicados em arquivos_versionados_individualmente")
        if set(esperados_geridos) & set(esperados_individuais):
            erros.append(f"{tipo}: arquivo classificado nas duas categorias")

        esperados = set(esperados_geridos) | set(esperados_individuais)
        reais = arquivos_reais(diretorio)
        novos, removidos = comparar_arquivos(esperados, reais)
        for caminho in sorted(novos):
            erros.append(f"{tipo}: arquivo novo/nao inventariado: {caminho}")
        for caminho in sorted(removidos):
            erros.append(f"{tipo}: arquivo removido/ausente: {caminho}")

        geridos_reais = {
            caminho for caminho in reais
            if tipo == "python" and caminho in destinos_geridos
        }
        if set(esperados_geridos) != geridos_reais:
            erros.append(f"{tipo}: classificação de GERIDOS diverge da lista fonte")
        if set(esperados_individuais) != reais - geridos_reais:
            erros.append(f"{tipo}: classificação de versionamento individual diverge")

        try:
            versao = (diretorio / "VERSION").read_text(encoding="utf-8").strip()
        except OSError:
            versao = ""
        if not PADRAO_SEMVER.fullmatch(versao):
            erros.append(f"{tipo}: VERSION ausente ou SemVer inválido")
        elif versao != item.get("versao"):
            erros.append(f"{tipo}: VERSION={versao}, inventário={item.get('versao')}")
    return erros


def main() -> int:
    try:
        erros = validar(carregar_inventario())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Inventário inválido: {exc}", file=sys.stderr)
        return 2
    if erros:
        print("\n".join(erros), file=sys.stderr)
        return 1
    print("Inventário válido: quatro esqueletos, GERIDOS e versões SemVer conferidos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
