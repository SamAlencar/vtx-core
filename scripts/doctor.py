"""Doctor de ambiente e toolchain do vtx-core.

Somente leitura: não instala, atualiza, altera arquivos nem imprime valores de
variáveis de ambiente. Uso: python scripts/doctor.py
"""
from __future__ import annotations

import json
import os
import shlex
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARQUIVOS_BASE = (
    "AGENTS.md",
    "backlog/projeto.yaml",
    "knowledge/INDEX.md",
    "knowledge/processos/cartao-de-partida.md",
    "docs/instrucoes-de-uso.md",
    "pyproject.toml",
    "uv.lock",
    ".github/prompts",
    ".cursor/rules",
)
# Compatibilidade: nome anterior usado por testes e consumidores existentes.
ARQUIVOS = ARQUIVOS_BASE
PYTHON_MINIMO = (3, 12)
NODE_MAJOR = 24
# O pin exato do npm (11.21.1) é do packageManager dos templates; no núcleo,
# sem package.json na raiz, o Doctor exige o major compatível com o Node 24.
NPM_MAJOR = 11
NPM_PIN_TEMPLATES = "11.21.1"
UV_VERSAO = "0.10.0"
FERRAMENTAS_PYTHON = {
    "ruff": "0.17.7",
    "mypy": "2.4.1",
    "coverage": "7.10.6",
}
RE_VERSAO = re.compile(r"(?<!\d)(\d+)\.(\d+)\.(\d+)(?!\d)")
RE_VARIAVEL = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=")


def _executar(comando: Sequence[str]):
    return subprocess.run(
        list(comando),
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )


def _versao(texto: str) -> tuple[int, int, int] | None:
    encontrada = RE_VERSAO.search(texto)
    if encontrada is None:
        return None
    return tuple(int(parte) for parte in encontrada.groups())


def _checar_comando(
    comando: Sequence[str],
    executar: Callable[[Sequence[str]], object],
    problemas: list[str],
    instrucao: str,
) -> str | None:
    alvo = comando[-2] if comando[-1] in {"--version", "--help"} else comando[-1]
    try:
        resultado = executar(comando)
    except (OSError, subprocess.TimeoutExpired):
        problemas.append(f"falha ao executar {alvo}: {instrucao}")
        return None

    if getattr(resultado, "returncode", 1) != 0:
        problemas.append(f"{alvo} indisponível ou falhou: {instrucao}")
        return None
    return (getattr(resultado, "stdout", "") or "").strip()


def _variaveis_obrigatorias(arquivo: Path) -> list[str]:
    if not arquivo.is_file():
        return []
    nomes = []
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        if linha.lstrip().startswith("#"):
            continue
        encontrada = RE_VARIAVEL.match(linha)
        if encontrada:
            nomes.append(encontrada.group(1))
    return sorted(set(nomes))


