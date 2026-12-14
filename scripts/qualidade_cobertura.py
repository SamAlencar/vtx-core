#!/usr/bin/env python3
"""VTX-303: publica e valida cobertura de linhas por módulo de regra de negócio."""
from __future__ import annotations

import json
import os
import sys
import tomllib
from pathlib import Path
from typing import Any


def carregar_configuracao(caminho: Path = Path("pyproject.toml")) -> dict[str, Any]:
    """Lê o escopo e o limiar versionados no pyproject.toml."""
    with caminho.open("rb") as arquivo:
        projeto = tomllib.load(arquivo)
    return projeto["tool"]["vtx"]["coverage"]


def avaliar(
    relatorio: dict[str, Any], modulos: list[str], limiar: float
) -> tuple[list[tuple[str, float]], list[str]]:
    """Retorna a cobertura por módulo e erros; ausência de medição falha fechada."""
    arquivos = relatorio.get("files")
    if not isinstance(arquivos, dict):
        return [], ["relatório sem a coleção 'files'"]

    resultados = []
    erros = []
    for modulo in modulos:
        dados = arquivos.get(modulo)
        if not isinstance(dados, dict):
            erros.append(f"{modulo}: sem medição no relatório")
            continue
        resumo = dados.get("summary", {})
        total = resumo.get("num_statements", 0)
        percentual = resumo.get("percent_covered")
        if not isinstance(percentual, (int, float)) or total <= 0:
            erros.append(f"{modulo}: relatório sem linhas executáveis mensuráveis")
            continue
        percentual = float(percentual)
        resultados.append((modulo, percentual))
        if percentual < limiar:
            erros.append(f"{modulo}: {percentual:.2f}% abaixo do mínimo de {limiar:.0f}%")
    if not modulos:
        erros.append("nenhum módulo de regra de negócio configurado")
    return resultados, erros


def resumo_markdown(resultados: list[tuple[str, float]], erros: list[str], limiar: float) -> str:
    """Monta resumo legível no job summary do GitHub Actions."""
    linhas = [
        "## Cobertura de linhas — VTX-303",
        "",
        f"Meta: **{limiar:.0f}% por módulo** (sem compensação entre módulos).",
        "",
        "| Módulo | Cobertura | Resultado |",
        "|---|---:|---|",
    ]
    for modulo, percentual in resultados:
        status = "OK" if percentual >= limiar else "Abaixo da meta"
        linhas.append(f"| `{modulo}` | {percentual:.2f}% | {status} |")
    if erros:
        linhas.extend(["", "**Gate reprovado:**", *[f"- {erro}" for erro in erros]])
    else:
        linhas.extend(["", f"Gate aprovado: todos os {len(resultados)} módulos atingiram a meta."])
    return "\n".join(linhas) + "\n"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    caminho = Path(args[0] if args else "coverage.json")
    try:
        relatorio = json.loads(caminho.read_text(encoding="utf-8"))
        config = carregar_configuracao()
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"Não foi possível carregar relatório/configuração de cobertura: {exc}", file=sys.stderr)
        return 2

    limiar = float(config["threshold"])
    modulos = list(config["modules"])
    resultados, erros = avaliar(relatorio, modulos, limiar)
    for modulo, percentual in resultados:
        status = "OK" if percentual >= limiar else "ABAIXO"
        print(f"{status:7} {percentual:6.2f}%  {modulo}")
    resumo = resumo_markdown(resultados, erros, limiar)
    print(resumo)
    destino = os.environ.get("GITHUB_STEP_SUMMARY")
    if destino:
        with Path(destino).open("a", encoding="utf-8") as arquivo:
            arquivo.write(resumo)
    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main())
