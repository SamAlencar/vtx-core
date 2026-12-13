#!/usr/bin/env python3
"""Cria e verifica espelhos Git sem apagar backups anteriores."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

NOME_VALIDO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$")


@dataclass(frozen=True)
class Repositorio:
    nome: str
    url: str


def executar(comando: list[str], *, cwd: Path | None = None) -> str:
    resultado = subprocess.run(
        comando, cwd=cwd, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return resultado.stdout.strip()


def ler_manifesto(caminho: Path) -> list[Repositorio]:
    repositorios: list[Repositorio] = []
    nomes: set[str] = set()
    for numero, linha in enumerate(caminho.read_text(encoding="utf-8").splitlines(), 1):
        conteudo = linha.strip()
        if not conteudo or conteudo.startswith("#"):
            continue
        partes = conteudo.split(maxsplit=1)
        if len(partes) != 2 or not NOME_VALIDO.fullmatch(partes[0]):
            raise ValueError(f"Manifesto inválido na linha {numero}; use: nome URL")
        nome, url = partes
        if nome in nomes:
            raise ValueError(f"Nome duplicado no manifesto: {nome}")
        if not url.startswith(("https://", "ssh://", "git@", "file://", "/")):
            raise ValueError(f"URL Git não aceita na linha {numero}: {nome}")
        nomes.add(nome)
        repositorios.append(Repositorio(nome, url))
    if not repositorios:
        raise ValueError("Manifesto sem repositórios.")
    return repositorios


def refs_git(repositorio: Path) -> dict[str, str]:
    saida = executar(
        ["git", "for-each-ref", "--format=%(refname) %(objectname)"],
        cwd=repositorio,
    )
    return {
        linha.split(" ", maxsplit=1)[0]: linha.split(" ", maxsplit=1)[1]
        for linha in saida.splitlines() if linha.strip()
    }


def verificar_restauracao(espelho: Path, refs_originais: dict[str, str]) -> None:
    with tempfile.TemporaryDirectory(prefix="vtx-restore-test-") as temporario:
        restaurado = Path(temporario) / "restaurado.git"
        executar(["git", "clone", "--mirror", str(espelho), str(restaurado)])
        executar(["git", "fsck", "--full", "--strict"], cwd=restaurado)
        if refs_git(restaurado) != refs_originais:
            raise RuntimeError(f"Refs divergentes na restauração de {espelho.name}")


def espelhar(repositorio: Repositorio, destino: Path) -> dict[str, object]:
    espelho = destino / f"{repositorio.nome}.git"
    if espelho.exists():
        if not (espelho / "HEAD").exists():
            raise RuntimeError(f"Destino existe mas não é um espelho Git: {espelho}")
        remoto = executar(["git", "remote", "get-url", "origin"], cwd=espelho)
        if remoto != repositorio.url:
            raise RuntimeError(f"URL do espelho {repositorio.nome} diverge do manifesto.")
        executar(["git", "remote", "update", "--prune"], cwd=espelho)
    else:
        executar(["git", "clone", "--mirror", repositorio.url, str(espelho)])
    executar(["git", "fsck", "--full", "--strict"], cwd=espelho)
    refs = refs_git(espelho)
    verificar_restauracao(espelho, refs)
    return {
        "nome": repositorio.nome,
        "url": repositorio.url,
        "refs": len(refs),
        "restauracao": "validada",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifesto", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    try:
        repositorios = ler_manifesto(args.manifesto)
        destino = args.destino.expanduser().resolve()
        destino.mkdir(parents=True, exist_ok=True)
        resultados = [espelhar(repo, destino) for repo in repositorios]
        relatorio = {
            "executado_em": datetime.now(UTC).isoformat(),
            "destino": str(destino),
            "escopo": "refs e objetos Git; sem dados não-GitHub e sem objetos LFS",
            "repositorios": resultados,
        }
        temporario = destino / "relatorio-backup.tmp"
        final = destino / "relatorio-backup.json"
        temporario.write_text(
            json.dumps(relatorio, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporario.replace(final)
        print(json.dumps(relatorio, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError, RuntimeError) as erro:
        print(f"Falha no backup: {erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
