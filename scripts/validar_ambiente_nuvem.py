"""VTX-062: valida `.cursor/environment.json` (ambiente de agente de nuvem).

Política pura e fail-closed do vtx-core sobre o schema oficial do Cursor
(https://www.cursor.com/schemas/environment.schema.json, conferido em
2026-12-16): o ambiente do núcleo instala só dependências travadas pelo
lockfile, não liga MCP (decisão de MCP vazio, VTX-282), restringe o egress
aos índices de pacotes Python e nunca carrega segredo embutido. Segredo, se
um dia for necessário, entra pelo cofre do provedor referenciado só pelo
nome — nunca como valor neste arquivo. Erros nunca ecoam o valor recusado.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SCHEMA_OFICIAL = "https://www.cursor.com/schemas/environment.schema.json"
CAMPOS_PERMITIDOS = frozenset(
    {
        "$schema",
        "name",
        "platform",
        "baseInstall",
        "install",
        "start",
        "terminals",
        "disableAllMcpServers",
        "egressMode",
        "egressAllowlist",
        "enable_testing",
    }
)
EGRESS_PERMITIDO = frozenset({"pypi.org", "files.pythonhosted.org"})
# Comandos exatos da política: qualquer variação (echo do pin, pacote ou
# índice extra, sufixo arbitrário após o install) é recusada.
BASE_INSTALL = "python3 -m pip install --user uv==0.10.0"
INSTALL = (
    "uv sync --locked --extra dev && uv run --locked python -m unittest "
    "discover -s tests -p test_ambiente_nuvem.py"
)
_COMANDOS = ("baseInstall", "install", "start")
# Padrões de segredo e de comando perigoso recusados em qualquer comando.
# Os valores casados nunca são ecoados nas mensagens de erro.
_PROIBIDOS = (
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "token do GitHub embutido"),
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "chave de API embutida"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "chave de nuvem embutida"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "chave privada embutida"),
    (
        re.compile(r"(?i)\b[A-Z0-9_]*(TOKEN|SECRET|PASSWORD|API_KEY)\s*=\s*\S+"),
        "segredo atribuído em comando",
    ),
    (re.compile(r"https://[^/\s:@]+:[^/\s@]+@"), "credencial embutida em URL"),
    (re.compile(r"\b(curl|wget)\b"), "download por curl/wget (só uv/pip usam os índices)"),
    (re.compile(r"\bsudo\b"), "sudo em comando do ambiente"),
    (re.compile(r"\brm\s+-[a-z]*r"), "remoção recursiva"),
    (re.compile(r"\bchmod\s+(-R\s+)?777\b"), "chmod 777"),
    (re.compile(r"\bgit\b[^&|;]*\bpush\b"), "git push no ambiente (integração é pelo PR revisado)"),
    (re.compile(r"\bgh\b[^&|;]*\bpr\s+merge\b"), "merge no ambiente (revisor distinto mescla)"),
    (re.compile(r"\b(python3?|bash|sh)\s+-c\b"), "código inline via -c"),
    (re.compile(r"--break-system-packages"), "pip fora do ambiente isolado"),
    (re.compile(r"\beval\s"), "eval em comando do ambiente"),
)


def _erros_comando(campo: str, valor: object) -> list[str]:
    if not isinstance(valor, str) or not valor.strip():
        return [f"{campo}: deve ser texto não vazio"]
    return [
        f"{campo}: {motivo} recusado"
        for padrao, motivo in _PROIBIDOS
        if padrao.search(valor)
    ]


def validar_ambiente(dados: object) -> list[str]:
    """Retorna a lista de erros; vazia significa ambiente aceito."""
    if not isinstance(dados, dict):
        return ["environment.json: raiz deve ser um objeto JSON"]
    erros: list[str] = []
    desconhecidos = sorted(set(dados) - CAMPOS_PERMITIDOS)
    if desconhecidos:
        erros.append(
            "campos fora da política do vtx-core: " + ", ".join(desconhecidos)
        )
    if dados.get("$schema") != SCHEMA_OFICIAL:
        erros.append("$schema: deve apontar para o schema oficial do Cursor")
    if dados.get("name") != "vtx-core":
        erros.append("name: deve ser vtx-core (ambiente deste repositório)")
    if dados.get("platform") != "ubuntu":
        erros.append("platform: somente ubuntu neste repositório")
    for campo in _COMANDOS:
        if campo in dados:
            erros.extend(_erros_comando(campo, dados[campo]))
    if dados.get("baseInstall") != BASE_INSTALL:
        erros.append(
            "baseInstall: deve ser exatamente a instalação do uv==0.10.0 "
            "(mesma versão do CI), sem pacote ou índice extra"
        )
    if dados.get("install") != INSTALL:
        erros.append(
            "install: deve ser exatamente a sincronização pelo lockfile "
            "com o smoke test, sem sufixo arbitrário"
        )
    if "start" in dados:
        erros.append("start: ausente; o núcleo não mantém processo longo")
    if dados.get("disableAllMcpServers") is not True:
        erros.append("disableAllMcpServers: deve ser true (MCP vazio, VTX-282)")
    if dados.get("egressMode") != "network_settings_only":
        erros.append("egressMode: deve ser network_settings_only")
    egress = dados.get("egressAllowlist")
    if not isinstance(egress, list) or not egress:
        erros.append("egressAllowlist: lista não vazia obrigatória")
    else:
        if len(set(map(str, egress))) != len(egress):
            erros.append("egressAllowlist: domínio duplicado")
        if set(map(str, egress)) != EGRESS_PERMITIDO:
            erros.append(
                "egressAllowlist: exatamente pypi.org e files.pythonhosted.org"
            )
    if dados.get("enable_testing") is not False:
        erros.append("enable_testing: deve ser false (sem computer use no núcleo)")
    terminais = dados.get("terminals", [])
    if terminais != []:
        erros.append("terminals: o núcleo não mantém processo longo; deve ficar vazio")
    return erros


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    caminho = Path(args[0]) if args else Path(".cursor/environment.json")
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        print(f"ambiente de nuvem inválido: não foi possível ler {caminho}")
        return 2
    erros = validar_ambiente(dados)
    if erros:
        for erro in erros:
            print(f"ambiente de nuvem inválido: {erro}")
        return 1
    print("ambiente de nuvem válido: install travado, MCP desligado, egress mínimo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
