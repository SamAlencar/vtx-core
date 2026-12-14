#!/usr/bin/env python3
"""VTX-303: gate de linhas por módulo; branches são somente acompanhamento."""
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
) -> tuple[list[dict[str, Any]], list[str]]:
    """Aplica o limiar exclusivamente a linhas e reporta branches separadamente."""
    arquivos = relatorio.get("files")
    if not isinstance(arquivos, dict):
        return [], ["relatório sem a coleção 'files'"]

    resultados: list[dict[str, Any]] = []
    erros = []
    for modulo in modulos:
        dados = arquivos.get(modulo)
        if not isinstance(dados, dict):
            erros.append(f"{modulo}: sem medição no relatório")
            continue
        resumo = dados.get("summary", {})
        total_linhas = resumo.get("num_statements", 0)
        linhas_cobertas = resumo.get("covered_lines")
        if (
            not isinstance(total_linhas, int)
            or total_linhas <= 0
            or not isinstance(linhas_cobertas, int)
            or linhas_cobertas < 0
            or linhas_cobertas > total_linhas
        ):
            erros.append(f"{modulo}: relatório sem contagem válida de linhas executáveis")
            continue

        percentual_linhas = 100.0 * linhas_cobertas / total_linhas
        total_branches = resumo.get("num_branches", 0)
        branches_cobertos = resumo.get("covered_branches", 0)
        branches_faltantes = resumo.get("missing_branches", 0)
        if (
            not isinstance(total_branches, int)
            or not isinstance(branches_cobertos, int)
            or not isinstance(branches_faltantes, int)
            or total_branches < 0
            or branches_cobertos < 0
            or branches_faltantes < 0
            or branches_cobertos + branches_faltantes != total_branches
        ):
            erros.append(f"{modulo}: contagem de branches inválida")
            continue
        percentual_branches = (
            100.0 * branches_cobertos / total_branches if total_branches else None
        )
        resultados.append(
            {
                "module": modulo,
                "line_coverage": percentual_linhas,
                "covered_lines": linhas_cobertas,
                "total_lines": total_linhas,
                "branch_coverage": percentual_branches,
                "covered_branches": branches_cobertos,
                "total_branches": total_branches,
            }
        )
        if percentual_linhas < limiar:
            erros.append(
                f"{modulo}: cobertura de linhas {percentual_linhas:.2f}% "
                f"({linhas_cobertas}/{total_linhas}) abaixo do mínimo de {limiar:.0f}%"
            )
    if not modulos:
        erros.append("nenhum módulo de regra de negócio configurado")
    return resultados, erros


def resumo_markdown(
    resultados: list[dict[str, Any]], erros: list[str], limiar: float
) -> str:
    """Monta resumo com métricas distintas: linhas como gate, branches como observação."""
    linhas = [
        "## Cobertura por módulo — VTX-303",
        "",
        f"Gate: **>= {limiar:.0f}% de linhas executáveis por módulo**.",
        "Branches são acompanhamento informativo e não alteram o resultado do gate.",
        "",
        "| Módulo | Linhas (gate) | Branches (informativo) | Resultado |",
        "|---|---:|---:|---|",
    ]
    for item in resultados:
        branch = (
            f"{item['covered_branches']}/{item['total_branches']} "
            f"({item['branch_coverage']:.2f}%)"
            if item["branch_coverage"] is not None
            else "N/A (sem branches)"
        )
        status = "OK" if item["line_coverage"] >= limiar else "Abaixo da meta"
        linhas.append(
            f"| `{item['module']}` | "
            f"{item['line_coverage']:.2f}% ({item['covered_lines']}/{item['total_lines']}) "
            f"| {branch} | {status} |"
        )
    if erros:
        linhas.extend(["", "**Gate reprovado:**", *[f"- {erro}" for erro in erros]])
    else:
        linhas.extend(["", f"Gate de linhas aprovado para todos os {len(resultados)} módulos."])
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
    for item in resultados:
        branch = (
            f"{item['branch_coverage']:.2f}%"
            if item["branch_coverage"] is not None
            else "N/A"
        )
        print(
            f"{item['line_coverage']:6.2f}% linhas "
            f"({item['covered_lines']}/{item['total_lines']}); "
            f"branches {branch} — {item['module']}"
        )
    resumo = resumo_markdown(resultados, erros, limiar)
    print(resumo)
    destino = os.environ.get("GITHUB_STEP_SUMMARY")
    if destino:
        with Path(destino).open("a", encoding="utf-8") as arquivo:
            arquivo.write(resumo)
    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main())
