"""VTX-062: valida `.cursor/environment.json` (ambiente de agente de nuvem).

Política pura e fail-closed sobre o schema oficial do Cursor
(https://www.cursor.com/schemas/environment.schema.json, conferido em
2026-12-16), em dois perfis exatos: ``vtx-core`` (núcleo Python, egress só
para os índices PyPI) e ``web-next`` (template de produto Node do med-hub,
egress só para o registro npm). Nos dois, o ambiente instala só
dependências travadas pelo lockfile, não liga MCP (decisão de MCP vazio,
VTX-282) e nunca carrega segredo embutido. Segredo, se um dia for
necessário, entra pelo cofre do provedor referenciado só pelo nome — nunca
como valor neste arquivo. Erros nunca ecoam o valor recusado nem o
caminho informado. A leitura pela CLI é estrita: arquivo regular de até
64 KiB, UTF-8 válido, sem chave JSON duplicada em nenhum objeto e sem
constante não JSON (``NaN``/``Infinity``) — outro parser não pode ler
um valor diferente do validado.

Uso: ``python scripts/validar_ambiente_nuvem.py [caminho] [--perfil PERFIL]``
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SCHEMA_OFICIAL = "https://www.cursor.com/schemas/environment.schema.json"
TAMANHO_MAXIMO_BYTES = 64 * 1024
_TAMANHO_MAXIMO_COMANDO = 4096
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
    # Tipo exato: subclasse de str com igualdade forjada não passa, e
    # comando gigante é recusado antes de qualquer varredura por padrão.
    if type(valor) is not str or not valor.strip():
        return [f"{campo}: deve ser texto não vazio"]
    if len(valor) > _TAMANHO_MAXIMO_COMANDO:
        return [f"{campo}: comando acima do tamanho da política"]
    return [
        f"{campo}: {motivo} recusado"
        for padrao, motivo in _PROIBIDOS
        if padrao.search(valor)
    ]


def _texto_exato(dados: dict, campo: str, esperado: str) -> bool:
    valor = dados.get(campo)
    return type(valor) is str and valor == esperado


def validar_ambiente(dados: object, perfil: str = "vtx-core") -> list[str]:
    """Retorna a lista de erros; vazia significa ambiente aceito."""
    if type(perfil) is not str or perfil not in PERFIS:
        return ["perfil desconhecido (use vtx-core, web-next ou med-hub)"]
    politica = PERFIS[perfil]
    # Tipo exato: subclasse de dict com get divergente não troca o valor
    # entre a validação e o uso; JSON válido sempre produz dict exato.
    if type(dados) is not dict:
        return ["environment.json: raiz deve ser um objeto JSON"]
    erros: list[str] = []
    desconhecidos = {
        chave
        for chave in dados
        if type(chave) is not str or chave not in CAMPOS_PERMITIDOS
    }
    if desconhecidos:
        # Nomes de campo recusados não são ecoados (podem carregar segredo).
        erros.append(
            f"campos fora da política: {len(desconhecidos)} campo(s) recusado(s)"
        )
    if not _texto_exato(dados, "$schema", SCHEMA_OFICIAL):
        erros.append("$schema: deve apontar para o schema oficial do Cursor")
    if not _texto_exato(dados, "name", politica["name"]):
        erros.append(f"name: deve ser {politica['name']} (perfil {perfil})")
    if not _texto_exato(dados, "platform", "ubuntu"):
        erros.append("platform: somente ubuntu neste repositório")
    for campo in _COMANDOS:
        if campo in dados:
            erros.extend(_erros_comando(campo, dados[campo]))
    if not _texto_exato(dados, "baseInstall", politica["baseInstall"]):
        erros.append(
            f"baseInstall: deve ser exatamente {politica['rotulo_base']}, "
            "sem pacote ou índice extra"
        )
    if not _texto_exato(dados, "install", politica["install"]):
        erros.append(
            f"install: deve ser exatamente {politica['rotulo_install']}, "
            "sem sufixo arbitrário"
        )
    if "start" in dados:
        erros.append("start: ausente; nenhum perfil mantém processo longo")
    if dados.get("disableAllMcpServers") is not True:
        erros.append("disableAllMcpServers: deve ser true (MCP vazio, VTX-282)")
    if not _texto_exato(dados, "egressMode", "network_settings_only"):
        erros.append("egressMode: deve ser network_settings_only")
    egress = dados.get("egressAllowlist")
    if (
        type(egress) is not list
        or not egress
        or any(type(dominio) is not str for dominio in egress)
    ):
        erros.append("egressAllowlist: lista não vazia obrigatória")
    else:
        if len(set(egress)) != len(egress):
            erros.append("egressAllowlist: domínio duplicado")
        if set(egress) != politica["egress"]:
            erros.append(f"egressAllowlist: {politica['rotulo_egress']}")
    if dados.get("enable_testing") is not False:
        erros.append("enable_testing: deve ser false (sem computer use)")
    terminais = dados.get("terminals", [])
    if type(terminais) is not list or terminais != []:
        erros.append("terminals: nenhum perfil mantém processo longo; deve ficar vazio")
    return erros


def _objeto_sem_duplicadas(pares: list) -> dict:
    objeto: dict = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("chave JSON duplicada")
        objeto[chave] = valor
    return objeto


def _constante_invalida(_valor: str) -> object:
    raise ValueError("constante não JSON")


def _ler_ambiente(caminho: Path) -> object:
    """Lê o arquivo com teto de tamanho e JSON estrito, sem ecoar nada."""
    # Link simbólico não é arquivo regular: o conteúdo validado pode
    # divergir do arquivo que o provedor lê no repositório.
    if caminho.is_symlink() or not caminho.is_file():
        raise OSError("não é arquivo regular")
    with caminho.open("rb") as arquivo:
        conteudo = arquivo.read(TAMANHO_MAXIMO_BYTES + 1)
    if len(conteudo) > TAMANHO_MAXIMO_BYTES:
        raise ValueError("arquivo acima do tamanho da política")
    return json.loads(
        conteudo.decode("utf-8"),
        object_pairs_hook=_objeto_sem_duplicadas,
        parse_constant=_constante_invalida,
    )


def main(argv: list[str] | None = None) -> int:
    if argv is not None and type(argv) not in (list, tuple):
        print("ambiente de nuvem inválido: uso [caminho] [--perfil PERFIL]")
        return 2
    args = list(argv if argv is not None else sys.argv[1:])
    if any(type(argumento) is not str for argumento in args):
        print("ambiente de nuvem inválido: uso [caminho] [--perfil PERFIL]")
        return 2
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
        dados = _ler_ambiente(caminho)
    except (OSError, ValueError, RecursionError):
        # Sem ecoar o caminho: ele pode carregar valor sensível.
        print("ambiente de nuvem inválido: não foi possível ler o arquivo")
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
