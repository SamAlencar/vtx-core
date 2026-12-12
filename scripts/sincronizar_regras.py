#!/usr/bin/env python3
"""Sincroniza os arquivos geridos pelo vtx-core num repositório de cliente (VTX-061, VTX-236).

Uso: python scripts/sincronizar_regras.py [--verificar] <repo_do_cliente>

Fonte única: a lista GERIDOS abaixo, usada também pelo bootstrap_projeto.sh.
Sem --verificar, copia o que estiver diferente e lista o que mudou.
Com --verificar, não escreve nada e sai com código 1 se algo estiver diferente.
Nenhum outro arquivo do cliente é tocado.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

# Origem no vtx-core -> destino no repositório do cliente. As regras de
# assuntos/stacks têm versão própria do cliente em templates/projeto/ (VTX-236),
# sem caminhos do vtx-core; as demais têm origem igual ao destino.
GERIDOS = (
    (
        ".cursor/rules/eficiencia-de-tokens.mdc",
        ".cursor/rules/eficiencia-de-tokens.mdc",
    ),
    (
        ".cursor/rules/economia-de-contexto.mdc",
        ".cursor/rules/economia-de-contexto.mdc",
    ),
    (".pre-commit-config.yaml", ".pre-commit-config.yaml"),
    (
        "templates/projeto/.cursor/rules/assuntos/testes-api.mdc",
        ".cursor/rules/assuntos/testes-api.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/assuntos/frontend-seguranca.mdc",
        ".cursor/rules/assuntos/frontend-seguranca.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/comum.mdc",
        ".cursor/rules/stacks/comum.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/typescript.mdc",
        ".cursor/rules/stacks/typescript.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/react.mdc",
        ".cursor/rules/stacks/react.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/react-native.mdc",
        ".cursor/rules/stacks/react-native.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/python.mdc",
        ".cursor/rules/stacks/python.mdc",
    ),
)


def diferentes(destino: Path) -> list[tuple[str, str]]:
    return [
        (origem, rel)
        for origem, rel in GERIDOS
        if not (destino / rel).is_file()
        or (destino / rel).read_bytes() != (RAIZ / origem).read_bytes()
    ]


def main(args: list[str]) -> int:
    verificar = "--verificar" in args
    resto = [a for a in args if a != "--verificar"]
    if len(resto) != 1 or resto[0].startswith("-"):
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    destino = Path(resto[0]).resolve()
    if not destino.is_dir():
        print(f"Destino não é diretório: {destino}", file=sys.stderr)
        return 2
    if destino == RAIZ or RAIZ in destino.parents:
        print("O destino está dentro do vtx-core; nada a sincronizar.", file=sys.stderr)
        return 2
    # Link simbólico no cliente não pode levar a escrita para fora do repositório.
    fora = [
        rel
        for _, rel in GERIDOS
        if not (destino / rel).resolve().is_relative_to(destino)
    ]
    if fora:
        print(
            f"Recusado: caminho fora do destino por link simbólico: {', '.join(fora)}",
            file=sys.stderr,
        )
        return 2
    faltam = diferentes(destino)
    if verificar:
        for _, rel in faltam:
            print(f"desatualizado: {rel}")
        return 1 if faltam else 0
    for origem, rel in faltam:
        (destino / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(RAIZ / origem, destino / rel)
        print(f"atualizado: {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
