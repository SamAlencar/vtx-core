"""Executa verificações rápidas proporcionais aos arquivos alterados.

Uso: python scripts/verificar.py [--base main]
Inclui commits, staged, unstaged e untracked. Somente leitura: não instala dependências.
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
TESTES_POR_MODULO = {
    "scripts/verificar.py": "tests/test_verificar.py",
    "scripts/pacote_contexto.py": "tests/test_pacote_contexto.py",
    "scripts/validar_memoria.py": "tests/test_validar_memoria.py",
    "scripts/sincronizar_regras.py": "tests/test_sincronizar_regras.py",
    "scripts/validar_backlog.py": "tests/test_validar_backlog.py",
    "scripts/roteador_papel.py": "tests/test_roteador_papel.py",
}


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


def _executar(area: str, comando: list[str], raiz: Path, runner, arquivos: list[str]) -> dict:
    resultado = runner(comando, cwd=raiz, capture_output=True, text=True, check=False)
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


def _arquivos_git(base: str, raiz: Path, runner) -> tuple[set[str], list[dict]]:
    comandos = [
        ("commits", ["git", "diff", "--name-only", "--diff-filter=ACMRD", f"{base}...HEAD"]),
        ("unstaged", ["git", "diff", "--name-only", "--diff-filter=ACMRD"]),
        ("staged", ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMRD"]),
        ("untracked", ["git", "ls-files", "--others", "--exclude-standard"]),
    ]
    arquivos: set[str] = set()
    erros = []
    for origem, comando in comandos:
        resultado = runner(comando, cwd=raiz, capture_output=True, text=True, check=False)
        if resultado.returncode:
            erros.append({
                "area": "git",
                "status": "falhou",
                "comando": " ".join(comando),
                "codigo": resultado.returncode,
                "erro": _erro_curto(resultado.stderr or resultado.stdout, []),
                "proximo_comando": "git status --short && git fetch origin",
            })
            continue
        arquivos.update(x.strip() for x in resultado.stdout.splitlines() if x.strip())
    return arquivos, erros


def _raizes_node(arquivos: list[str], raiz: Path) -> list[Path]:
    """Encontra package.json sem sair da raiz do repositório."""
    raiz_repo = raiz.resolve()
    achadas = set()
    for relativo in arquivos:
        caminho = (raiz_repo / relativo).resolve()
        try:
            caminho.relative_to(raiz_repo)
        except ValueError:
            continue
        pasta = caminho if caminho.is_dir() else caminho.parent
        while True:
            if (pasta / "package.json").is_file():
                achadas.add(pasta)
                break
            if pasta == raiz_repo:
                break
            pai = pasta.parent
            try:
                pai.relative_to(raiz_repo)
            except ValueError:
                break
            pasta = pai
    return sorted(achadas)


def _adicionar_incompleto(verificacoes: list[dict], area: str, arquivo: str, causa: str, proximo: str):
    verificacoes.append({
        "area": area,
        "status": "incompleto",
        "comando": None,
        "erro": {"arquivo": arquivo, "linha": None, "causa": causa},
        "proximo_comando": proximo,
    })


def verificar(base: str = "main", raiz: Path = RAIZ, runner=subprocess.run, localizar=shutil.which):
    """Retorna (código, resumo); runner/localizar são injetáveis nos testes."""
    raiz = raiz.resolve()
    arquivos_set, erros_git = _arquivos_git(base, raiz, runner)
    arquivos = sorted(arquivos_set)
    resumo = {
        "resultado": "passou",
        "base": base,
        "escopo": ["commits", "staged", "unstaged", "untracked"],
        "arquivos_alterados": arquivos,
        "verificacoes": erros_git,
    }
    if erros_git:
        resumo["resultado"] = "falhou"
        resumo["proximos_comandos"] = [e["proximo_comando"] for e in erros_git]
        return 1, resumo
    if not arquivos:
        resumo["mensagem"] = "Nenhum arquivo alterado para verificar."
        return 0, resumo

    verificacoes = resumo["verificacoes"]
    python_files = [p for p in arquivos if Path(p).suffix in EXT_PYTHON and (raiz / p).is_file()]
    node_files = [
        p for p in arquivos
        if (Path(p).suffix in EXT_NODE or Path(p).name in EXT_NODE_CONFIG)
        and (raiz / p).is_file()
    ]
    markdown_changed = any(Path(p).suffix in EXT_MARKDOWN for p in arquivos)
    markdown_files = [
        p for p in arquivos
        if Path(p).suffix in EXT_MARKDOWN and (raiz / p).is_file()
    ]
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
            _adicionar_incompleto(
                verificacoes, "python", python_files[0], "ruff não encontrado no ambiente",
                "pip install -e '.[dev]'",
            )

        testes = set()
        for arquivo in python_files:
            if arquivo.startswith("tests/test_"):
                teste = arquivo
            else:
                teste = TESTES_POR_MODULO.get(
                    arquivo, f"tests/test_{Path(arquivo).stem}.py"
                )
            if (raiz / teste).is_file():
                testes.add(teste)
            else:
                _adicionar_incompleto(
                    verificacoes, "python-testes", arquivo,
                    f"nenhum teste correspondente encontrado ({teste})",
                    f"crie {teste} ou registre explicitamente por que o módulo não exige teste automatizado",
                )
        for teste in sorted(testes):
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
            _adicionar_incompleto(
                verificacoes, "typescript", node_files[0], "npm não encontrado no ambiente",
                "Instale Node.js na versão declarada pelo projeto e repita a verificação.",
            )
        elif not raizes:
            _adicionar_incompleto(
                verificacoes, "typescript", node_files[0],
                "nenhum package.json encontrado dentro da raiz do repositório",
                "Identifique o diretório do pacote dentro do repositório e declare seu package.json.",
            )
        else:
            for pasta in raizes:
                relativo = str(pasta.relative_to(raiz))
                try:
                    pacote = json.loads((pasta / "package.json").read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as exc:
                    _adicionar_incompleto(
                        verificacoes, "typescript", relativo, f"package.json inválido: {exc}",
                        f"corrija {relativo}/package.json",
                    )
                    continue
                scripts = pacote.get("scripts", {})
                if not isinstance(scripts, dict):
                    scripts = {}
                faltantes = [s for s in ("lint", "typecheck", "test") if s not in scripts]
                for script in faltantes:
                    _adicionar_incompleto(
                        verificacoes, "typescript", f"{relativo}/package.json",
                        f"script npm '{script}' não definido; não reportar como aprovado",
                        f"adicione scripts.{script} ou documente a não aplicabilidade em {relativo}/package.json",
                    )
                if not (pasta / "node_modules").is_dir():
                    _adicionar_incompleto(
                        verificacoes, "typescript", relativo,
                        "dependências locais ausentes; o verificador não instala pacotes",
                        f"npm ci --no-audit --no-fund --prefix {relativo}",
                    )
                    continue
                for script in ("lint", "typecheck", "test"):
                    if script in scripts:
                        verificacoes.append(
                            _executar("typescript", [npm, "run", script], pasta, runner, node_files)
                        )

    if markdown_files:
        binario = raiz / "scripts/markdownlint/node_modules/.bin/markdownlint-cli2"
        markdownlint = str(binario) if binario.is_file() else localizar("markdownlint-cli2")
        if markdownlint:
            verificacoes.append(
                _executar("markdown", [markdownlint, *markdown_files], raiz, runner, markdown_files)
            )
        else:
            _adicionar_incompleto(
                verificacoes, "markdown", markdown_files[0],
                "markdownlint-cli2 não encontrado no ambiente",
                "npm ci --ignore-scripts --no-audit --no-fund --prefix scripts/markdownlint",
            )

    if backlog_changed:
        verificacoes.append(
            _executar("backlog", [sys.executable, "scripts/validar_backlog.py"], raiz, runner, arquivos)
        )
    if markdown_changed or backlog_changed:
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
