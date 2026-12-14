#!/usr/bin/env python3
"""VTX-303: exige cobertura de linhas por módulo de regra de negócio."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

LIMIAR = 80.0
MODULOS_REGRA_NEGOCIO = (
    "core/vtx_ifc/funcoes.py",
    "core/vtx_ifc/objetos.py",
    "core/vtx_ifc/receitas.py",
)


def avaliar(relatorio: dict[str, Any], limiar: float = LIMIAR) -> tuple[list[tuple[str, float]], list[str]]:
    """Retorna a cobertura por módulo e erros; ausência de medição falha fechada."""
    arquivos = relatorio.get("files")
    if not isinstance(arquivos, dict):
        return [], ["relatório sem a coleção 'files'"]

    resultados = []
    erros = []
    for modulo in MODULOS_REGRA_NEGOCIO:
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
    return resultados, erros


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    caminho = Path(args[0] if args else "coverage.json")
    try:
        relatorio = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Não foi possível ler o relatório de cobertura: {exc}", file=sys.stderr)
        return 2

    resultados, erros = avaliar(relatorio)
    for modulo, percentual in resultados:
        status = "OK" if percentual >= LIMIAR else "ABAIXO"
        print(f"{status:7} {percentual:6.2f}%  {modulo}")
    if erros:
        print("Gate de cobertura reprovado:")
        for erro in erros:
            print(f"- {erro}")
        return 1
    print(f"Gate de cobertura aprovado: todos os {len(resultados)} módulos >= {LIMIAR:.0f}%.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
