#!/usr/bin/env python3
"""Auditoria contínua somente-leitura das superfícies públicas (VTX-302).

Inventaria, pela API do GitHub, os nove repositórios públicos do owner
SamAlencar (inventário completo do owner em 2026-12-16, VTX-302):
visibilidade, branch padrão protegida, branches, workflows, releases,
artefatos, runs, Pages e o estado de secret scanning, code scanning e
Dependabot alerts. Com ``--amostra-artefatos``/``--amostra-logs``, baixa os
artefatos mais recentes e a cauda dos logs dos runs mais recentes e conta
padrões sensíveis, sem nunca imprimir nem gravar o valor encontrado: a
saída traz apenas contagens, tipos de alerta e localização (repositório,
artefato, run, job).

Somente leitura: nenhum endpoint de escrita é chamado e nenhuma
visibilidade, permissão ou publicação é alterada. O token, quando
presente, vem de ``GH_TOKEN`` ou ``GITHUB_TOKEN`` e nunca é impresso.
Sem token (ou com token sem alcance nos outros repositórios), os
endpoints inacessíveis viram lacunas nomeadas no relatório, não falha
silenciosa nem alegação de ausência.

Saída 0 = sem achado confirmado; 1 = achado confirmado (alerta de secret
scanning aberto ou padrão de token/chave/CPF/atribuição não mascarada na
amostra); 2 = erro de uso. Lacunas conhecidas (secret scanning
desabilitado, endpoint de alertas sem permissão, entrada de artefato não
inspecionada) são listadas e não mudam o código de saída: habilitá-las é
decisão administrativa (A2) do Samuel. Lacuna nunca é ausência: endpoint
que respondeu erro aparece em ``lacunas`` mesmo com o run verde.
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import os
import re
import sys
import tarfile
import urllib.error
import urllib.request
import zipfile
import zlib

REPOSITORIOS_PADRAO = (
    "SamAlencar/vtx-core",
    "SamAlencar/painel-central",
    "SamAlencar/vtx-acompanhamento",
    "SamAlencar/plataforma-projetos",
    "SamAlencar/4medco-med-hub",
    "SamAlencar/acestep-runpod",
    "SamAlencar/percept-drive",
    "SamAlencar/pub-policy",
    "SamAlencar/tek-token",
)
API = "https://api.github.com"
LIMITE_ENTRADA_BYTES = 5_000_000
LIMITE_GZIP_BYTES = 20_000_000
LINHAS_LOG = 400

PADROES = {
    "token_github": re.compile(
        r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"
        r"|\bgithub_pat_[A-Za-z0-9_]{20,}\b"
    ),
    "chave_aws": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "chave_privada": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "bearer": re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{16,}"),
    "cpf": re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    "email": re.compile(r"(?i)[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}"),
}
# Atribuição secret/token/senha: separa valor mascarado (***) do restante.
ATRIBUICAO = re.compile(
    r"(?i)\b(?:api[_-]?key|secret|senha|password|token)\b\s*[:=]\s*(\S+)"
)
# Padrões que, na amostra, são achado confirmado (e-mail pode ser público
# por origem, como metadado de mantenedor em SBOM: só conta).
PADROES_ACHADO = (
    "token_github",
    "chave_aws",
    "chave_privada",
    "bearer",
    "cpf",
    "atribuicao_nao_mascarada",
)
# Valores de atribuição que não são segredo: referência a segredo/variável,
# placeholder documentado ou literal vazio/booleano. Qualquer outro valor
# com 8+ caracteres conta como atribuição não mascarada (achado).
# Placeholder só mascara como valor inteiro ou prefixo delimitado: marca
# embutida num valor maior (``abc-true-xyz``, ``minhaexamplechave``) não
# esconde atribuição real (correção do revisor, fail-closed).
_PLACEHOLDER_PREFIXO = re.compile(
    r"^(?:example|exemplo|placeholder|redacted|masked|mascarado|changeme|"
    r"x{4,})(?:[^a-z0-9]|$)"
)
_LITERAIS_MASCARADOS = frozenset({"null", "none", "false", "true"})
_REFERENCIA = re.compile(r"^\$(?:\{\{?)?[A-Z_][A-Z0-9_.]*\}?$|^\$\{\{$")
PROFUNDIDADE_MAXIMA = 3


def contar_padroes(texto: str) -> dict[str, int]:
    """Conta padrões sensíveis sem devolver nenhum trecho do texto."""
    contagens = {nome: len(padrao.findall(texto)) for nome, padrao in PADROES.items()}
    valores = ATRIBUICAO.findall(texto)
    contagens["atribuicao_mascarada"] = 0
    contagens["atribuicao_nao_mascarada"] = 0
    for valor in valores:
        limpo = valor.strip("\"',;")
        baixo = limpo.lower()
        if (
            "***" in limpo
            or baixo in _LITERAIS_MASCARADOS
            or baixo.startswith("secrets.")
            or _PLACEHOLDER_PREFIXO.match(baixo)
            or _REFERENCIA.match(limpo)
            or (limpo.startswith("<") and limpo.endswith(">"))
        ):
            contagens["atribuicao_mascarada"] += 1
        elif len(limpo) >= 8:
            contagens["atribuicao_nao_mascarada"] += 1
    return contagens


def _somar(destino: dict[str, int], origem: dict[str, int]) -> None:
    for chave, valor in origem.items():
        destino[chave] = destino.get(chave, 0) + valor


def _eh_arquivo_aninhado(nome: str) -> bool:
    baixo = nome.lower()
    return baixo.endswith((".zip", ".tar", ".tar.gz", ".tgz", ".gz"))


def _escanear_conteudo(
    nome: str, conteudo: bytes, profundidade: int
) -> tuple[list[str], dict[str, int], list[str]]:
    """Escaneia um conteúdo, descendo em arquivos aninhados com teto.

    Entrada não inspecionada (teto de profundidade, formato ilegível)
    vira lacuna nomeada, nunca ausência alegada.
    """
    if not _eh_arquivo_aninhado(nome):
        return [], contar_padroes(conteudo.decode("utf-8", "ignore")), []
    if profundidade >= PROFUNDIDADE_MAXIMA:
        return [], {}, [f"{nome}: arquivo aninhado além do teto de profundidade"]
    baixo = nome.lower()
    if baixo.endswith(".zip"):
        try:
            return escanear_zip(conteudo, profundidade + 1)
        except (zipfile.BadZipFile, EOFError, OSError, zlib.error):
            return [], {}, [f"{nome}: zip aninhado ilegível"]
    if baixo.endswith(".gz") and not baixo.endswith((".tar.gz", ".tgz")):
        return _escanear_gzip(conteudo, profundidade + 1)
    return _escanear_tar(conteudo, profundidade + 1)


def _escanear_gzip(
    dados: bytes, profundidade: int = 0
) -> tuple[list[str], dict[str, int], list[str]]:
    lacunas: list[str] = []
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(dados)) as arquivo_gz:
            conteudo = arquivo_gz.read(LIMITE_GZIP_BYTES + 1)
    except (EOFError, OSError, zlib.error):
        return ["(gzip)"], {}, ["gzip ilegível ou truncado"]
    if len(conteudo) > LIMITE_GZIP_BYTES:
        lacunas.append(
            f"gzip acima de {LIMITE_GZIP_BYTES} bytes: cauda não inspecionada"
        )
        conteudo = conteudo[:LIMITE_GZIP_BYTES]
    # O conteúdo descomprimido pode ser um tar sem nome (.dockerbuild):
    # com assinatura tar, escaneia membro a membro (sem dupla contagem
    # do texto bruto); senão, contagem textual do conteúdo.
    if tarfile.is_tarfile(io.BytesIO(conteudo)):
        nomes, contagens, internas = _escanear_tar(conteudo, profundidade)
    else:
        nomes, contagens, internas = _escanear_conteudo(
            "(gzip)", conteudo, profundidade
        )
    return ["(gzip)", *nomes], contagens, [*lacunas, *internas]


def escanear_zip(
    dados: bytes, profundidade: int = 0
) -> tuple[list[str], dict[str, int], list[str]]:
    """Nomes das entradas, contagens de padrões e lacunas da inspeção.

    Artefato que não é ZIP mas é gzip (ex.: ``.dockerbuild`` do
    acestep-runpod, VTX-302) é descomprimido com teto e escaneado.
    Entrada duplicada é lida pelo ``ZipInfo`` (ler pelo nome devolveria
    só a última e esconderia a primeira), arquivo aninhado
    (``.zip``/``.tar``/``.tar.gz``/``.tgz``/``.gz``, caixa ignorada) é aberto com
    teto de profundidade, e entrada acima do teto ou ilegível vira
    lacuna nomeada. Outro formato levanta ``zipfile.BadZipFile`` e vira
    lacuna nomeada no chamador, nunca ausência alegada.
    """
    if dados[:2] == b"\x1f\x8b":
        return _escanear_gzip(dados)
    nomes: list[str] = []
    contagens: dict[str, int] = {}
    lacunas: list[str] = []
    with zipfile.ZipFile(io.BytesIO(dados)) as arquivo:
        for info in arquivo.infolist():
            nomes.append(info.filename)
            if info.is_dir():
                continue
            if info.file_size > LIMITE_ENTRADA_BYTES:
                lacunas.append(
                    f"{info.filename}: {info.file_size} bytes acima do teto "
                    f"de {LIMITE_ENTRADA_BYTES}, conteúdo não inspecionado"
                )
                continue
            try:
                conteudo = arquivo.read(info)
            except (
                zipfile.BadZipFile,
                EOFError,
                OSError,
                RuntimeError,
                NotImplementedError,
                zlib.error,
            ):
                lacunas.append(f"{info.filename}: entrada ilegível")
                continue
            nomes_int, contagens_int, lacunas_int = _escanear_conteudo(
                info.filename, conteudo, profundidade
            )
            nomes.extend(nomes_int)
            _somar(contagens, contagens_int)
            lacunas.extend(lacunas_int)
    return nomes, contagens, lacunas


def _escanear_tar(
    dados: bytes, profundidade: int = 0
) -> tuple[list[str], dict[str, int], list[str]]:
    nomes: list[str] = []
    contagens: dict[str, int] = {}
    lacunas: list[str] = []
    try:
        with tarfile.open(fileobj=io.BytesIO(dados), mode="r:*") as arquivo:
            for membro in arquivo.getmembers():
                nomes.append(membro.name)
                if not membro.isfile():
                    continue
                if membro.size > LIMITE_ENTRADA_BYTES:
                    lacunas.append(
                        f"{membro.name}: {membro.size} bytes acima do teto "
                        f"de {LIMITE_ENTRADA_BYTES}, conteúdo não inspecionado"
                    )
                    continue
                extraido = arquivo.extractfile(membro)
                if extraido is None:
                    lacunas.append(f"{membro.name}: membro ilegível")
                    continue
                nomes_int, contagens_int, lacunas_int = _escanear_conteudo(
                    membro.name, extraido.read(), profundidade
                )
                nomes.extend(nomes_int)
                _somar(contagens, contagens_int)
                lacunas.extend(lacunas_int)
    except (tarfile.TarError, EOFError, OSError, zlib.error):
        lacunas.append("tar ilegível ou truncado: só contagem textual bruta")
        _somar(contagens, contar_padroes(dados.decode("utf-8", "ignore")))
    return nomes, contagens, lacunas


class ClienteGitHub:
    """Cliente somente-leitura da API; o token nunca aparece na saída."""

    def __init__(self, token: str | None = None) -> None:
        self._token = token

    def _requisicao(self, url: str) -> urllib.request.Request:
        pedido = urllib.request.Request(url, method="GET")
        pedido.add_header("Accept", "application/vnd.github+json")
        pedido.add_header("X-GitHub-Api-Version", "2022-11-28")
        if self._token:
            pedido.add_header("Authorization", f"Bearer {self._token}")
        return pedido

    def get(self, caminho: str) -> tuple[int, object]:
        try:
            with urllib.request.urlopen(
                self._requisicao(f"{API}{caminho}"), timeout=60
            ) as resposta:
                return resposta.status, json.loads(resposta.read() or b"{}")
        except urllib.error.HTTPError as erro:
            return erro.code, {}
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            return 0, {}

    def paged(self, caminho: str, chave: str | None = None) -> tuple[int, list]:
        itens: list = []
        pagina = 1
        while pagina <= 20:
            separador = "&" if "?" in caminho else "?"
            status, dados = self.get(
                f"{caminho}{separador}per_page=100&page={pagina}"
            )
            if status != 200:
                return status, itens
            lote = dados.get(chave, []) if chave and isinstance(dados, dict) else dados
            if not isinstance(lote, list):
                return status, itens
            itens.extend(lote)
            if len(lote) < 100:
                return 200, itens
            pagina += 1
        return 200, itens

    def get_bytes(self, caminho: str) -> tuple[int, bytes]:
        """Baixa bytes (zip de artefato/log); redirect sem o token."""
        class _SemRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args: object) -> None:
                return None

        try:
            with urllib.request.build_opener(_SemRedirect()).open(
                self._requisicao(f"{API}{caminho}"), timeout=60
            ) as resposta:
                return resposta.status, resposta.read()
        except urllib.error.HTTPError as erro:
            local = erro.headers.get("Location") if erro.headers else None
            if erro.code in (301, 302, 303, 307, 308) and local:
                try:
                    with urllib.request.urlopen(local, timeout=60) as resposta:
                        return resposta.status, resposta.read()
                except (urllib.error.URLError, TimeoutError):
                    return 0, b""
            return erro.code, b""
        except (urllib.error.URLError, TimeoutError):
            return 0, b""


def _alertas(cliente: ClienteGitHub, base: str, rota: str) -> dict:
    """Contagem/tipos de alertas abertos; valor de segredo nunca sai."""
    status, alertas = cliente.paged(f"{base}{rota}?state=open")
    resultado: dict = {
        "status": status,
        "abertos": len(alertas) if status == 200 else None,
    }
    if status == 200 and "secret-scanning" in rota:
        resultado["tipos"] = sorted(
            {
                str(a.get("secret_type_display_name") or a.get("secret_type"))
                for a in alertas
                if isinstance(a, dict)
            }
        )
    return resultado


def auditar_repositorio(
    cliente: ClienteGitHub,
    repositorio: str,
    amostra_artefatos: int = 1,
    amostra_logs: int = 1,
) -> dict:
    base = f"/repos/{repositorio}"
    lacunas: list[str] = []
    achados: list[str] = []

    status, repo = cliente.get(base)
    if status != 200 or not isinstance(repo, dict):
        return {
            "repositorio": repositorio,
            "lacunas": [f"repositório inacessível (HTTP {status})"],
            "achados": [],
        }
    analise = repo.get("security_and_analysis") or {}
    resultado: dict = {
        "repositorio": repositorio,
        "visibilidade": repo.get("visibility"),
        "branch_padrao": repo.get("default_branch"),
        "pages": bool(repo.get("has_pages")),
        "secret_scanning": (analise.get("secret_scanning") or {}).get("status"),
        "push_protection": (
            analise.get("secret_scanning_push_protection") or {}
        ).get("status"),
    }

    status, branches = cliente.paged(f"{base}/branches")
    resultado["branches"] = len(branches) if status == 200 else None
    if status != 200:
        lacunas.append(f"branches inacessíveis (HTTP {status})")
    padrao = next(
        (b for b in branches if b.get("name") == repo.get("default_branch")), None
    )
    resultado["branch_padrao_protegida"] = (
        bool(padrao.get("protected")) if padrao else None
    )
    if status == 200 and padrao is None:
        lacunas.append("branch padrão ausente da listagem de branches")

    status, workflows = cliente.paged(f"{base}/actions/workflows", "workflows")
    resultado["workflows"] = (
        [
            {"nome": w.get("name"), "caminho": w.get("path"), "estado": w.get("state")}
            for w in workflows
        ]
        if status == 200
        else None
    )
    if status != 200:
        lacunas.append(f"workflows inacessíveis (HTTP {status})")

    status, releases = cliente.paged(f"{base}/releases")
    resultado["releases"] = len(releases) if status == 200 else None
    if status != 200:
        lacunas.append(f"releases inacessíveis (HTTP {status})")

    status_artefatos, artefatos = cliente.paged(f"{base}/actions/artifacts", "artifacts")
    if status_artefatos == 200:
        resultado["artefatos"] = {
            "total": len(artefatos),
            "bytes": sum(a.get("size_in_bytes", 0) for a in artefatos),
            "expirados": sum(1 for a in artefatos if a.get("expired")),
        }
    else:
        resultado["artefatos"] = None
        lacunas.append(f"artefatos inacessíveis (HTTP {status_artefatos})")

    status, runs = cliente.get(f"{base}/actions/runs?per_page=100")
    recentes = runs.get("workflow_runs", []) if isinstance(runs, dict) else []
    resultado["runs_total"] = (
        runs.get("total_count") if status == 200 and isinstance(runs, dict) else None
    )
    if status != 200:
        lacunas.append(f"runs inacessíveis (HTTP {status})")

    resultado["alertas"] = {
        "secret_scanning": _alertas(cliente, base, "/secret-scanning/alerts"),
        "code_scanning": _alertas(cliente, base, "/code-scanning/alerts"),
        "dependabot": _alertas(cliente, base, "/dependabot/alerts"),
    }
    for tipo, alerta in resultado["alertas"].items():
        if alerta["status"] != 200:
            lacunas.append(
                f"{repositorio}: alertas de {tipo} não consultáveis "
                f"(HTTP {alerta['status']}, abertos=null, não zero)"
            )
        elif tipo != "secret_scanning" and alerta["abertos"]:
            lacunas.append(
                f"{repositorio}: {alerta['abertos']} alerta(s) de {tipo} "
                "aberto(s) aguardando triagem (dono: Samuel)"
            )
    abertos = resultado["alertas"]["secret_scanning"]["abertos"]
    if abertos:
        achados.append(
            f"{repositorio}: {abertos} alerta(s) de secret scanning aberto(s) "
            f"(tipos: {', '.join(resultado['alertas']['secret_scanning']['tipos'])}); "
            "valor não exibido, escalar para rotação A2"
        )
    if resultado["secret_scanning"] == "disabled":
        lacunas.append(
            f"{repositorio}: secret scanning desabilitado (habilitar é A2)"
        )

    resultado["amostra_artefatos"] = _amostrar_artefatos(
        cliente, base, artefatos if status_artefatos == 200 else [], amostra_artefatos,
        repositorio, lacunas, achados,
    )
    resultado["amostra_logs"] = _amostrar_logs(
        cliente, base, recentes, amostra_logs, repositorio, lacunas, achados
    )
    resultado["lacunas"] = lacunas
    resultado["achados"] = achados
    return resultado


def _registrar_padroes(
    contagens: dict[str, int], local: str, achados: list[str]
) -> None:
    for padrao in PADROES_ACHADO:
        if contagens.get(padrao):
            achados.append(
                f"{local}: {contagens[padrao]} ocorrência(s) de {padrao} "
                "(valor não exibido, escalar para rotação A2)"
            )


def _amostrar_artefatos(
    cliente: ClienteGitHub,
    base: str,
    artefatos: list,
    quantidade: int,
    repositorio: str,
    lacunas: list[str],
    achados: list[str],
) -> list[dict]:
    amostra: list[dict] = []
    vigentes = [a for a in artefatos if not a.get("expired")]
    for artefato in vigentes[: max(quantidade, 0)]:
        status, dados = cliente.get_bytes(
            f"{base}/actions/artifacts/{artefato['id']}/zip"
        )
        if status != 200:
            lacunas.append(
                f"{repositorio}: artefato {artefato['id']} inacessível "
                f"(HTTP {status})"
            )
            continue
        try:
            entradas, contagens, lacunas_amostra = escanear_zip(dados)
        except (zipfile.BadZipFile, EOFError, OSError, zlib.error):
            lacunas.append(f"{repositorio}: artefato {artefato['id']} não é ZIP nem gzip")
            continue
        lacunas.extend(
            f"{repositorio} artefato {artefato['id']}: {lacuna}"
            for lacuna in lacunas_amostra
        )
        local = f"{repositorio} artefato {artefato['id']}"
        _registrar_padroes(contagens, local, achados)
        amostra.append(
            {
                "id": artefato["id"],
                "nome": artefato.get("name"),
                "bytes": artefato.get("size_in_bytes"),
                "run_id": (artefato.get("workflow_run") or {}).get("id"),
                "entradas": entradas,
                "padroes": contagens,
            }
        )
    return amostra


def _amostrar_logs(
    cliente: ClienteGitHub,
    base: str,
    recentes: list,
    quantidade: int,
    repositorio: str,
    lacunas: list[str],
    achados: list[str],
) -> list[dict]:
    amostra: list[dict] = []
    concluidos = [r for r in recentes if r.get("status") == "completed"]
    for run in concluidos[: max(quantidade, 0)]:
        status, dados = cliente.get(f"{base}/actions/runs/{run['id']}/jobs?per_page=100")
        jobs = dados.get("jobs", []) if isinstance(dados, dict) else []
        if status != 200 or not jobs:
            lacunas.append(
                f"{repositorio}: jobs do run {run['id']} inacessíveis "
                f"(HTTP {status})"
            )
            continue
        job = jobs[0]
        status, bruto = cliente.get_bytes(f"{base}/actions/jobs/{job['id']}/logs")
        if status != 200:
            lacunas.append(
                f"{repositorio}: log do job {job['id']} inacessível (HTTP {status})"
            )
            continue
        linhas = bruto.decode("utf-8", "ignore").splitlines()[-LINHAS_LOG:]
        contagens = contar_padroes("\n".join(linhas))
        local = f"{repositorio} run {run['id']} job {job['id']}"
        _registrar_padroes(contagens, local, achados)
        amostra.append(
            {
                "run_id": run["id"],
                "job_id": job["id"],
                "job": job.get("name"),
                "linhas": len(linhas),
                "padroes": contagens,
            }
        )
    return amostra


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", action="append", dest="repositorios",
        help="OWNER/REPO (repetível; padrão: os nove públicos do owner)",
    )
    parser.add_argument("--amostra-artefatos", type=int, default=1)
    parser.add_argument("--amostra-logs", type=int, default=1)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.amostra_artefatos < 0 or args.amostra_logs < 0:
        parser.error("amostras não podem ser negativas")

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    cliente = ClienteGitHub(token)
    relatorios = [
        auditar_repositorio(
            cliente, repo, args.amostra_artefatos, args.amostra_logs
        )
        for repo in (args.repositorios or REPOSITORIOS_PADRAO)
    ]
    achados = [a for r in relatorios for a in r.get("achados", [])]
    if args.json:
        print(json.dumps(
            {"repositorios": relatorios, "achados": achados},
            ensure_ascii=False, indent=2,
        ))
    else:
        for relatorio in relatorios:
            print(
                f"{relatorio['repositorio']}: "
                f"visibilidade={relatorio.get('visibilidade')} "
                f"secret_scanning={relatorio.get('secret_scanning')} "
                f"artefatos={relatorio.get('artefatos')} "
                f"runs={relatorio.get('runs_total')}"
            )
            for lacuna in relatorio.get("lacunas", []):
                print(f"  lacuna: {lacuna}")
        for achado in achados:
            print(f"ACHADO: {achado}")
    return 1 if achados else 0


if __name__ == "__main__":
    sys.exit(main())
