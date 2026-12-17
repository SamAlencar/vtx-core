"""VTX-062: valida `.cursor/environment.json` (ambiente de agente de nuvem).

Política pura e fail-closed sobre o schema oficial do Cursor
(https://www.cursor.com/schemas/environment.schema.json, conferido em
2026-12-16), em dois perfis exatos: ``vtx-core`` (núcleo Python, egress só
para os índices PyPI) e ``web-next`` (template de produto Node do med-hub,
egress só para o registro npm). Nos dois, o ambiente instala só
dependências travadas pelo lockfile, não liga MCP (decisão de MCP vazio,
VTX-282) e nunca carrega segredo embutido. Segredo, se um dia for
necessário, entra pelo cofre do provedor referenciado só pelo nome — nunca
como valor neste arquivo. Erros nunca ecoam o valor recusado.

Uso: ``python scripts/validar_ambiente_nuvem.py [caminho] [--perfil PERFIL]``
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
# Comandos exatos da política por perfil: qualquer variação (echo do pin,
# pacote ou índice extra, sufixo arbitrário após o install) é recusada.
_PRODUTO_NODE = {
    "baseInstall": 'test "$(node --version | cut -d. -f1)" = "v24" && npm --version',
    "install": "npm ci && npm run typecheck && npm test",
    "egress": frozenset({"registry.npmjs.org"}),
    "rotulo_base": "a conferência fail-closed do Node 24 da imagem base",
    "rotulo_install": "npm ci pelo lockfile com typecheck e testes",
    "rotulo_egress": "exatamente registry.npmjs.org",
}
PERFIS = {
    "vtx-core": {
        "name": "vtx-core",
        "baseInstall": "python3 -m pip install --user uv==0.10.0",
        "install": (
            "uv sync --locked --extra dev && uv run --locked python -m "
            "unittest discover -s tests -p test_ambiente_nuvem.py"
        ),
        "egress": frozenset({"pypi.org", "files.pythonhosted.org"}),
        "rotulo_base": "a instalação do uv==0.10.0 (mesma versão do CI)",
        "rotulo_install": "a sincronização pelo lockfile com o smoke test",
        "rotulo_egress": "exatamente pypi.org e files.pythonhosted.org",
    },
    # Template de produto (med-hub): Node 24 é pré-condição da imagem base
    # (engines/.nvmrc do template); sem ele o baseInstall falha fechado em
    # vez de baixar runtime fora da lista de egress. O install prova
    # typecheck/testes do CI web sem e2e (Playwright baixa navegador
    # de domínio fora da lista; e2e segue no CI do GitHub).
    "web-next": {
        "name": "web-next",
        **_PRODUTO_NODE,
    },
    # Produto real (SamAlencar/4medco-med-hub): cópia do template com o
    # name do repositório; install/egress idênticos ao perfil web-next.
    "med-hub": {
        "name": "4medco-med-hub",
        **_PRODUTO_NODE,
    },
}
EGRESS_PERMITIDO = PERFIS["vtx-core"]["egress"]
BASE_INSTALL = PERFIS["vtx-core"]["baseInstall"]
INSTALL = PERFIS["vtx-core"]["install"]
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
    (re.compile(r"\b(curl|wget)\b"), "download por curl/wget (só o gerenciador usa o índice)"),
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


def validar_ambiente(dados: object, perfil: str = "vtx-core") -> list[str]:
    """Retorna a lista de erros; vazia significa ambiente aceito."""
    if perfil not in PERFIS:
        return ["perfil desconhecido (use vtx-core, web-next ou med-hub)"]
    politica = PERFIS[perfil]
    if not isinstance(dados, dict):
        return ["environment.json: raiz deve ser um objeto JSON"]
    erros: list[str] = []
    desconhecidos = set(dados) - CAMPOS_PERMITIDOS
    if desconhecidos:
        # Nomes de campo recusados não são ecoados (podem carregar segredo).
        erros.append(
            f"campos fora da política: {len(desconhecidos)} campo(s) recusado(s)"
        )
    if dados.get("$schema") != SCHEMA_OFICIAL:
        erros.append("$schema: deve apontar para o schema oficial do Cursor")
    if dados.get("name") != politica["name"]:
        erros.append(f"name: deve ser {politica['name']} (perfil {perfil})")
    if dados.get("platform") != "ubuntu":
        erros.append("platform: somente ubuntu neste repositório")
    for campo in _COMANDOS:
        if campo in dados:
            erros.extend(_erros_comando(campo, dados[campo]))
    if dados.get("baseInstall") != politica["baseInstall"]:
        erros.append(
            f"baseInstall: deve ser exatamente {politica['rotulo_base']}, "
            "sem pacote ou índice extra"
        )
    if dados.get("install") != politica["install"]:
        erros.append(
            f"install: deve ser exatamente {politica['rotulo_install']}, "
            "sem sufixo arbitrário"
        )
    if "start" in dados:
        erros.append("start: ausente; nenhum perfil mantém processo longo")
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
        if set(map(str, egress)) != politica["egress"]:
            erros.append(f"egressAllowlist: {politica['rotulo_egress']}")
    if dados.get("enable_testing") is not False:
        erros.append("enable_testing: deve ser false (sem computer use)")
    terminais = dados.get("terminals", [])
    if terminais != []:
        erros.append("terminals: nenhum perfil mantém processo longo; deve ficar vazio")
    return erros


def main(argv: list[str] | None = None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    perfil = "vtx-core"
    if args.count("--perfil") > 1:
        print("ambiente de nuvem inválido: --perfil repetido")
        return 2
    if "--perfil" in args:
        indice = args.index("--perfil")
        if indice + 1 >= len(args):
            print("ambiente de nuvem inválido: --perfil exige um valor")
            return 2
        perfil = args[indice + 1]
        del args[indice : indice + 2]
    if len(args) > 1 or (args and args[0].startswith("-")):
        # Argumento extra/desconhecido falha fechado, sem ecoar o valor.
        print("ambiente de nuvem inválido: uso [caminho] [--perfil PERFIL]")
        return 2
    caminho = Path(args[0]) if args else Path(".cursor/environment.json")
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        print(f"ambiente de nuvem inválido: não foi possível ler {caminho}")
        return 2
    erros = validar_ambiente(dados, perfil)
    if erros:
        for erro in erros:
            print(f"ambiente de nuvem inválido: {erro}")
        return 1
    print(
        f"ambiente de nuvem válido ({perfil}): install travado, "
        "MCP desligado, egress mínimo"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
