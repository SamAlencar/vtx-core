#!/usr/bin/env python3
"""Mede uso observável e comparação de tokens do arsenal (VTX-076).

Não infere invocações a partir de commits. Histórico Git é reportado separadamente
como manutenção. Eventos de uso/comparação só entram quando JSONL e fonte são
versionados no mesmo repositório.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
ROTINAS = {
    "montagem_contexto": "scripts/pacote_contexto.py",
    "geracao_roadmap": "scripts/gerar_roadmap.py",
    "telemetria_agente": "core/agente/telemetria.py",
}


def _arquivo_versionado(raiz: Path, caminho: str | Path) -> bool:
    """Só aceita evidência existente e rastreada pelo Git."""
    alvo = (raiz / str(caminho).split("#", maxsplit=1)[0]).resolve()
    try:
        relativo = alvo.relative_to(raiz.resolve())
    except ValueError:
        return False
    if not alvo.is_file():
        return False
    resultado = subprocess.run(
        ["git", "-C", str(raiz), "ls-files", "--error-unmatch", relativo.as_posix()],
        capture_output=True,
        text=True,
        check=False,
    )
    return resultado.returncode == 0


def _evento_valido(item: Any, raiz: Path) -> bool:
    if not isinstance(item, dict) or item.get("tipo") not in {"invocacao", "comparacao_tokens"}:
        return False
    if not isinstance(item.get("rotina"), str) or not item["rotina"].strip():
        return False
    if not isinstance(item.get("fonte"), str) or not _arquivo_versionado(raiz, item["fonte"]):
        return False
    try:
        date.fromisoformat(item["data"][:10])
    except (KeyError, TypeError, ValueError):
        return False
    if item["tipo"] == "comparacao_tokens":
        for campo in ("tokens_antes", "tokens_depois"):
            if type(item.get(campo)) is not int or item[campo] < 0:
                return False
        if item["tokens_antes"] == 0:
            return False
    return True


def ler_eventos(caminho: Path, raiz: Path) -> tuple[list[dict[str, Any]], int]:
    """Lê JSONL versionado e conta linhas inválidas ou sem fonte versionada."""
    if not caminho.is_file():
        return [], 0
    try:
        relativo = caminho.resolve().relative_to(raiz.resolve())
    except ValueError:
        return [], 1
    if not _arquivo_versionado(raiz, relativo.as_posix()):
        return [], 1
    validos: list[dict[str, Any]] = []
    invalidos = 0
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        try:
            item = json.loads(linha)
        except json.JSONDecodeError:
            invalidos += 1
            continue
        if _evento_valido(item, raiz):
            validos.append(item)
        else:
            invalidos += 1
    return validos, invalidos


def contar_historico_git(raiz: Path) -> dict[str, int]:
    """Conta commits que tocaram arquivos candidatos; não os trata como invocações."""
    contagens: dict[str, int] = {}
    for rotina, caminho in ROTINAS.items():
        resultado = subprocess.run(
            ["git", "-C", str(raiz), "log", "--all", "--format=%H", "--", caminho],
            capture_output=True,
            text=True,
            check=False,
        )
        if resultado.returncode:
            raise RuntimeError(resultado.stderr.strip() or "git log falhou")
        contagens[rotina] = sum(bool(linha.strip()) for linha in resultado.stdout.splitlines())
    return contagens


def gerar_relatorio(raiz: Path, eventos_path: Path) -> dict[str, Any]:
    eventos, invalidos = ler_eventos(eventos_path, raiz)
    invocacoes = Counter(
        evento["rotina"] for evento in eventos if evento["tipo"] == "invocacao"
    )
    comparacoes = [
        evento for evento in eventos if evento["tipo"] == "comparacao_tokens"
    ]
    antes = sum(evento["tokens_antes"] for evento in comparacoes)
    depois = sum(evento["tokens_depois"] for evento in comparacoes)
    economia = antes - depois
    return {
        "historico_git_commits_por_arquivo": contar_historico_git(raiz),
        "invocacoes_observadas_por_rotina": dict(sorted(invocacoes.items())),
        "total_invocacoes_observadas": sum(invocacoes.values()),
        "comparacoes_de_tokens": len(comparacoes),
        "tokens_antes_total": antes,
        "tokens_depois_total": depois,
        "economia_tokens_absoluta": economia,
        "economia_tokens_percentual": round(economia / antes * 100, 2) if antes else None,
        "linhas_invalidas_ou_sem_fonte_versionada": invalidos,
        "limites": [
            "Commits por arquivo medem manutenção, não execução.",
            "JSONL de eventos e fontes precisam estar versionados no mesmo repositório.",
            "Comparações de tokens exigem pares antes/depois comparáveis; ausência não é economia zero.",
            "Telemetria local ignorada pelo Git não entra na amostra.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=RAIZ)
    parser.add_argument(
        "--eventos",
        type=Path,
        default=RAIZ / "docs/evidencias/vtx-076/eventos.jsonl",
        help="JSONL versionado com eventos invocacao/comparacao_tokens",
    )
    args = parser.parse_args()
    print(json.dumps(gerar_relatorio(args.repo.resolve(), args.eventos.resolve()), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
