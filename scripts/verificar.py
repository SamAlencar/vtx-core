#!/usr/bin/env python3
"""Executa verificações rápidas proporcionais aos arquivos alterados.

Uso: python scripts/verificar.py [--base main]
Somente leitura: não instala dependências, não altera arquivos e não acessa serviços externos.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
EXT_PYTHON = {".py"}
EXT_NODE = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
EXT_MARKDOWN = {".md", ".mdc"}
EXT_NODE_CONFIG = {"package.json", "package-lock.json", "tsconfig.json"}


def _erro_curto(texto: str, arquivos: list[str]) -> dict:
    """Extrai arquivo/linha/causa sem despejar o log inteiro."""
    for linha in texto.splitlines():
        m = re.search(r"([^ \t:]+):(\d+):(\d+):\s*(.+)", linha)
        if m:
            return {
                "arquivo": m.group(1),
                "linha": int(m.group(2)),
                "causa": m.group(4).strip()[:240],
            }
    primeira = next((x.strip() for x in texto.splitlines() if x.strip()), "")
    return {
        "arquivo": arquivos[0] if arquivos else None,
        "linha": None,
        "causa": (primeira or "comando terminou com código diferente de zero")[:240],
    }


def _executar(
    area: str,
    comando: list[str],
    raiz: Path,
    runner,
    arquivos: list[str],
) -> dict:
    resultado = runner(
        comando, cwd=raiz, capture_output=True, text=True, check=False
    )
    item = {
        "area": area,
        "status": "passou" if resultado.returncode == 0 else "falhou",
        "comando": " ".join(comando),
        "codigo": resultado.returncode,
    }
    if resultado.returncode:
        item["erro"] = _erro_curto(
            (resultado.stderr or "") + "\n" + (resultado.stdout or ""), arquivos
        )
        item["proximo_comando"] = " ".join(comando)
    return item


def _raizes_node(arquivos: list[str], raiz: Path) -> list[Path]:
    achadas = set()
    for relativo in arquivos:
        caminho = raiz / relativo
        for pasta in (caminho.parent, *caminho.parents):
            if (pasta / "package.json").is_file():
                achadas.add(pasta.resolve())
                break
    return sorted(achadas)


def verificar(base: str = "main", raiz: Path = RAIZ, runner=subprocess.run, localizar=shutil.which):
    """Retorna (código, resumo) e permite injeção de runner para testes."""
    diff = runner(
        ["git", "diff", "--name-only", "--diff-filter=ACMR", f"{base}...HEAD"],
        cwd=raiz, capture_output=True, text=True, check=False,
    )
    if diff.returncode:
        resumo = {
            "resultado": "falhou",
            "base": base,
            "arquivos_alterados": [],
            "verificacoes": [{
                "area": "git",
                "status": "falhou",
                "comando": f"git diff --name-only --diff-filter=ACMR {base}...HEAD",
                "codigo": diff.returncode,
                "erro": _erro_curto(diff.stderr or diff.stdout, []),
                "proximo_comando": "git fetch origin && git diff --name-only --diff-filter=ACMR origin/main...HEAD",
            }],
        }
        return 2, resumo

    arquivos = sorted({x.strip() for x in diff.stdout.splitlines() if x.strip()})
    resumo = {
        "resultado": "passou",
        "base": base,
        "arquivos_alterados": arquivos,
        "verificacoes": [],
    }
    if not arquivos:
        resumo["mensagem"] = "Nenhum arquivo alterado para verificar."
        return 0, resumo

    verificacoes = resumo["verificacoes"]
    python_files = [p for p in arquivos if Path(p).suffix in EXT_PYTHON]
    node_files = [
        p for p in arquivos
        if Path(p).suffix in EXT_NODE or Path(p).name in EXT_NODE_CONFIG
    ]
    markdown_files = [p for p in arquivos if Path(p).suffix in EXT_MARKDOWN]
    backlog_changed = any(
        p.startswith("backlog/") or p in {"scripts/backlog_lib.py", "scripts/validar_backlog.py"}
        for p in arquivos
    )

    if python_files:
        ruff = localizar("ruff")
        if ruff:
            verificacoes.append(
                _executar("python", [ruff, "check", *python_files], raiz, runner, python_files)
            )
        else:
            verificacoes.append({
                "area": "python",
                "status": "incompleto",
                "comando": "ruff check " + " ".join(python_files),
                "erro": {"arquivo": python_files[0], "linha": None, "causa": "ruff não encontrado no ambiente"},
                "proximo_comando": "pip install -e '.[dev]'",
            })

        testes_alterados = [
            p for p in python_files
            if p.startswith("tests/test_") and Path(p).name.startswith("test_")
        ]
        for teste in testes_alterados:
            verificacoes.append(
                _executar(
                    "python-testes",
                    [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", Path(teste).name],
                    raiz, runner, [teste],
                )
            )

    if node_files:
        npm = localizar("npm")
        raizes = _raizes_node(node_files, raiz)
        if not npm:
            verificacoes.append({
                "area": "typescript",
                "status": "incompleto",
                "comando": "npm run lint --if-present && npm run typecheck --if-present && npm run test --if-present",
                "erro": {"arquivo": node_files[0], "linha": None, "causa": "npm não encontrado no ambiente"},
                "proximo_comando": "Instale Node.js na versão declarada pelo projeto e repita a verificação.",
            })
        elif not raizes:
            verificacoes.append({
                "area": "typescript",
                "status": "incompleto",
                "comando": "npm run lint --if-present && npm run typecheck --if-present && npm run test --if-present",
                "erro": {"arquivo": node_files[0], "linha": None, "causa": "nenhum package.json encontrado nos diretórios alterados"},
                "proximo_comando": "Identifique o diretório do pacote e execute nele os scripts lint, typecheck e test.",
            })
        else:
            for pasta in raizes:
                relativo = str(pasta.relative_to(raiz.resolve()))
                if not (pasta / "node_modules").is_dir():
                    verificacoes.append({
                        "area": "typescript",
                        "status": "incompleto",
                        "comando": f"npm run lint --if-present && npm run typecheck --if-present && npm run test --if-present ({relativo})",
                        "erro": {"arquivo": relativo, "linha": None, "causa": "dependências locais ausentes; o doctor rápido não instala pacotes"},
                        "proximo_comando": f"npm ci --no-audit --no-fund --prefix {relativo}",
                    })
                    continue
                for script in ("lint", "typecheck", "test"):
                    verificacoes.append(
                        _executar(
                            "typescript",
                            [npm, "run", script, "--if-present"],
                            pasta, runner, node_files,
                        )
                    )

    if markdown_files:
        binario = raiz / "scripts/markdownlint/node_modules/.bin/markdownlint-cli2"
        markdownlint = str(binario) if binario.is_file() else localizar("markdownlint-cli2")
        if markdownlint:
            verificacoes.append(
                _executar("markdown", [markdownlint, *markdown_files], raiz, runner, markdown_files)
            )
        else:
            verificacoes.append({
                "area": "markdown",
                "status": "incompleto",
                "comando": "markdownlint-cli2 " + " ".join(markdown_files),
                "erro": {"arquivo": markdown_files[0], "linha": None, "causa": "markdownlint-cli2 não encontrado no ambiente"},
                "proximo_comando": "npm ci --ignore-scripts --no-audit --no-fund --prefix scripts/markdownlint",
            })

    if backlog_changed:
        verificacoes.append(
            _executar("backlog", [sys.executable, "scripts/validar_backlog.py"], raiz, runner, arquivos)
        )
        verificacoes.append(
            _executar("links", [sys.executable, "scripts/verificar_links.py"], raiz, runner, arquivos)
        )

    falhas = [v for v in verificacoes if v["status"] == "falhou"]
    incompletas = [v for v in verificacoes if v["status"] == "incompleto"]
    if falhas:
        resumo["resultado"] = "falhou"
        resumo["proximos_comandos"] = [v["proximo_comando"] for v in falhas]
        return 1, resumo
    if incompletas:
        resumo["resultado"] = "incompleto"
        resumo["proximos_comandos"] = [v["proximo_comando"] for v in incompletas]
        return 2, resumo
    if not verificacoes:
        resumo["mensagem"] = "Nenhuma área reconhecida nos arquivos alterados."
    return 0, resumo


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="main", help="referência usada no git diff (padrão: main)")
    args = parser.parse_args(argv[1:])
    codigo, resumo = verificar(args.base)
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    return codigo


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
