"""Cria snapshots verificáveis de repositórios Git sem propagar exclusões da origem."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from urllib.parse import unquote, urlsplit

NOME_VALIDO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$")
SCP_URL = re.compile(r"^([^\s@/]+)@([^\s:/]+):(.+)$")
INSTANTE_CANONICO = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?([+-]\d{2}:\d{2}|Z)$"
)
SHA256_VALIDO = re.compile(r"^[0-9a-f]{64}$")
# Carimbo de nome de arquivo só no formato que o script grava
# (strftime %Y%m%dT%H%M%S.%fZ): strptime sozinho aceita mês de um
# dígito e microssegundo curto, grafia que o script nunca produz.
CARIMBO_CANONICO = re.compile(r"^\d{8}T\d{6}\.\d{6}Z$")
# Invisíveis fora das categorias recusadas abaixo: preenchedores
# Hangul, braille em branco, substituto de objeto e o combinante
# invisível CGJ. Seletor de variação de emoji e marca combinante
# comum seguem aceitos (mesmo contrato do roteador de papel).
INVISIVEIS = frozenset("\u034f\u115f\u1160\u2800\u3164\uffa0\ufffc")


def _tem_disfarce(texto: str) -> bool:
    """Controle ou invisível disfarçando a origem declarada.

    Cn (não atribuído/não-caractere) e Co (uso privado) não têm
    glifo padronizado; Cf cobre bidi, largura zero e tags; Zl/Zp
    quebram a linha sem espaço visível. Na URL do manifesto e na
    config do espelho, qualquer um faz a origem lida divergir da
    origem real sem sinal visível.
    """
    return any(
        c in INVISIVEIS
        or unicodedata.category(c) in {"Cc", "Cf", "Cn", "Co", "Cs", "Zl", "Zp"}
        for c in texto
    )


@dataclass(frozen=True)
class Repositorio:
    nome: str
    url: str


def executar(comando: list[str], *, cwd: Path | None = None) -> str:
    resultado = subprocess.run(
        comando, cwd=cwd, check=True, text=True, capture_output=True,
    )
    return resultado.stdout.strip()


def validar_url(url: str, numero: int) -> None:
    if "?" in url or "#" in url:
        raise ValueError(f"Parâmetros e fragmentos não são permitidos na URL da linha {numero}.")
    if url != url.strip() or _tem_disfarce(url):
        raise ValueError(f"URL Git inválida na linha {numero}.")
    if url.startswith("/") or re.match(r"^[A-Za-z]:[\\/]", url):
        return
    # Fora caminho local, espaço e barra invertida só servem para disfarçar
    # a origem (o manifesto separa nome e URL pelo primeiro espaço).
    if any(c.isspace() for c in url) or "\\" in url:
        raise ValueError(f"URL Git inválida na linha {numero}.")
    # Só forma SCP sem esquema: "ssh://git@host:99999/..." não pode casar
    # com o padrão SCP e escapar da validação de porta/host da URL.
    scp = SCP_URL.fullmatch(url) if "://" not in url else None
    if scp:
        usuario, host, caminho = scp.groups()
        # Percent-encoding em usuário/host é disfarce: o Git decodifica
        # (%2d vira "-", %3a injeta senha no userinfo, %40 confunde o
        # host) depois desta validação. No caminho, % é legítimo.
        # Caminho SCP começando com %2d idem: decodificado vira "-"
        # (opção disfarçada); % no restante do caminho segue legítimo.
        if (
            usuario.startswith("-") or host.startswith("-")
            or caminho.startswith("-") or "%" in usuario or "%" in host
            or unquote(caminho).startswith("-")
        ):
            raise ValueError(f"URL Git inválida na linha {numero}.")
        return
    partes = urlsplit(url)
    try:
        porta = partes.port
    except ValueError:
        raise ValueError(f"URL Git inválida na linha {numero}.") from None
    if porta == 0:
        raise ValueError(f"URL Git inválida na linha {numero}.")
    if partes.username is not None and (
        not partes.username or partes.username.startswith("-")
        or "%" in partes.username
    ):
        raise ValueError(f"URL Git inválida na linha {numero}.")
    if partes.hostname and "%" in partes.hostname:
        raise ValueError(f"URL Git inválida na linha {numero}.")
    # Host começando com "-" é opção disfarçada para o transporte SSH,
    # igual a usuário/caminho começando com "-".
    if partes.hostname and partes.hostname.startswith("-"):
        raise ValueError(f"URL Git inválida na linha {numero}.")
    if partes.scheme in {"https", "http"}:
        if not partes.hostname or partes.username is not None or partes.password is not None:
            raise ValueError(f"URL com host ausente ou credenciais não permitidas na linha {numero}.")
        if partes.scheme != "https":
            raise ValueError(f"Use HTTPS na linha {numero}.")
        return
    if partes.scheme == "ssh":
        if not partes.hostname or partes.password is not None:
            raise ValueError(f"URL SSH inválida ou com senha na linha {numero}.")
        return
    if (
        partes.scheme == "file" and partes.path
        and partes.hostname in (None, "", "localhost")
        and partes.username is None and partes.password is None
    ):
        return
    raise ValueError(f"URL Git inválida na linha {numero}.")


def ler_manifesto(caminho: Path) -> list[Repositorio]:
    repositorios: list[Repositorio] = []
    nomes: set[str] = set()
    for numero, linha in enumerate(caminho.read_text(encoding="utf-8").splitlines(), 1):
        conteudo = linha.strip()
        if not conteudo or conteudo.startswith("#"):
            continue
        partes = conteudo.split(maxsplit=1)
        if len(partes) != 2 or not NOME_VALIDO.fullmatch(partes[0]):
            raise ValueError(f"Manifesto inválido na linha {numero}; use: nome URL")
        nome, url = partes
        # Caixa não distingue destino em sistema de arquivos insensível a
        # caixa: "Teste" e "teste" colidiriam no mesmo espelho/bundle.
        if nome.casefold() in nomes:
            raise ValueError(f"Nome duplicado no manifesto: {nome}")
        validar_url(url, numero)
        nomes.add(nome.casefold())
        repositorios.append(Repositorio(nome, url))
    if not repositorios:
        raise ValueError("Manifesto sem repositórios.")
    return repositorios


def refs_git(repositorio: Path) -> dict[str, str]:
    saida = executar(
        ["git", "for-each-ref", "--format=%(refname) %(objectname)"],
        cwd=repositorio,
    )
    return {
        linha.split(" ", maxsplit=1)[0]: linha.split(" ", maxsplit=1)[1]
        for linha in saida.splitlines() if linha.strip()
    }


def verificar_restauracao(bundle: Path, refs_originais: dict[str, str]) -> float:
    inicio = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="vtx-restore-test-") as temporario:
        restaurado = Path(temporario) / "restaurado.git"
        executar(["git", "clone", "--mirror", str(bundle), str(restaurado)])
        executar(["git", "fsck", "--full", "--strict"], cwd=restaurado)
        if refs_git(restaurado) != refs_originais:
            raise RuntimeError(f"Refs divergentes na restauração do snapshot {bundle.name}.")
    return round(time.monotonic() - inicio, 3)


def nome_snapshot(nome: str, instante: datetime) -> str:
    carimbo = instante.strftime("%Y%m%dT%H%M%S.%fZ")
    return f"{nome}-{carimbo}.bundle"


def _sha256_arquivo(caminho: Path) -> str:
    resumo = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            resumo.update(bloco)
    return resumo.hexdigest()


def _instante_canonico(valor: object) -> datetime | None:
    """Instante só no formato que o próprio script grava (ISO com fuso);
    data só, formato básico, espaço ou sem fuso não provam idade alguma."""
    if not isinstance(valor, str) or not INSTANTE_CANONICO.fullmatch(valor):
        return None
    try:
        instante = datetime.fromisoformat(valor)
    except ValueError:
        return None
    return instante if instante.tzinfo is not None else None


# Chaves e valores que o clone --mirror grava na config local do
# espelho, nas versões/plataformas do Git em uso (o Git atual grava
# também remote.origin.tagopt = --no-tags; init sonda symlinks,
# ignorecase, precomposeunicode e hidedotfiles conforme o sistema).
# Qualquer outra chave local (core.sshCommand, core.worktree,
# credential.helper, core.hooksPath, include.path/includeIf,
# extensions.worktreeConfig, remote.origin.uploadpack/promisor...)
# é comando ou redirecionamento plantado no destino e seria
# executado/seguido pelo Git na atualização; valor fora do perfil
# (fetch que apaga ref, mirror/bare falsos, tagopt com outra opção)
# e chave duplicada (segunda url/fetch) idem. Autenticação legítima
# vem do ambiente (SSH agent, Credential Manager global,
# GIT_SSH_COMMAND), nunca da config local do espelho.
_CONFIG_ESPELHO_VALORES = {
    "core.repositoryformatversion": {"0", "1"},
    "core.filemode": {"true", "false"},
    "core.bare": {"true"},
    "core.logallrefupdates": {"true", "false", "always"},
    "core.hidedotfiles": {"true", "false", "dotgitonly"},
    "core.symlinks": {"true", "false"},
    "core.ignorecase": {"true", "false"},
    "core.precomposeunicode": {"true", "false"},
    "extensions.objectformat": {"sha1", "sha256"},
    "extensions.refstorage": {"files", "reftable"},
    "remote.origin.fetch": {"+refs/*:refs/*"},
    "remote.origin.mirror": {"true"},
    "remote.origin.prune": {"true", "false"},
    "remote.origin.tagopt": {"--no-tags"},
}
# Sem estas o espelho não é o que o clone --mirror criou (url é
# conferida contra o manifesto logo depois, antes da atualização).
_CONFIG_ESPELHO_OBRIGATORIA = {
    "core.bare", "remote.origin.url",
    "remote.origin.fetch", "remote.origin.mirror",
}
# Chave sem "= valor" vale true no Git; só as booleanas do perfil.
_CONFIG_ESPELHO_SEM_VALOR = {"core.bare", "remote.origin.mirror"}
_SECAO_CONFIG = re.compile(
    r'^\[([A-Za-z0-9.-]+)(?:[ \t]+"((?:[^"\\]|\\.)*)")?\][ \t]*([#;].*)?$'
)
_CHAVE_CONFIG = re.compile(r"^[ \t]*([A-Za-z][A-Za-z0-9-]*)[ \t]*(?:=(.*))?$")
_VALOR_CONFIG = re.compile(r"^(\S+)(?:[ \t]+[#;].*)?$")
_CHAVE_SEGURA = re.compile(r"^[a-z0-9][a-z0-9.-]{0,63}$")


def _config_fora_do_perfil(nome: str, chave: str | None = None) -> None:
    # Nomeia a chave recusada (nunca o valor, que pode trazer URL com
    # credencial) para o diagnóstico não virar caixa-preta.
    detalhe = (
        f" ({chave})" if chave and _CHAVE_SEGURA.fullmatch(chave) else ""
    )
    raise RuntimeError(f"Config do espelho fora do perfil: {nome}{detalhe}.")


def _validar_config_espelho(espelho: Path, nome: str) -> None:
    """Config local do espelho só com o perfil do clone --mirror.

    Leitura em texto puro, sem invocar o Git (invocar já seguiria
    include/comando plantado): linha fora da gramática simples,
    continuação de valor, chave fora do perfil, valor fora do perfil,
    chave duplicada ou obrigatória ausente recusam antes de qualquer
    operação.
    """
    try:
        texto = (espelho / "config").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise RuntimeError(f"Config do espelho ilegível: {nome}.") from None
    secao: str | None = None
    vistas: set[str] = set()
    for linha in texto.splitlines():
        if not linha.strip() or linha.lstrip()[:1] in "#;":
            continue
        if linha.rstrip().endswith("\\"):
            _config_fora_do_perfil(nome)
        cabecalho = _SECAO_CONFIG.fullmatch(linha.strip())
        if cabecalho:
            base, subsecao = cabecalho.group(1).lower(), cabecalho.group(2)
            secao = base if subsecao is None else f"{base}.{subsecao}"
            continue
        chave = _CHAVE_CONFIG.fullmatch(linha)
        if secao is None or chave is None:
            _config_fora_do_perfil(nome)
        completa = f"{secao}.{chave.group(1).lower()}"
        if completa in vistas:
            _config_fora_do_perfil(nome, completa)
        vistas.add(completa)
        bruto = chave.group(2)
        if completa == "remote.origin.url":
            if bruto is None or not bruto.strip() or _tem_disfarce(bruto):
                _config_fora_do_perfil(nome, completa)
            continue
        permitidos = _CONFIG_ESPELHO_VALORES.get(completa)
        if permitidos is None:
            _config_fora_do_perfil(nome, completa)
        if bruto is None:
            if completa not in _CONFIG_ESPELHO_SEM_VALOR:
                _config_fora_do_perfil(nome, completa)
            continue
        valor = _VALOR_CONFIG.fullmatch(bruto.strip())
        if valor is None or valor.group(1).lower() not in permitidos:
            _config_fora_do_perfil(nome, completa)
    ausentes = sorted(_CONFIG_ESPELHO_OBRIGATORIA - vistas)
    if ausentes:
        _config_fora_do_perfil(nome, ausentes[0])


def _validar_espelho(espelho: Path, nome: str) -> None:
    # Link simbólico em qualquer profundidade é seguido pelo Git
    # (refs/heads, objects/<fanout>, hooks/<arquivo> escrevem/executam
    # fora do destino), não só nas entradas de topo já recusadas antes.
    for raiz, diretorios, arquivos in os.walk(espelho):
        for entrada in (*diretorios, *arquivos):
            if (Path(raiz) / entrada).is_symlink():
                raise RuntimeError(
                    f"Entrada do espelho é link simbólico: {nome}."
                )
    # Arquivos regulares que redirecionam o Git para fora do espelho:
    # commondir troca o diretório Git e alternates faz o bundle incluir
    # objetos de outro repositório.
    if any(
        (espelho / entrada).exists()
        for entrada in (
            "commondir", "config.worktree", "shallow", "info/grafts",
            "objects/info/alternates", "objects/info/http-alternates",
        )
    ):
        raise RuntimeError(f"Espelho redireciona para fora do destino: {nome}.")
    # Hook plantado (arquivo regular, sem link) é executado pelo Git na
    # atualização das refs (reference-transaction) fora de ambientes que
    # sanitizam hooks; o clone --mirror só grava amostras .sample, que o
    # Git ignora. shallow/info/grafts truncam ou reescrevem a história
    # que o bundle declara preservar. Qualquer um recusa antes do Git.
    hooks = espelho / "hooks"
    if hooks.exists() and (
        not hooks.is_dir()
        or any(not entrada.name.endswith(".sample") for entrada in hooks.iterdir())
    ):
        raise RuntimeError(f"Hook plantado no espelho: {nome}.")
    _validar_config_espelho(espelho, nome)


def espelhar(repositorio: Repositorio, destino: Path) -> dict[str, object]:
    inicio = time.monotonic()
    espelho = destino / f"{repositorio.nome}.git"
    if espelho.is_symlink():
        raise RuntimeError(f"Destino do espelho é link simbólico: {repositorio.nome}.")
    if espelho.exists():
        if any(
            (espelho / entrada).is_symlink()
            for entrada in ("HEAD", "config", "objects", "refs", "packed-refs", "hooks", "info")
        ):
            raise RuntimeError(f"Entrada do espelho é link simbólico: {repositorio.nome}.")
        if not (espelho / "HEAD").is_file() or not (espelho / "config").is_file():
            raise RuntimeError(f"Destino existe mas não é um repositório Git: {repositorio.nome}.")
        _validar_espelho(espelho, repositorio.nome)
        remoto = executar(["git", "remote", "get-url", "origin"], cwd=espelho)
        if remoto != repositorio.url:
            raise RuntimeError(f"URL do espelho {repositorio.nome} diverge do manifesto.")
        # Sem --prune: refs removidas na origem não apagam o histórico local do espelho.
        executar(["git", "-c", "remote.origin.prune=false", "remote", "update"], cwd=espelho)
    else:
        executar(["git", "clone", "--mirror", repositorio.url, str(espelho)])

    executar(["git", "fsck", "--full", "--strict"], cwd=espelho)
    refs = refs_git(espelho)
    ultimo_commit = executar(["git", "log", "-1", "--format=%cI", "--all"], cwd=espelho)
    instante = datetime.now(UTC)
    bundle = destino / nome_snapshot(repositorio.nome, instante)
    if bundle.is_symlink() or bundle.exists():
        raise RuntimeError(f"Snapshot já existe no destino: {bundle.name}.")
    executar(["git", "bundle", "create", str(bundle), "--all"], cwd=espelho)
    executar(["git", "bundle", "verify", str(bundle)], cwd=espelho)
    rto = verificar_restauracao(bundle, refs)
    rpo = (
        max(0.0, (instante - datetime.fromisoformat(ultimo_commit)).total_seconds())
        if ultimo_commit else None
    )
    return {
        "nome": repositorio.nome,
        "snapshot": bundle.name,
        "snapshot_em": instante.isoformat(),
        "ultimo_dado_recuperavel_em": ultimo_commit or None,
        "rpo_observado_segundos": round(rpo, 3) if rpo is not None else None,
        "rto_observado_segundos": rto,
        "bundle_bytes": bundle.stat().st_size,
        "bundle_sha256": _sha256_arquivo(bundle),
        "refs": len(refs),
        "integridade": "git-fsck-e-bundle-verify-ok",
        "restauracao": "validada",
        "duracao_segundos": round(time.monotonic() - inicio, 3),
    }


@dataclass(frozen=True)
class PoliticaRetencao:
    """Retenção proposta da classe A (docs): diários/semanais/mensais."""

    diarios: int = 7
    semanais: int = 4
    mensais: int = 3

    def validar(self) -> None:
        if self.diarios < 1 or self.semanais < 0 or self.mensais < 0:
            raise ValueError("Retenção exige ao menos 1 snapshot diário.")


def _instante_snapshot(nome: str, arquivo: str) -> datetime | None:
    prefixo = f"{nome}-"
    if not arquivo.startswith(prefixo) or not arquivo.endswith(".bundle"):
        return None
    carimbo = arquivo[len(prefixo):-len(".bundle")]
    if not CARIMBO_CANONICO.fullmatch(carimbo):
        return None
    try:
        return datetime.strptime(carimbo, "%Y%m%dT%H%M%S.%fZ").replace(tzinfo=UTC)
    except ValueError:
        return None


def selecionar_retencao(
    snapshots: list[tuple[str, datetime]], politica: PoliticaRetencao,
) -> tuple[list[str], list[str]]:
    """GFS relativo ao snapshot mais recente: mantém o mais novo de cada
    dia/semana ISO/mês dentro das janelas; nunca remove o mais recente."""
    politica.validar()
    ordenados = sorted(snapshots, key=lambda item: item[1], reverse=True)
    if not ordenados:
        return [], []
    referencia: date = ordenados[0][1].date()
    manter: set[str] = {ordenados[0][0]}

    def reter(chave, janela_dias: int, limite: int) -> None:
        vistos: set = set()
        for arquivo, instante in ordenados:
            if (referencia - instante.date()).days >= janela_dias:
                continue
            grupo = chave(instante)
            if grupo in vistos or len(vistos) >= limite:
                continue
            vistos.add(grupo)
            manter.add(arquivo)

    reter(lambda i: i.date(), politica.diarios, politica.diarios)
    reter(lambda i: i.date().isocalendar()[:2], politica.semanais * 7, politica.semanais)
    reter(lambda i: (i.year, i.month), politica.mensais * 31, politica.mensais)
    return (
        [a for a, _ in ordenados if a in manter],
        [a for a, _ in ordenados if a not in manter],
    )


def aplicar_retencao(
    destino: Path, nome: str, politica: PoliticaRetencao, *, aplicar: bool,
    protegido: str | None = None,
) -> dict[str, object]:
    """Dry-run por padrão; só apaga bundles datados do próprio repositório,
    fora da retenção, nunca o mais recente nem o snapshot recém-criado.
    Arquivos com nome não reconhecido são preservados e listados. Bundle
    corrompido (nome válido, conteúdo que não restaura) também não conta
    como snapshot mantido nem autoriza apagar os reais, e bundle válido
    de outro repositório (commits fora dos da referência, ainda que
    compartilhe algum) é preservado como não reconhecido em vez de
    contar ou ser apagado."""
    reconhecidos: list[tuple[str, datetime]] = []
    nao_reconhecidos: list[str] = []
    agora = datetime.now(UTC)
    for arquivo in sorted(destino.glob(f"{nome}-*.bundle")):
        instante = _instante_snapshot(nome, arquivo.name)
        # Link simbólico (inclusive pendurado) não é snapshot: não conta
        # como mais recente nem autoriza apagar os bundles reais antigos.
        # Bundle datado no futuro também não: como referência da janela
        # GFS ele empurraria todos os snapshots reais para fora da
        # retenção e autorizaria apagar o histórico inteiro. Preservado
        # e listado como não reconhecido, sem contar nem ser apagado.
        if (
            instante is None or instante > agora
            or arquivo.is_symlink() or not arquivo.is_file()
        ):
            nao_reconhecidos.append(arquivo.name)
        else:
            reconhecidos.append((arquivo.name, instante))
    # Bundle corrompido com nome/carimbo válidos também não conta: como
    # "mais recente" válido ele autorizaria apagar os snapshots reais
    # antigos e a retenção mínima ficaria só com lixo restaurável de
    # nada. Só o conjunto manter precisa provar restauração (clone
    # espelho + fsck em temporário, como no --verificar); quem não prova
    # é preservado como não reconhecido e a seleção é refeita sem ele,
    # até o manter inteiro ser restaurável. O excedente a remover não
    # precisa provar nada para sair.
    # Bundle válido de outro repositório também não conta nem autoriza
    # apagar: restaura íntegro, mas snapshot deste repositório só tem
    # commits alcançáveis da referência (snapshot recém-criado protegido,
    # ou o mais recente). Compartilhar um commit não basta: fork plantado
    # com um commit real e história própria contaria como mantido e
    # autorizaria apagar os reais. No conjunto mantido, divergente é
    # preservado como não reconhecido e a seleção é refeita sem ele; no
    # excedente, divergente válido é preservado em vez de apagado
    # (corrompido continua removível: não restaura nada). Histórico
    # reescrito ou branch apagada depois do snapshot idem: preserva,
    # nunca apaga no escuro.
    provas: dict[str, tuple[int, frozenset[str]] | None] = {}

    def prova(arquivo: str) -> tuple[int, frozenset[str]] | None:
        if arquivo not in provas:
            provas[arquivo] = _prova_bundle(destino / arquivo)
        return provas[arquivo]

    preservados_divergentes: list[str] = []
    while True:
        manter, remover = selecionar_retencao(reconhecidos, politica)
        if protegido is not None and protegido in remover:
            remover.remove(protegido)
            manter.append(protegido)
        invalidos = [arquivo for arquivo in manter if prova(arquivo) is None]
        if invalidos:
            nao_reconhecidos.extend(invalidos)
            reconhecidos = [
                item for item in reconhecidos if item[0] not in invalidos
            ]
            continue
        if not manter:
            break
        referencia = protegido if protegido in manter else manter[0]
        prova_referencia = prova(referencia)
        commits_referencia = prova_referencia[1] if prova_referencia else frozenset()
        divergentes = [
            arquivo for arquivo in manter
            if arquivo != referencia
            and not frozenset() < (prova(arquivo) or (0, frozenset()))[1] <= commits_referencia
        ]
        if divergentes:
            nao_reconhecidos.extend(divergentes)
            reconhecidos = [
                item for item in reconhecidos if item[0] not in divergentes
            ]
            continue
        preservados_divergentes = [
            arquivo for arquivo in remover
            if (prova_arquivo := prova(arquivo)) is not None
            and not frozenset() < prova_arquivo[1] <= commits_referencia
        ]
        remover = [
            arquivo for arquivo in remover
            if arquivo not in preservados_divergentes
        ]
        nao_reconhecidos.extend(preservados_divergentes)
        break
    removidos: list[str] = []
    if aplicar:
        for arquivo in remover:
            (destino / arquivo).unlink()
            removidos.append(arquivo)
    return {
        "politica": {
            "diarios": politica.diarios,
            "semanais": politica.semanais,
            "mensais": politica.mensais,
        },
        "modo": "aplicada" if aplicar else "simulacao",
        "manter": manter,
        "removeria" if not aplicar else "removidos": removidos if aplicar else remover,
        "nao_reconhecidos_preservados": nao_reconhecidos,
    }


def redigir_origem(texto: str, url: str) -> str:
    """Remove a URL de origem e a variante com/sem `.git` de uma mensagem."""
    variantes = {url, url.removesuffix(".git"), f"{url}.git"}
    for variante in sorted(variantes, key=len, reverse=True):
        texto = texto.replace(variante, "[origem redigida]")
    return texto


def _instante_relatorio(arquivo: str) -> datetime | None:
    prefixo, sufixo = "relatorio-backup-", ".json"
    if not arquivo.startswith(prefixo) or not arquivo.endswith(sufixo):
        return None
    carimbo = arquivo[len(prefixo):-len(sufixo)]
    if not CARIMBO_CANONICO.fullmatch(carimbo):
        return None
    try:
        return datetime.strptime(
            carimbo, "%Y%m%dT%H%M%S.%fZ",
        ).replace(tzinfo=UTC)
    except ValueError:
        return None


def _cabecalho_bundle(caminho: Path) -> dict[str, str] | None:
    """Refs do cabeçalho de um bundle Git autossuficiente (v2/v3).

    Pré-requisito (linha ``-``) significa história incompleta, que só
    restaura com objetos de outro repositório: não é snapshot de backup.
    Capability fora de ``object-format`` (ex.: ``filter``, bundle parcial
    sem todos os objetos) também não. Ref duplicada ou SHA zerado idem.
    """
    try:
        with caminho.open("rb") as arquivo:
            primeira = arquivo.readline(64)
            if primeira not in (b"# v2 git bundle\n", b"# v3 git bundle\n"):
                return None
            versao = 3 if primeira.startswith(b"# v3") else 2
            formato = "sha1"
            refs: dict[str, str] = {}
            lidos = 0
            while True:
                linha = arquivo.readline(4096)
                lidos += len(linha)
                if not linha or lidos > 16 * 1024 * 1024 or len(linha) == 4096:
                    return None
                if linha == b"\n":
                    break
                # Ref pode ser nao-ASCII legitima (branch em pt-BR):
                # UTF-8 estrito, como o for-each-ref devolve; byte
                # invalido continua recusando o bundle.
                texto = linha.decode("utf-8").rstrip("\n")
                if texto.startswith("@"):
                    if versao != 3 or texto not in (
                        "@object-format=sha1", "@object-format=sha256",
                    ):
                        return None
                    formato = texto.rsplit("=", 1)[1]
                    continue
                if texto.startswith("-"):
                    return None
                sha, _, ref = texto.partition(" ")
                tamanho_sha = 64 if formato == "sha256" else 40
                if (
                    not re.fullmatch(rf"[0-9a-f]{{{tamanho_sha}}}", sha)
                    or set(sha) == {"0"}
                    or not (ref == "HEAD" or ref.startswith("refs/"))
                    or ref in refs
                    or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in ref)
                ):
                    return None
                refs[ref] = sha
            if not any(ref != "HEAD" for ref in refs):
                return None
            return refs if arquivo.read(4) == b"PACK" else None
    except (OSError, UnicodeDecodeError):
        return None


def _prova_bundle(caminho: Path) -> tuple[int, frozenset[str]] | None:
    """Prova de restauração e commits alcançáveis do bundle.

    Além da contagem de refs de ``_bundle_restauravel``, devolve os
    commits alcançáveis das refs restauradas: é a identidade do
    repositório que a retenção confere antes de apagar snapshot real
    (bundle válido de outro repositório restaura, mas não é snapshot
    deste). Ref para objeto não-commit não gera commit alcançável."""
    cabecalho = _cabecalho_bundle(caminho)
    if cabecalho is None:
        return None
    esperadas = {ref: sha for ref, sha in cabecalho.items() if ref != "HEAD"}
    try:
        with tempfile.TemporaryDirectory(prefix="vtx-verificar-bundle-") as temporario:
            restaurado = Path(temporario) / "restaurado.git"
            executar(["git", "clone", "--mirror", str(caminho), str(restaurado)])
            executar(["git", "fsck", "--full", "--strict"], cwd=restaurado)
            if refs_git(restaurado) != esperadas:
                return None
            try:
                commits = executar(
                    ["git", "rev-list", "--all"], cwd=restaurado,
                ).splitlines()
            except subprocess.CalledProcessError:
                commits = []
    except (OSError, RuntimeError, subprocess.CalledProcessError):
        return None
    return len(esperadas), frozenset(commits)


def _bundle_restauravel(caminho: Path) -> int | None:
    """Prova de integridade do packfile: restaura o bundle em temporário.

    Conferir só o prefixo ``PACK`` (ou o hash do relatório, forjável em
    conjunto com o arquivo) não prova snapshot algum: pack truncado,
    corrompido, com lixo no fim, ref apontando para objeto ausente ou
    história com pré-requisito passariam. O clone espelho em diretório
    descartável valida o pack inteiro (checksum, zlib, deltas, objetos
    das refs) e o ``fsck`` valida o grafo; as refs restauradas precisam
    ser exatamente as do cabeçalho. Devolve a contagem de refs (sem
    ``HEAD``) ou ``None``. O destino do backup não é tocado; o custo é
    proporcional ao tamanho do snapshot.
    """
    prova = _prova_bundle(caminho)
    return prova[0] if prova is not None else None


def _metrica_valida(valor: object, *, aceita_nulo: bool = False) -> bool:
    if valor is None:
        return aceita_nulo
    # Teto generoso (10^12 s ≈ 31 mil anos) e comparação sem converter:
    # inteiro gigante de relatório forjado estourava math.isfinite e
    # float 1e308 estourava o timedelta da cronologia, derrubando o
    # monitoramento com exceção em vez de alerta fail-closed.
    return (
        not isinstance(valor, bool)
        and isinstance(valor, (int, float))
        and 0 <= valor <= 10**12
        and (isinstance(valor, int) or math.isfinite(valor))
    )


def _deslocar(instante: datetime, segundos: float) -> datetime:
    """Desloca sem estourar: métrica dentro do teto (10^12 s) ainda
    derrubava a cronologia com OverflowError ao subtrair do instante
    registrado; satura no limite do calendário em vez de exceção."""
    try:
        return instante + timedelta(seconds=segundos)
    except OverflowError:
        limite = datetime.max if segundos > 0 else datetime.min
        return limite.replace(tzinfo=instante.tzinfo)


def verificar_saude(
    destino: Path,
    esperados: list[str] | None = None,
    idade_maxima_horas: float = 72.0,
    agora: datetime | None = None,
) -> dict[str, object]:
    """Monitoramento fail-closed do destino: só lê, nunca apaga nem corrige.

    Alerta (saudavel=False) quando não há relatório legível, o relatório ou
    o snapshot mais recente está defasado ou no futuro, a última execução
    registrou falha, um repositório esperado falta, o bundle citado não
    existe ou diverge do tamanho registrado, ou há bundle datado mais novo
    que o relatório (execução interrompida antes de gravar o relatório).
    A saída é sanitizada: nomes, idades e alertas, sem caminho nem URL.
    Evidência inconsistente não declara saúde: chave JSON duplicada,
    instante não canônico/sem fuso, campo divergente do carimbo do nome
    do arquivo, bundle como link simbólico, tamanho não inteiro ou
    SHA-256 ausente/divergente alertam (relatório antigo sem hash alerta
    até a próxima execução gravar o hash). Bundle sem cabeçalho de bundle
    Git com ref e packfile, refs/métricas fora do formato que o script
    grava, nome duplicado só por caixa e relatório com nome não
    reconhecido também alertam: evidência forjada em conjunto não é
    saúde. Com tamanho e hash conferindo, o bundle ainda precisa
    restaurar em temporário descartável (clone espelho + fsck, refs
    idênticas às do cabeçalho e à contagem do relatório): prefixo PACK
    ou hash certo não provam integridade do packfile.
    """
    if (
        isinstance(idade_maxima_horas, bool)
        or not isinstance(idade_maxima_horas, (int, float))
        or not 0 < idade_maxima_horas <= 10**7
        or (isinstance(idade_maxima_horas, float)
            and not math.isfinite(idade_maxima_horas))
    ):
        raise ValueError("Idade máxima deve ser positiva.")
    instante = agora or datetime.now(UTC)
    limite_segundos = idade_maxima_horas * 3600
    alertas: list[dict[str, object]] = []

    def alertar(repositorio: str | None, codigo: str, detalhe: str) -> None:
        alertas.append(
            {"repositorio": repositorio, "alerta": codigo, "detalhe": detalhe},
        )

    resultado: dict[str, object] = {
        "verificado_em": instante.isoformat(),
        "idade_maxima_horas": idade_maxima_horas,
        "relatorio": None,
        "repositorios": [],
        "alertas": alertas,
        "saudavel": False,
    }
    if not destino.is_dir():
        alertar(None, "destino_ausente", "Destino de backup não existe ou não é diretório.")
        return resultado

    relatorios = sorted(
        (
            (carimbo, arquivo)
            for arquivo in destino.glob("relatorio-backup-*.json")
            if (carimbo := _instante_relatorio(arquivo.name)) is not None
        ),
        reverse=True,
    )
    nao_reconhecidos = [
        arquivo.name
        for arquivo in destino.glob("relatorio-backup-*.json")
        if _instante_relatorio(arquivo.name) is None
    ]
    if nao_reconhecidos:
        alertar(
            None, "relatorio_nao_reconhecido",
            "Há relatório com nome fora do padrão no destino; evidência não reconhecida não é ignorada.",
        )
    if not relatorios:
        alertar(None, "sem_relatorio", "Nenhum relatório de backup reconhecido no destino.")
        return resultado
    carimbo_relatorio, caminho_relatorio = relatorios[0]
    resultado["relatorio"] = caminho_relatorio.name
    if caminho_relatorio.is_symlink() or not caminho_relatorio.is_file():
        alertar(None, "relatorio_link_simbolico", "Relatório mais recente não é arquivo regular no destino.")
        return resultado

    def sem_duplicada(pares: list[tuple[str, object]]) -> dict[str, object]:
        objeto: dict[str, object] = {}
        for chave, valor in pares:
            if chave in objeto:
                raise ValueError("chave duplicada no relatório")
            objeto[chave] = valor
        return objeto

    def sem_constante(_valor: str) -> object:
        raise ValueError("constante não JSON no relatório")

    try:
        relatorio = json.loads(
            caminho_relatorio.read_text(encoding="utf-8"),
            object_pairs_hook=sem_duplicada,
            parse_constant=sem_constante,
        )
        executado_em = _instante_canonico(relatorio["executado_em"])
        itens = relatorio["repositorios"]
        duracao_total = relatorio["duracao_total_segundos"]
        if (
            executado_em is None or not isinstance(itens, list) or not itens
            or not _metrica_valida(duracao_total)
        ):
            raise ValueError("relatório sem repositórios ou sem instante canônico")
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        alertar(None, "relatorio_ilegivel", "Relatório mais recente corrompido ou incompleto.")
        return resultado
    # Duração total que recua além do início do calendário é evidência
    # montada: saturar o deslocamento sem alertar declararia saúde.
    if float(duracao_total) > (
        executado_em - datetime.min.replace(tzinfo=UTC)
    ).total_seconds():
        alertar(
            None, "metricas_inconsistentes",
            "Duração total registrada excede o calendário até a execução.",
        )
    if abs((executado_em - carimbo_relatorio).total_seconds()) > 3600:
        alertar(
            None, "relatorio_inconsistente",
            "Instante do relatório diverge do carimbo do nome do arquivo.",
        )
    # Idade pelo instante mais antigo (campo x carimbo do nome) e futuro
    # por qualquer um dos dois: carimbo futuro dentro da tolerância de
    # consistência não declara saúde.
    idade_relatorio = (instante - min(executado_em, carimbo_relatorio)).total_seconds()
    resultado["idade_relatorio_horas"] = round(idade_relatorio / 3600, 3)
    if executado_em > instante or carimbo_relatorio > instante:
        alertar(None, "relatorio_no_futuro", "Relatório mais recente tem data futura.")
    elif idade_relatorio > limite_segundos:
        alertar(
            None, "relatorio_defasado",
            "Última execução registrada excede a idade máxima.",
        )

    por_nome: dict[str, dict[str, object]] = {}
    caixas: set[str] = set()
    for item in itens:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("nome"), str)
            or not NOME_VALIDO.fullmatch(str(item["nome"]))
        ):
            alertar(None, "relatorio_item_invalido", "Item do relatório malformado ou com nome inválido.")
            continue
        nome_item = str(item["nome"])
        if nome_item in por_nome or nome_item.casefold() in caixas:
            alertar(nome_item, "repositorio_duplicado", "Repositório repetido no relatório; duplicidade não esconde falha.")
            continue
        caixas.add(nome_item.casefold())
        por_nome[nome_item] = item
    nomes = sorted(set(esperados or []) | set(por_nome))
    resumo: list[dict[str, object]] = []
    soma_duracoes = 0.0
    itens_com_duracao = 0
    for nome in nomes:
        item = por_nome.get(nome)
        entrada: dict[str, object] = {"nome": nome, "idade_snapshot_horas": None}
        resumo.append(entrada)
        if item is None:
            alertar(nome, "repositorio_ausente", "Esperado, mas fora do último relatório.")
            continue
        if item.get("status") != "ok":
            alertar(nome, "ultima_execucao_falhou", "Último relatório registra falha.")
            continue
        if item.get("integridade") != "git-fsck-e-bundle-verify-ok" or item.get(
            "restauracao",
        ) != "validada":
            alertar(nome, "integridade_nao_registrada", "Sem integridade/restauração validada.")
        refs = item.get("refs")
        ultimo_dado = item.get("ultimo_dado_recuperavel_em")
        if (
            isinstance(refs, bool) or not isinstance(refs, int) or refs < 1
            or not _metrica_valida(item.get("rto_observado_segundos"))
            or not _metrica_valida(item.get("duracao_segundos"))
            or not _metrica_valida(item.get("rpo_observado_segundos"), aceita_nulo=True)
            or (ultimo_dado is not None and _instante_canonico(ultimo_dado) is None)
        ):
            alertar(nome, "metricas_inconsistentes", "Refs/métricas fora do formato gravado pelo script.")
        elif (
            float(item["duracao_segundos"]) > float(duracao_total) + 1.001
            or float(item["rto_observado_segundos"])
            > float(item["duracao_segundos"]) + 1.001
        ):
            # O RTO é medido dentro da duração do item e o item roda
            # dentro da duração total registrada: métrica maior que o
            # intervalo que a contém é evidência montada, não medição.
            alertar(
                nome, "metricas_inconsistentes",
                "Duração/RTO do item excede o intervalo que o contém.",
            )
        if _metrica_valida(item.get("duracao_segundos")):
            soma_duracoes += float(item["duracao_segundos"])
            itens_com_duracao += 1
        snapshot = item.get("snapshot")
        if not isinstance(snapshot, str) or _instante_snapshot(nome, snapshot) is None:
            alertar(nome, "snapshot_nao_reconhecido", "Snapshot do relatório fora do padrão.")
            continue
        arquivo = destino / snapshot
        if arquivo.is_symlink():
            alertar(nome, "bundle_link_simbolico", "Bundle citado é link simbólico, não arquivo no destino.")
        elif not arquivo.is_file():
            alertar(nome, "bundle_ausente", "Bundle citado no relatório não está no destino.")
        else:
            tamanho = item.get("bundle_bytes")
            tamanho_ok = (
                not isinstance(tamanho, bool) and isinstance(tamanho, int)
                and tamanho > 0 and tamanho == arquivo.stat().st_size
            )
            if not tamanho_ok:
                alertar(nome, "bundle_divergente", "Tamanho do bundle difere do relatório.")
            hash_registrado = item.get("bundle_sha256")
            hash_ok = False
            if not isinstance(hash_registrado, str) or not SHA256_VALIDO.fullmatch(hash_registrado):
                alertar(nome, "bundle_sem_hash", "Relatório sem SHA-256 do bundle; execute o backup de novo.")
            elif not hmac.compare_digest(hash_registrado, _sha256_arquivo(arquivo)):
                alertar(nome, "bundle_hash_divergente", "Conteúdo do bundle difere do SHA-256 do relatório.")
            else:
                hash_ok = True
            # Só restaura o que já confere em tamanho e hash: bundle
            # divergente já alertou, e não se gasta clone com ele.
            if tamanho_ok and hash_ok:
                refs_bundle = _bundle_restauravel(arquivo)
                if refs_bundle is None:
                    alertar(
                        nome, "bundle_formato_invalido",
                        "Bundle não restaura íntegro (cabeçalho/packfile/refs); "
                        "hash certo não prova snapshot.",
                    )
                elif (
                    not isinstance(refs, bool) and isinstance(refs, int)
                    and refs >= 1 and refs_bundle != refs
                ):
                    alertar(
                        nome, "bundle_refs_divergentes",
                        "Contagem de refs do relatório difere das refs do bundle.",
                    )
        snapshot_em = _instante_canonico(item.get("snapshot_em"))
        if snapshot_em is None:
            alertar(nome, "snapshot_sem_data", "Snapshot sem instante canônico registrado.")
            continue
        # Cronologia do próprio relatório: o snapshot nasce durante a
        # execução que o relatório encerra (executado_em é o fim, com a
        # duração total registrada) e o RPO é a diferença declarada entre
        # snapshot e último dado recuperável. Snapshot depois do fim da
        # execução, antes do início dela ou RPO divergente das datas
        # declaradas é evidência montada, não medição.
        inicio_execucao = _deslocar(executado_em, -float(duracao_total))
        if (
            snapshot_em > _deslocar(executado_em, 1)
            or snapshot_em < _deslocar(inicio_execucao, -2)
        ):
            alertar(
                nome, "snapshot_fora_da_execucao",
                "Snapshot fora do intervalo da execução registrada.",
            )
        ultimo_instante = _instante_canonico(ultimo_dado)
        rpo_registrado = item.get("rpo_observado_segundos")
        if (ultimo_dado is None) != (rpo_registrado is None):
            alertar(
                nome, "rpo_inconsistente",
                "RPO e último dado recuperável divergem em presença.",
            )
        elif ultimo_instante is not None and _metrica_valida(rpo_registrado):
            rpo_esperado = max(
                0.0, (snapshot_em - ultimo_instante).total_seconds(),
            )
            if ultimo_instante > _deslocar(snapshot_em, 3600):
                # Dado recuperável depois do snapshot (além de relógio
                # adiantado de committer) com RPO zero é evidência
                # montada: o max(0, ...) da fórmula escondia o futuro.
                alertar(
                    nome, "rpo_inconsistente",
                    "Último dado recuperável é posterior ao snapshot.",
                )
            elif abs(float(rpo_registrado) - rpo_esperado) > 1.001:
                alertar(
                    nome, "rpo_inconsistente",
                    "RPO registrado diverge das datas declaradas.",
                )
        carimbo_snapshot = _instante_snapshot(nome, snapshot)
        if carimbo_snapshot is not None and abs(
            (snapshot_em - carimbo_snapshot).total_seconds(),
        ) > 1:
            alertar(
                nome, "snapshot_inconsistente",
                "Instante do snapshot diverge do carimbo do nome do bundle.",
            )
            snapshot_em = min(snapshot_em, carimbo_snapshot)
        idade = (instante - snapshot_em).total_seconds()
        entrada["idade_snapshot_horas"] = round(idade / 3600, 3)
        if idade < 0:
            alertar(nome, "snapshot_no_futuro", "Snapshot mais recente tem data futura.")
        elif idade > limite_segundos:
            alertar(nome, "snapshot_defasado", "Snapshot mais recente excede a idade máxima.")
        mais_novo = max(
            (
                carimbo
                for candidato in destino.glob(f"{nome}-*.bundle")
                if (carimbo := _instante_snapshot(nome, candidato.name)) is not None
            ),
            default=None,
        )
        if mais_novo is not None and mais_novo > carimbo_relatorio:
            alertar(
                nome, "bundle_sem_relatorio",
                "Há bundle mais novo que o relatório; execução pode ter sido interrompida.",
            )
    # Itens rodam em sequência dentro da duração total registrada.
    if soma_duracoes > float(duracao_total) + 1.001 * max(itens_com_duracao, 1):
        alertar(
            None, "metricas_inconsistentes",
            "Soma das durações dos itens excede a duração total registrada.",
        )
    resultado["repositorios"] = resumo
    resultado["saudavel"] = not alertas
    return resultado


def gravar_relatorio(destino: Path, relatorio: dict[str, object]) -> Path:
    instante = datetime.now(UTC)
    carimbo = instante.strftime("%Y%m%dT%H%M%S.%fZ")
    final = destino / f"relatorio-backup-{carimbo}.json"
    # Temporário com nome imprevisível criado com O_EXCL: um link
    # simbólico plantado no destino não redireciona a escrita do
    # relatório para fora dele, e o link final nunca sobrescreve um
    # relatório já existente com o mesmo carimbo.
    descritor, nome_temporario = tempfile.mkstemp(
        dir=destino, prefix=f".{final.name}.", suffix=".tmp",
    )
    temporario = Path(nome_temporario)
    try:
        with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
            arquivo.write(json.dumps(relatorio, ensure_ascii=False, indent=2) + "\n")
            arquivo.flush()
            os.fsync(arquivo.fileno())
        os.link(temporario, final)
    finally:
        temporario.unlink(missing_ok=True)
    return final


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifesto", type=Path)
    parser.add_argument(
        "--verificar", action="store_true",
        help="só monitora o destino (relatório/bundles) e sai 1 se houver alerta",
    )
    parser.add_argument("--idade-maxima-horas", type=float, default=72.0)
    parser.add_argument("--destino", type=Path, required=True)
    parser.add_argument("--retencao-diarios", type=int, default=7)
    parser.add_argument("--retencao-semanais", type=int, default=4)
    parser.add_argument("--retencao-mensais", type=int, default=3)
    parser.add_argument(
        "--aplicar-retencao", action="store_true",
        help="apaga bundles fora da retenção; sem a flag, só simula no relatório",
    )
    args = parser.parse_args()
    if args.verificar:
        try:
            esperados = (
                [repo.nome for repo in ler_manifesto(args.manifesto)]
                if args.manifesto else None
            )
            saude = verificar_saude(
                args.destino.expanduser().resolve(),
                esperados=esperados,
                idade_maxima_horas=args.idade_maxima_horas,
            )
        except (OSError, ValueError) as erro:
            print(f"Falha na verificação do backup: {erro}", file=sys.stderr)
            return 1
        print(json.dumps(saude, ensure_ascii=False, indent=2))
        return 0 if saude["saudavel"] else 1
    if args.manifesto is None:
        parser.error("--manifesto é obrigatório fora do modo --verificar")
    inicio = time.monotonic()
    try:
        politica = PoliticaRetencao(
            diarios=args.retencao_diarios,
            semanais=args.retencao_semanais,
            mensais=args.retencao_mensais,
        )
        politica.validar()
        repositorios = ler_manifesto(args.manifesto)
        destino = args.destino.expanduser().resolve()
        destino.mkdir(parents=True, exist_ok=True)
    except (OSError, ValueError) as erro:
        print(f"Falha na preparação do backup: {erro}", file=sys.stderr)
        return 1

    resultados: list[dict[str, object]] = []
    for repositorio in repositorios:
        inicio_repositorio = time.monotonic()
        try:
            resultado = espelhar(repositorio, destino)
            resultado["retencao"] = aplicar_retencao(
                destino, repositorio.nome, politica,
                aplicar=args.aplicar_retencao,
                protegido=str(resultado["snapshot"]),
            )
            resultado["status"] = "ok"
        except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as erro:
            resultado = {
                "nome": repositorio.nome,
                "status": "falha",
                "erro": redigir_origem(str(erro), repositorio.url),
                "duracao_segundos": round(time.monotonic() - inicio_repositorio, 3),
            }
        resultados.append(resultado)

    relatorio: dict[str, object] = {
        "executado_em": datetime.now(UTC).isoformat(),
        "duracao_total_segundos": round(time.monotonic() - inicio, 3),
        "destino": str(destino),
        "escopo": "snapshots bundle de refs e objetos Git; sem dados não-GitHub e sem objetos LFS",
        "repositorios": resultados,
    }
    try:
        caminho_relatorio = gravar_relatorio(destino, relatorio)
    except OSError as erro:
        print(f"Falha ao gravar relatório do backup: {erro}", file=sys.stderr)
        return 1
    print(json.dumps({**relatorio, "relatorio": caminho_relatorio.name}, ensure_ascii=False, indent=2))
    return 0 if all(item["status"] == "ok" for item in resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