def diagnosticar(
    raiz: Path = RAIZ,
    *,
    ambiente: Mapping[str, str] | None = None,
    localizar: Callable[[str], str | None] = shutil.which,
    executar: Callable[[Sequence[str]], object] = _executar,
    versao_python: tuple[int, int, int] | None = None,
) -> list[str]:
    """Retorna problemas acionáveis; nunca inclui valores de ambiente."""
    problemas: list[str] = []
    env = os.environ if ambiente is None else ambiente

    for nome in ARQUIVOS_BASE:
        if not (raiz / nome).exists():
            problemas.append(f"falta {nome}; restaure o arquivo/diretório no repositório")

    python_atual = versao_python or sys.version_info[:3]
    if python_atual < PYTHON_MINIMO:
        problemas.append(
            f"Python {'.'.join(map(str, python_atual))}; instale Python >=3.12"
        )

    _checar_comando(
        [sys.executable, "-m", "unittest", "--help"],
        executar,
        problemas,
        "use o interpretador Python >=3.12 com unittest da biblioteca padrão",
    )

    uv = localizar("uv")
    if uv is None:
        problemas.append("uv não encontrado no PATH; instale uv 0.10.0")
    else:
        saida = _checar_comando([uv, "--version"], executar, problemas, "instale uv 0.10.0")
        if saida is not None and _versao(saida) != tuple(map(int, UV_VERSAO.split("."))):
            problemas.append(f"uv {saida}; use exatamente uv {UV_VERSAO}")

    node = localizar("node")
    if node is None:
        problemas.append("Node.js não encontrado no PATH; instale Node 24.x")
    else:
        saida = _checar_comando([node, "--version"], executar, problemas, "instale Node 24.x")
        versao = _versao(saida or "")
        if saida is not None and (versao is None or versao[0] != NODE_MAJOR):
            problemas.append(f"Node.js {saida}; use Node {NODE_MAJOR}.x")

    npm = localizar("npm")
    instrucao_npm = (
        f"instale npm {NPM_MAJOR}.x "
        f"(pin dos templates via packageManager: {NPM_PIN_TEMPLATES})"
    )
    if npm is None:
        problemas.append(f"npm não encontrado no PATH; {instrucao_npm}")
    else:
        saida = _checar_comando([npm, "--version"], executar, problemas, instrucao_npm)
        versao_npm = _versao(saida or "")
        if saida is not None and (versao_npm is None or versao_npm[0] != NPM_MAJOR):
            problemas.append(f"npm {saida}; {instrucao_npm}")

    git = localizar("git")
    if git is None:
        problemas.append("Git não encontrado no PATH; instale Git e disponibilize-o no PATH")
    else:
        _checar_comando([git, "--version"], executar, problemas, "reinstale Git e confira o PATH")

    if uv is not None:
        if not (raiz / ".venv").is_dir():
            problemas.append(
                "ambiente .venv não encontrado; execute uv sync --locked --extra dev"
            )
        else:
            for ferramenta, versao_esperada in FERRAMENTAS_PYTHON.items():
                saida = _checar_comando(
                    [
                        uv,
                        "run",
                        "--project",
                        str(raiz),
                        "--locked",
                        "--no-sync",
                        ferramenta,
                        "--version",
                    ],
                    executar,
                    problemas,
                    "execute uv sync --locked --extra dev",
                )
                if saida is not None and _versao(saida) != tuple(
                    map(int, versao_esperada.split("."))
                ):
                    problemas.append(
                        f"{ferramenta} {saida}; sincronize o ambiente com "
                        "uv sync --locked --extra dev"
                    )

    arquivo_env = raiz / ".env.example"
    if not arquivo_env.is_file():
        problemas.append(".env.example ausente; declare nele somente nomes de variáveis necessárias")
    else:
        try:
            obrigatorias = _variaveis_obrigatorias(arquivo_env)
        except (OSError, UnicodeError):
            problemas.append(".env.example não pôde ser lido; confira o arquivo e suas permissões")
        else:
            ausentes = [
                nome
                for nome in obrigatorias
                if not str(env.get(nome, "")).strip()
            ]
            if ausentes:
                problemas.append(
                    "variáveis obrigatórias ausentes: "
                    + ", ".join(ausentes)
                    + "; defina-as no ambiente sem compartilhar seus valores"
                )

    _diagnosticar_editor(raiz, problemas)
    return problemas


def _arquivos_validos(diretorio: Path, padrao: str = "**/*") -> list[Path]:
    """Lista arquivos regulares não vazios sob um diretório."""
    if not diretorio.is_dir():
        return []
    return sorted(
        caminho for caminho in diretorio.glob(padrao)
        if caminho.is_file() and caminho.stat().st_size > 0
    )


def _checar_json(caminho: Path, raiz: Path, problemas: list[str], instrucao: str):
    """Carrega JSON de configuração e informa erro de sintaxe sem expor conteúdo."""
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        problemas.append(f"falta {caminho.relative_to(raiz)}; {instrucao}")
    except (OSError, UnicodeError):
        problemas.append(f"não foi possível ler {caminho.relative_to(raiz)}; confira arquivo e permissões")
    except ValueError as erro:
        problemas.append(
            f"{caminho.relative_to(raiz)} contém JSON inválido "
            f"(linha {getattr(erro, 'lineno', '?')}, coluna {getattr(erro, 'colno', '?')}); "
            f"corrija a sintaxe JSON: {instrucao}"
        )
    return None


