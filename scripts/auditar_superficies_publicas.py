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
scanning aberto, repositório público fora do inventário ou padrão de
token/chave/CPF/CNPJ/atribuição não mascarada na amostra); 2 = erro de
uso. Lacunas conhecidas (secret scanning/push protection desabilitados
ou não confirmados, branch padrão sem proteção, endpoint de alertas sem
permissão, entrada de artefato não inspecionada) são listadas e não
mudam o código de saída: corrigi-las é decisão administrativa (A2) do
Samuel. Lacuna nunca é ausência: endpoint que respondeu erro aparece em
``lacunas`` mesmo com o run verde. Sem ``--repo``, o inventário público
do owner é conferido contra os nove conhecidos: repositório público novo
é achado (superfície fora da auditoria), nunca silêncio.
"""

from __future__ import annotations

import argparse
import bz2
import gzip
import io
import json
import lzma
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
    "chave_aws": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "chave_privada": re.compile(
        r"-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----"
    ),
    "bearer": re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{16,}"),
    "basic": re.compile(
        r"(?i)(?:\bbasic\s+[A-Za-z0-9+/]{16,}={0,2}\b"
        r"|\bauthorization:\s*token\s+[A-Za-z0-9._~+/=-]{16,})"
    ),
    "jwt": re.compile(
        r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"
    ),
    "token_servico": re.compile(
        r"\b(?:xox[baprs]-[A-Za-z0-9-]{10,}|sk_(?:live|test)_[A-Za-z0-9]{16,}"
        r"|glpat-[A-Za-z0-9_-]{16,}|npm_[A-Za-z0-9]{20,}"
        r"|AIza[A-Za-z0-9_-]{35}|sk-proj-[A-Za-z0-9_-]{20,})\b"
    ),
    "cpf": re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    "cnpj": re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"),
    "email": re.compile(r"(?i)[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}"),
}
# Atribuição chave=valor / "chave": "valor" (JSON, YAML, env): a chave é
# classificada por segmento, então ``client_secret``, ``access_token`` e
# ``api_token`` contam — antes só a palavra isolada casava e a forma
# composta, a mais comum em log/config, passava sem contagem.
ATRIBUICAO = re.compile(
    r"""(?ix)
    ["']?([A-Za-z][A-Za-z0-9_-]*)["']?\s*[:=]\s*
    ("[^"\n]*"|'[^'\n]*'|\S+)
    """
)
_SEGMENTOS_SEGREDO = frozenset(
    {"secret", "token", "senha", "password", "passwd", "credencial",
     "credential", "credentials"}
)
_CHAVES_SEGREDO = frozenset(
    {"apikey", "api_key", "api-key", "access_key", "access-key",
     "private_key", "private-key", "auth"}
)
# Chave que fala do segredo sem contê-lo: contagem, tipo, política, nome.
_SEGMENTOS_NAO_SEGREDO = frozenset(
    {"count", "total", "tipo", "type", "status", "policy", "politica",
     "url", "name", "nome", "id", "scanning", "protection", "enabled",
     "disabled", "display", "length", "size", "expira", "expires"}
)
# Padrões que, na amostra, são achado confirmado (e-mail pode ser público
# por origem, como metadado de mantenedor em SBOM: só conta).
PADROES_ACHADO = (
    "token_github",
    "chave_aws",
    "chave_privada",
    "bearer",
    "basic",
    "jwt",
    "token_servico",
    "cpf",
    "cnpj",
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
# Máscara só como valor inteiro (``***``, ``****1234``): ``***`` embutido
# num valor maior não mascara. Referência ``secrets.NOME`` só com nome de
# variável; ``secrets.valor-real`` é valor, não referência. ``<…>`` só
# mascara com palavra de placeholder dentro, não qualquer valor entre <>.
_MASCARA = re.compile(r"^\*{3,}[A-Za-z0-9]{0,4}$")
_REFERENCIA_SECRETS = re.compile(r"^secrets\.[A-Z_][A-Z0-9_]*$")
_PLACEHOLDER_ANGULO = frozenset(
    {"token", "secret", "senha", "password", "exemplo", "example",
     "placeholder", "redacted", "mascarado", "changeme", "sua-senha",
     "seu-token", "your-token", "your-password", "api-key", "chave"}
)
PROFUNDIDADE_MAXIMA = 3


def _chave_de_segredo(chave: str) -> bool:
    baixo = chave.lower()
    if baixo in _CHAVES_SEGREDO:
        return True
    # camelCase/PascalCase é a forma composta comum em JSON de log/config
    # (clientSecret, apiToken, secretKey): segmenta também na transição
    # minúscula->maiúscula, senão a chave inteira não casa segmento algum.
    segmentada = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", chave)
    if segmentada.lower() in _CHAVES_SEGREDO:
        return True
    segmentos = [s for s in re.split(r"[_-]", segmentada.lower()) if s]
    if not segmentos or segmentos[-1] in _SEGMENTOS_NAO_SEGREDO:
        return False
    return any(segmento in _SEGMENTOS_SEGREDO for segmento in segmentos)


def _valor_mascarado(limpo: str) -> bool:
    baixo = limpo.lower()
    return bool(
        _MASCARA.match(limpo)
        or baixo in _LITERAIS_MASCARADOS
        or _REFERENCIA_SECRETS.match(limpo)
        or _PLACEHOLDER_PREFIXO.match(baixo)
        or _REFERENCIA.match(limpo)
        or (
            limpo.startswith("<")
            and limpo.endswith(">")
            and limpo[1:-1].lower() in _PLACEHOLDER_ANGULO
        )
    )


def contar_padroes(texto: str) -> dict[str, int]:
    """Conta padrões sensíveis sem devolver nenhum trecho do texto."""
    contagens = {nome: len(padrao.findall(texto)) for nome, padrao in PADROES.items()}
    contagens["atribuicao_mascarada"] = 0
    contagens["atribuicao_nao_mascarada"] = 0
    for chave, valor in ATRIBUICAO.findall(texto):
        if not _chave_de_segredo(chave):
            continue
        limpo = valor.strip("\"',;")
        if _valor_mascarado(limpo):
            contagens["atribuicao_mascarada"] += 1
        elif len(limpo) >= 8:
            contagens["atribuicao_nao_mascarada"] += 1
    return contagens


def _somar(destino: dict[str, int], origem: dict[str, int]) -> None:
    for chave, valor in origem.items():
        destino[chave] = destino.get(chave, 0) + valor


def _eh_arquivo_aninhado(nome: str) -> bool:
    baixo = nome.lower().strip()
    return baixo.endswith(
        (".zip", ".tar", ".tar.gz", ".tgz", ".gz", ".bz2", ".xz",
         ".tar.bz2", ".tbz2", ".tar.xz", ".txz", ".7z", ".rar",
         ".zst", ".tar.zst")
    )


def _formato_por_assinatura(conteudo: bytes) -> str | None:
    """Formato comprimido pela assinatura, sem confiar na extensão.

    Arquivo aninhado renomeado (``payload``, ``payload.bin``,
    ``interno.zip `` com espaço) era escaneado como texto bruto: o
    conteúdo comprimido contava zero e nenhuma lacuna era gerada.
    """
    if conteudo[:4] in (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"):
        return "zip"
    if conteudo[:2] == b"\x1f\x8b":
        return "gzip"
    if conteudo[:3] == b"BZh" and conteudo[3:4].isdigit():
        return "bz2"
    if conteudo[:6] == b"\xfd7zXZ\x00":
        return "xz"
    if conteudo[:6] == b"7z\xbc\xaf'\x1c":
        return "7z"
    if conteudo[:7] == b"Rar!\x1a\x07\x00" or conteudo[:8] == b"Rar!\x1a\x07\x01\x00":
        return "rar"
    if conteudo[:4] == b"\x28\xb5\x2f\xfd":
        return "zstd"
    if len(conteudo) > 262 and conteudo[257:262] == b"ustar":
        return "tar"
    return None


def _decodificar(conteudo: bytes) -> str:
    """Texto da amostra, inclusive UTF-16/32 (log de Windows).

    Decodificar UTF-16 como UTF-8 com ``ignore`` quebra cada padrão
    com NUL e conta zero: o segredo some sem lacuna.
    """
    if conteudo.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        return conteudo.decode("utf-32", "ignore")
    if conteudo.startswith((b"\xff\xfe", b"\xfe\xff")):
        return conteudo.decode("utf-16", "ignore")
    if conteudo:
        amostra = conteudo[:4096]
        if len(amostra) >= 8 and amostra.count(b"\x00") > len(amostra) // 2:
            # UTF-32 sem BOM: três NUL a cada quatro bytes; decodificar
            # como UTF-16 deixaria NUL entre os caracteres e contaria zero.
            quartos = [amostra[i::4].count(0) for i in range(4)]
            codificacao = (
                "utf-32-be" if quartos[0] >= quartos[3] else "utf-32-le"
            )
            return conteudo.decode(codificacao, "ignore")
        if amostra.count(b"\x00") > len(amostra) // 8:
            pares = amostra[0::2].count(0)
            impares = amostra[1::2].count(0)
            codificacao = "utf-16-be" if pares > impares else "utf-16-le"
            return conteudo.decode(codificacao, "ignore")
    return conteudo.decode("utf-8", "ignore")


def _nome_seguro(nome: str, contagens: dict[str, int]) -> str:
    """Nome de entrada sem ecoar padrão sensível contido nele.

    O relatório lista nomes de entradas e lacunas com o nome: padrão
    no nome do arquivo vazaria pelo próprio relatório do auditor.
    Conta o padrão e devolve marcador no lugar do nome.
    """
    do_nome = contar_padroes(nome)
    if any(do_nome.get(padrao) for padrao in PADROES_ACHADO):
        _somar(contagens, do_nome)
        return "(nome com padrão sensível, não exibido)"
    return nome


def _escanear_conteudo(
    nome: str, conteudo: bytes, profundidade: int
) -> tuple[list[str], dict[str, int], list[str]]:
    """Escaneia um conteúdo, descendo em arquivos aninhados com teto.

    A decisão de abrir é pela assinatura (e pela extensão, para
    formato declarado ilegível virar lacuna). Entrada não
    inspecionada (teto de profundidade, formato sem leitor na
    biblioteca padrão, ilegível) vira lacuna nomeada, nunca ausência
    alegada.
    """
    formato = _formato_por_assinatura(conteudo)
    if formato is None and not _eh_arquivo_aninhado(nome):
        return [], contar_padroes(_decodificar(conteudo)), []
    if profundidade >= PROFUNDIDADE_MAXIMA:
        return [], {}, [f"{nome}: arquivo aninhado além do teto de profundidade"]
    if formato in ("7z", "rar", "zstd"):
        return [], {}, [
            f"{nome}: arquivo {formato} sem leitor na biblioteca padrão, "
            "conteúdo não inspecionado"
        ]
    if formato == "zip" or (formato is None and nome.lower().strip().endswith(".zip")):
        try:
            return escanear_zip(conteudo, profundidade + 1)
        except (zipfile.BadZipFile, EOFError, OSError, zlib.error):
            return [], {}, [f"{nome}: zip aninhado ilegível"]
    if formato == "gzip":
        return _escanear_gzip(conteudo, profundidade + 1)
    if formato == "bz2":
        return _escanear_comprimido(conteudo, profundidade + 1, "bz2")
    if formato == "xz":
        return _escanear_comprimido(conteudo, profundidade + 1, "xz")
    baixo = nome.lower().strip()
    if formato is None and baixo.endswith((".gz", ".bz2", ".xz")):
        # Extensão comprimida sem assinatura: ilegível, não texto limpo.
        return [], {}, [f"{nome}: arquivo comprimido ilegível"]
    if formato is None and baixo.endswith((".7z", ".rar", ".zst")):
        return [], {}, [
            f"{nome}: arquivo sem leitor na biblioteca padrão, "
            "conteúdo não inspecionado"
        ]
    return _escanear_tar(conteudo, profundidade + 1)


def _escanear_comprimido(
    dados: bytes, profundidade: int, formato: str
) -> tuple[list[str], dict[str, int], list[str]]:
    """bz2/xz com teto; o conteúdo pode ser tar/zip/texto aninhado."""
    lacunas: list[str] = []
    try:
        if formato == "bz2":
            with bz2.BZ2File(io.BytesIO(dados)) as arquivo:
                conteudo = arquivo.read(LIMITE_GZIP_BYTES + 1)
        else:
            with lzma.LZMAFile(io.BytesIO(dados)) as arquivo:
                conteudo = arquivo.read(LIMITE_GZIP_BYTES + 1)
    except (EOFError, OSError, lzma.LZMAError):
        return [f"({formato})"], {}, [f"{formato} ilegível ou truncado"]
    if len(conteudo) > LIMITE_GZIP_BYTES:
        lacunas.append(
            f"{formato} acima de {LIMITE_GZIP_BYTES} bytes: "
            "cauda não inspecionada"
        )
        conteudo = conteudo[:LIMITE_GZIP_BYTES]
    nomes, contagens, internas = _escanear_conteudo(
        f"({formato})", conteudo, profundidade
    )
    return [f"({formato})", *nomes], contagens, [*lacunas, *internas]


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
    # O conteúdo descomprimido pode ser tar sem nome (.dockerbuild),
    # zip ou outro comprimido: a assinatura decide, sem dupla
    # contagem do texto bruto.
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
    só a última e esconderia a primeira), arquivo aninhado é aberto
    pela assinatura ou extensão com teto de profundidade, nome de
    entrada com padrão sensível é contado sem ser ecoado, e entrada
    acima do teto ou ilegível vira lacuna nomeada. Outro formato
    levanta ``zipfile.BadZipFile`` e vira lacuna nomeada no chamador,
    nunca ausência alegada.
    """
    formato = _formato_por_assinatura(dados)
    if formato == "gzip":
        return _escanear_gzip(dados, profundidade)
    if formato in ("bz2", "xz"):
        return _escanear_comprimido(dados, profundidade, formato)
    if formato == "tar":
        return _escanear_tar(dados, profundidade)
    nomes: list[str] = []
    contagens: dict[str, int] = {}
    lacunas: list[str] = []
    with zipfile.ZipFile(io.BytesIO(dados)) as arquivo:
        for info in arquivo.infolist():
            nome = _nome_seguro(info.filename, contagens)
            nomes.append(nome)
            if info.is_dir():
                continue
            if info.file_size > LIMITE_ENTRADA_BYTES:
                lacunas.append(
                    f"{nome}: {info.file_size} bytes acima do teto "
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
                lacunas.append(f"{nome}: entrada ilegível")
                continue
            nomes_int, contagens_int, lacunas_int = _escanear_conteudo(
                nome, conteudo, profundidade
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
                nome = _nome_seguro(membro.name, contagens)
                nomes.append(nome)
                if membro.issym() or membro.islnk():
                    lacunas.append(
                        f"{nome}: membro link, alvo não inspecionado"
                    )
                    continue
                if not membro.isfile():
                    continue
                if membro.size > LIMITE_ENTRADA_BYTES:
                    lacunas.append(
                        f"{nome}: {membro.size} bytes acima do teto "
                        f"de {LIMITE_ENTRADA_BYTES}, conteúdo não inspecionado"
                    )
                    continue
                extraido = arquivo.extractfile(membro)
                if extraido is None:
                    lacunas.append(f"{nome}: membro ilegível")
                    continue
                nomes_int, contagens_int, lacunas_int = _escanear_conteudo(
                    nome, extraido.read(), profundidade
                )
                nomes.extend(nomes_int)
                _somar(contagens, contagens_int)
                lacunas.extend(lacunas_int)
    except (tarfile.TarError, EOFError, OSError, zlib.error):
        lacunas.append("tar ilegível ou truncado: só contagem textual bruta")
        _somar(contagens, contar_padroes(_decodificar(dados)))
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
            if chave and not (isinstance(dados, dict) and chave in dados):
                # Resposta sem a chave esperada não é lista vazia: sem
                # isto, workflows/artifacts malformados saíam como zero.
                return 0, itens
            lote = dados[chave] if chave else dados
            if not isinstance(lote, list):
                # Resposta malformada não é lista vazia: status 0 vira
                # lacuna nomeada no chamador, nunca ausência alegada.
                return 0, itens
            itens.extend(lote)
            if len(lote) < 100:
                return 200, itens
            pagina += 1
        # Teto de páginas atingido com lote cheio: contagem truncada
        # não pode sair como total; status 0 vira lacuna nomeada.
        return 0, itens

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
                str(tipo)
                for a in alertas
                if isinstance(a, dict)
                for tipo in [
                    a.get("secret_type_display_name") or a.get("secret_type")
                ]
                if tipo
            }
        )
    return resultado


def _status_analise(analise: dict, chave: str) -> object:
    valor = analise.get(chave)
    return valor.get("status") if isinstance(valor, dict) else None


def _dicts(itens: object) -> list[dict]:
    """Só itens dict da API; item malformado não derruba o auditor."""
    if not isinstance(itens, list):
        return []
    return [item for item in itens if isinstance(item, dict)]


def verificar_inventario_owner(
    cliente: ClienteGitHub, esperados: tuple[str, ...] = REPOSITORIOS_PADRAO
) -> dict:
    """Confere os públicos do owner contra o inventário conhecido.

    Repositório público novo é superfície fora da auditoria (achado,
    reprova o run); conhecido que sumiu da lista pública ou endpoint
    inacessível é lacuna nomeada. Só leitura, sem descrição/homepage.
    """
    owner = esperados[0].split("/", 1)[0] if esperados else ""
    status, repos = cliente.paged(f"/users/{owner}/repos?type=owner")
    if status != 200:
        return {
            "publicos": None,
            "lacunas": [
                f"inventário do owner não consultável (HTTP {status})"
            ],
            "achados": [],
        }
    malformados = sum(
        1
        for repo in repos
        if not isinstance(repo, dict)
        or not isinstance(repo.get("full_name"), str)
        or not isinstance(repo.get("private"), bool)
    )
    publicos = sorted(
        str(repo["full_name"])
        for repo in _dicts(repos)
        if repo.get("full_name") and repo.get("private") is False
    )
    lacunas = (
        [
            f"inventário do owner com {malformados} item(ns) malformado(s) "
            "não classificável(is), sem ecoar conteúdo"
        ]
        if malformados
        else []
    )
    lacunas += [
        f"{nome}: conhecido fora da lista pública do owner "
        "(visibilidade mudou? confirmar intenção, A2)"
        for nome in esperados
        if nome not in publicos
    ]
    achados = [
        f"{nome}: repositório público fora do inventário auditado; "
        "classificar e registrar intenção (dono: Samuel, A2)"
        for nome in publicos
        if nome not in esperados
    ]
    return {"publicos": publicos, "lacunas": lacunas, "achados": achados}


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
    analise = repo.get("security_and_analysis")
    if not isinstance(analise, dict):
        analise = {}
    resultado: dict = {
        "repositorio": repositorio,
        "visibilidade": repo.get("visibility"),
        "branch_padrao": repo.get("default_branch"),
        "pages": bool(repo.get("has_pages")),
        "secret_scanning": _status_analise(analise, "secret_scanning"),
        "push_protection": _status_analise(
            analise, "secret_scanning_push_protection"
        ),
    }

    status, branches = cliente.paged(f"{base}/branches")
    resultado["branches"] = len(branches) if status == 200 else None
    if status != 200:
        lacunas.append(f"branches inacessíveis (HTTP {status})")
    padrao = next(
        (
            b
            for b in _dicts(branches)
            if b.get("name") == repo.get("default_branch")
        ),
        None,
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
            for w in _dicts(workflows)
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

    status_artefatos, artefatos = cliente.paged(
        f"{base}/actions/artifacts", "artifacts"
    )
    if status_artefatos == 200:
        resultado["artefatos"] = {
            "total": len(artefatos),
            "bytes": sum(
                a.get("size_in_bytes", 0)
                for a in _dicts(artefatos)
                if isinstance(a.get("size_in_bytes", 0), int)
            ),
            "expirados": sum(1 for a in _dicts(artefatos) if a.get("expired")),
        }
    else:
        resultado["artefatos"] = None
        lacunas.append(f"artefatos inacessíveis (HTTP {status_artefatos})")

    status, runs = cliente.get(f"{base}/actions/runs?per_page=100")
    recentes = (
        _dicts(runs.get("workflow_runs")) if isinstance(runs, dict) else []
    )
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
    if resultado["secret_scanning"] != "enabled":
        lacunas.append(
            f"{repositorio}: secret scanning "
            f"{resultado['secret_scanning']!r}, não confirmado habilitado "
            "(habilitar é A2)"
        )
    if resultado["push_protection"] != "enabled":
        lacunas.append(
            f"{repositorio}: push protection "
            f"{resultado['push_protection']!r}, não confirmada habilitada "
            "(habilitar é A2)"
        )
    if resultado["visibilidade"] != "public":
        lacunas.append(
            f"{repositorio}: visibilidade {resultado['visibilidade']!r} "
            "diferente do inventário público (confirmar intenção, A2)"
        )
    if resultado["branch_padrao_protegida"] is False:
        lacunas.append(
            f"{repositorio}: branch padrão sem proteção (B-09, dono: "
            "Samuel, A2)"
        )

    resultado["amostra_artefatos"] = _amostrar_artefatos(
        cliente,
        base,
        artefatos if status_artefatos == 200 else [],
        amostra_artefatos,
        repositorio,
        lacunas,
        achados,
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
    vigentes = [
        a for a in _dicts(artefatos) if not a.get("expired") and a.get("id")
    ]
    if quantidade > 0 and artefatos and not vigentes:
        lacunas.append(
            f"{repositorio}: artefatos sem item vigente identificável, "
            "amostra não inspecionada"
        )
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
            lacunas.append(
                f"{repositorio}: artefato {artefato['id']} formato "
                "não inspecionado"
            )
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
                "run_id": (
                    artefato["workflow_run"].get("id")
                    if isinstance(artefato.get("workflow_run"), dict)
                    else None
                ),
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
    concluidos = [
        r
        for r in _dicts(recentes)
        if r.get("status") == "completed" and r.get("id")
    ]
    for run in concluidos[: max(quantidade, 0)]:
        status, dados = cliente.get(
            f"{base}/actions/runs/{run['id']}/jobs?per_page=100"
        )
        jobs = (
            [j for j in _dicts(dados.get("jobs")) if j.get("id")]
            if isinstance(dados, dict)
            else []
        )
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
        linhas = _decodificar(bruto).splitlines()[-LINHAS_LOG:]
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
    inventario = (
        verificar_inventario_owner(cliente)
        if not args.repositorios
        else {"publicos": None, "lacunas": [], "achados": []}
    )
    achados = [a for r in relatorios for a in r.get("achados", [])]
    achados.extend(inventario["achados"])
    if args.json:
        print(json.dumps(
            {
                "repositorios": relatorios,
                "inventario_owner": inventario,
                "achados": achados,
            },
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
        for lacuna in inventario["lacunas"]:
            print(f"  lacuna: {lacuna}")
        for achado in achados:
            print(f"ACHADO: {achado}")
    return 1 if achados else 0


if __name__ == "__main__":
    sys.exit(main())