def _diagnosticar_editor(raiz: Path, problemas: list[str]) -> None:
    """Verifica integrações locais do Cursor e VS Code, sem executar hooks/MCP."""
    hook = raiz / ".githooks" / "pre-push"
    instalador = raiz / "scripts" / "instalar_hooks.sh"
    for caminho, rotulo in ((hook, ".githooks/pre-push"), (instalador, "scripts/instalar_hooks.sh")):
        if not caminho.is_file() or caminho.stat().st_size == 0:
            problemas.append(f"falta {rotulo}; restaure o arquivo versionado e revise sua proteção da main")
        elif not os.access(caminho, os.X_OK):
            problemas.append(f"{rotulo} sem permissão de execução; rode chmod +x {rotulo}")
    guardrails_path = raiz / ".github" / "hooks" / "guardrails.json"
    guardrails = _checar_json(
        guardrails_path, raiz, problemas,
        "restaure hooks.preToolUse e o comando .github/hooks/bloquear_segredo.py",
    )
    if guardrails is not None:
        hooks = guardrails.get("hooks") if isinstance(guardrails, dict) else None
        pre = hooks.get("preToolUse") if isinstance(hooks, dict) else None
        if not isinstance(guardrails, dict) or guardrails.get("version") != 1 or not isinstance(pre, list) or not pre:
            problemas.append(".github/hooks/guardrails.json: configure version=1 e hooks.preToolUse com ao menos um comando bash")
        if isinstance(hooks, dict):
            for evento, entradas in sorted(hooks.items()):
                if not isinstance(entradas, list):
                    problemas.append(f".github/hooks/guardrails.json: hooks.{evento} deve ser uma lista de comandos")
                    continue
                for entrada in entradas:
                    comando = entrada.get("bash") if isinstance(entrada, dict) else None
                    if not isinstance(comando, str) or not comando.strip():
                        problemas.append(f".github/hooks/guardrails.json: hooks.{evento} sem comando bash; configure o comando do hook")
                        continue
                    try:
                        tokens = shlex.split(comando)
                    except ValueError:
                        problemas.append(f".github/hooks/guardrails.json: comando bash inválido em hooks.{evento}; corrija as aspas do comando")
                        continue
                    alvos = [t for t in tokens[1:] if "/" in t and not t.startswith("-")]
                    for alvo in alvos:
                        if not (raiz / alvo).is_file():
                            problemas.append(f".github/hooks/guardrails.json referencia {alvo} ausente; restaure o script ou corrija o caminho bash")
    script_hook = raiz / ".github" / "hooks" / "bloquear_segredo.py"
    if not script_hook.is_file() or script_hook.stat().st_size == 0:
        problemas.append("falta .github/hooks/bloquear_segredo.py; restaure o hook de proteção referenciado por guardrails.json")

    categorias = (
        (".cursor/rules", "regras", "adicione ao menos um arquivo .mdc não vazio em .cursor/rules/"),
        (".github/prompts", "prompts", "adicione ao menos um arquivo .prompt.md não vazio em .github/prompts/"),
        (".github/agents", "agentes GitHub", "adicione ao menos um arquivo .agent.md não vazio em .github/agents/"),
        ("agents", "agentes do núcleo", "adicione ao menos um arquivo .md não vazio em agents/"),
    )
    for relativo, rotulo, correcao in categorias:
        pasta = raiz / relativo
        padrao = "**/*.mdc" if relativo.endswith("rules") else (
            "**/*.prompt.md" if relativo.endswith("prompts") else (
                "**/*.agent.md" if relativo.endswith(".agents") else "**/*.md"
            )
        )
        if not _arquivos_validos(pasta, padrao):
            problemas.append(f"sem arquivos válidos para {rotulo} em {relativo}; {correcao}")

    mcp_path = raiz / ".vscode" / "mcp.json"
    mcp = _checar_json(
        mcp_path, raiz, problemas,
        "crie .vscode/mcp.json com objeto raiz e propriedade servers (objeto)",
    )
    if mcp is not None:
        servidores = mcp.get("servers") if isinstance(mcp, dict) else None
        if not isinstance(servidores, dict):
            problemas.append('.vscode/mcp.json: configure um objeto JSON raiz com servers como objeto; exemplo mínimo: {"servers": {}}')
        else:
            for nome, config in sorted(servidores.items()):
                valido = isinstance(config, dict) and any(
                    isinstance(config.get(chave), str) and config[chave].strip()
                    for chave in ("command", "url")
                )
                if not valido:
                    problemas.append(
                        f".vscode/mcp.json: servidor MCP {nome!r} inválido; "
                        "configure um objeto com command (stdio) ou url (http) não vazio"
                    )


def main() -> int:
    problemas = diagnosticar()
    if problemas:
        print("\n".join(f"- {problema}" for problema in problemas))
        return 1
    print("ambiente ok: toolchain, ferramentas e variáveis obrigatórias")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
