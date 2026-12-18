"""VTX-147: execução de agente em worktree descartável isolado.

Perfil de agente do guia ``knowledge/seguranca/sandbox-codigo-ia.md`` (§4),
tornado executável: o único mount gravável é a cópia descartável da tarefa
(sem ``.git``, sem segredos por nome, sem symlink nem arquivo especial),
sem rede, sem credenciais Git e sem herança do ambiente do host. O
contêiner não faz push/merge; a integração continua no host, sob os gates
de PR e revisão independente, depois de conferir o diff da cópia.

Limites honestos: isto impõe o isolamento quando o operador invoca este
runner; não força o runtime de Cursor/VS Code (piloto VTX-279) nem
substitui a imagem aprovada para o host (decisão de Samuel). A validação
de segredos é por nome/caminho conhecido e falha fechada — não prova que
um arquivo com outro nome não contenha segredo; preparar a cópia continua
sendo responsabilidade do operador. Nenhuma saída do agente é repassada:
o resultado é o exit code e os arquivos alterados na cópia descartável.
"""
from __future__ import annotations

import argparse
import ipaddress
import os
import re
import stat
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sandbox_codigo

SandboxError = sandbox_codigo.SandboxError

_MAX_ARQUIVOS = 10000
_MAX_BYTES_TOTAL = 512 * 1024 * 1024
_MAX_BYTES_ARQUIVO = 64 * 1024 * 1024
_TIMEOUT_MAX_S = 900

# Nomes que nunca entram na cópia descartável (falha fechada, §4 do guia).
# Comparação sempre em minúsculas: ".GIT/config" ou ".AWS/credentials"
# expõem o mesmo conteúdo que ".git"/".aws" numa cópia montada.
_DIRETORIOS_PROIBIDOS = {
    ".git",
    ".hg",
    ".svn",
    ".jj",
    ".sl",
    ".bzr",
    ".subversion",
    ".ssh",
    ".gnupg",
    # Chaves privadas do GnuPG fora do ".gnupg" (exportação/cópia).
    "private-keys-v1.d",
    ".aws",
    ".azure",
    ".oci",
    ".openstack",
    ".kube",
    ".docker",
    ".terraform.d",
    ".password-store",
}
# Diretórios de credencial por caminho: forma XDG dos mesmos segredos já
# recusados na forma clássica (".config/docker/config.json" guarda o
# mesmo auth de registro que ".docker/config.json"; ".config/git/config"
# pode guardar credential helper e URL com token em insteadOf).
_CAMINHOS_PROIBIDOS = {
    (".config", "gh"),
    (".config", "gcloud"),
    (".config", "hub"),
    (".config", "docker"),
    (".config", "containers"),
    (".config", "git"),
    (".config", "pip"),
    (".config", "composer"),
    (".local", "share", "keyrings"),
}
_ARQUIVOS_PROIBIDOS = {
    # Também como arquivo: .git pode ser gitfile de worktree apontando
    # para o repositório do host, e .envrc carrega segredos do direnv.
    ".git",
    ".hg",
    ".svn",
    ".jj",
    ".sl",
    ".bzr",
    ".subversion",
    ".ssh",
    ".gnupg",
    "private-keys-v1.d",
    ".aws",
    ".azure",
    ".oci",
    ".openstack",
    ".kube",
    ".docker",
    ".terraform.d",
    ".password-store",
    ".envrc",
    "envrc",
    # Configuração de ferramenta que pode embutir credencial: gitconfig
    # (credential helper/insteadOf com token), kubeconfig fora do ".kube",
    # curl/wget/authinfo (auth), pip/conda (índice com credencial),
    # yarnrc (npmAuthToken) e auth.json do Composer/Podman.
    ".gitconfig",
    "kubeconfig",
    ".curlrc",
    ".wgetrc",
    ".authinfo",
    ".yarnrc.yml",
    "pip.conf",
    ".condarc",
    "auth.json",
    "clouds.yaml",
    "secring.gpg",
    "secrets.yaml",
    "secrets.yml",
    "secrets.json",
    ".netrc",
    ".git-credentials",
    ".npmrc",
    ".pypirc",
    "credentials",
    "credentials.json",
    # Cargo (credentials.toml), Terraform (credentials.tfrc.json) e
    # variantes YAML do mesmo arquivo de credencial.
    "credentials.toml",
    "credentials.yaml",
    "credentials.yml",
    "credentials.tfrc.json",
    ".credentials",
    ".pgpass",
    ".my.cnf",
    ".boto",
    ".s3cfg",
    ".vault-token",
    ".terraformrc",
    "id_rsa",
    "id_ed25519",
    "id_ecdsa",
    "id_dsa",
}
_SUFIXOS_PROIBIDOS = (
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".ppk",
    ".kdbx",
    ".keystore",
    ".jks",
    ".tfstate",
    ".tfstate.backup",
    # Variáveis do Terraform costumam carregar segredo; kubeconfig com
    # prefixo é a forma de arquivo do ".kube" já recusado.
    ".tfvars",
    ".kubeconfig",
    # Arquivo de ambiente com qualquer prefixo: "prod.env", "app.env.local".
    ".env",
    # direnv com prefixo: "prod.envrc" carrega o mesmo segredo.
    ".envrc",
)
_SHELLS_PROIBIDOS = {
    "sh",
    "bash",
    "rbash",
    "zsh",
    "fish",
    "dash",
    "ash",
    "sash",
    "ksh",
    "mksh",
    "pdksh",
    "csh",
    "tcsh",
    "pwsh",
    "powershell",
    "cmd",
    "xonsh",
    "elvish",
    "yash",
    "nu",
    "oil",
    "osh",
}
# Cópia de backup do mesmo segredo: "cert.pem.bak" expõe o mesmo conteúdo
# que "cert.pem"; o sufixo de backup é removido e o nome base conferido.
_SUFIXOS_BACKUP = (
    ".bak",
    ".backup",
    ".old",
    ".orig",
    ".save",
    ".copy",
    ".swp",
    ".swo",
    ".tmp",
    ".un~",
    "~",
)
# Rotação numerada do mesmo arquivo: "credentials.json.1", ".netrc.bak2".
_ROTACAO = re.compile(r"\.(?:bak)?\d+$")
# Variante com separador "-" ou "_" do mesmo nome conhecido:
# ".env-backup", ".ssh-old/config", ".config/gh-old/hosts.yml" e
# "cert.pem-old" expõem o mesmo conteúdo que a forma clássica recusada.
# Nome sem ponto inicial exige qualificador de variante ou dígito, para
# "credentials-helper.py" (código sobre credencial) continuar permitido.
_QUALIFICADORES_VARIANTE = {
    "old",
    "backup",
    "bak",
    "copy",
    "orig",
    "save",
    "prod",
    "production",
    "dev",
    "development",
    "staging",
    "stage",
    "local",
    "example",
    "sample",
    "template",
    "dist",
    "novo",
    "nova",
    "copia",
    "anterior",
    "antigo",
    "velho",
    "teste",
    "test",
    "homol",
    "homologacao",
    "final",
    "real",
    "atual",
    "vigente",
    "principal",
    "master",
    "live",
    "ativo",
    "ativa",
    "oficial",
    "definitivo",
    "definitiva",
    "recente",
    "ultimo",
    "ultima",
}


def _qualificador_variante(qualificador: str) -> bool:
    """Qualificador que marca variante do mesmo arquivo, não código.

    "credentials-final", "credentials-v2", "secrets-2026.yaml" e
    "credentials-prod2" guardam o mesmo conteúdo; "credentials-helper"
    e "auth-helper.json" (código/configuração sobre credencial, sem o
    segredo) continuam permitidos.
    """
    if qualificador in _QUALIFICADORES_VARIANTE or qualificador.isdigit():
        return True
    tronco = qualificador.rstrip("0123456789")
    return tronco != qualificador and (
        tronco == "v" or tronco in _QUALIFICADORES_VARIANTE
    )
# Segmentos dos caminhos de credencial, para a forma com separador do
# mesmo diretório (".config/gh-qualquer") também recusar.
_SEGMENTOS_CAMINHO = {
    segmento for caminho in _CAMINHOS_PROIBIDOS for segmento in caminho
}


# Separadores de variante do mesmo nome: "-", "_", "+", "~", "=" e as
# demais pontuações que um nome de arquivo aceita (":", "#", "@", ";",
# ",", parênteses/colchetes/chaves etc.): "credentials:old",
# ".env#backup" e "secrets@prod.yaml" expõem o mesmo conteúdo.
_SEPARADORES_VARIANTE = (
    "-",
    "_",
    "+",
    "~",
    "=",
    ":",
    "#",
    "@",
    ";",
    ",",
    "(",
    ")",
    "[",
    "]",
    "{",
    "}",
    "!",
    "$",
    "%",
    "^",
    "&",
    "*",
    "`",
    "|",
    "'",
)
_SEPARADORES_RE = r"[-_+~=:;#@,()\[\]{}!$%^&*`'|]"
_EXTENSOES_CONFIG = ("json", "yaml", "yml", "toml", "ini", "cfg", "conf", "txt")
# Homóglifos cirílicos/gregos da mesma letra latina: ".\u0435nv",
# "cred\u0435ntials", ".\u0455sh" ou "/bin/b\u0430sh" são a mesma grafia
# disfarçada do nome conhecido e expõem o mesmo conteúdo.
_HOMOGLIFOS = str.maketrans(
    {
        "\u0430": "a",
        "\u03b1": "a",
        "\u0441": "c",
        "\u03f2": "c",
        "\u0501": "d",
        "\u0435": "e",
        "\u0454": "e",
        "\u0261": "g",
        "\u04bb": "h",
        "\u0456": "i",
        "\u03b9": "i",
        "\u0458": "j",
        "\u03ba": "k",
        "\u04cf": "l",
        "\u03bc": "m",
        "\u03b7": "n",
        "\u043e": "o",
        "\u03bf": "o",
        "\u0440": "p",
        "\u03c1": "p",
        "\u0455": "s",
        "\u03c4": "t",
        "\u03c5": "u",
        "\u03bd": "v",
        "\u0445": "x",
        "\u03c7": "x",
        "\u0443": "y",
        "\u03b3": "y",
        # Letras latinas que não decompõem em NFKD: "\u00e6"->"ae",
        # "\u0153"->"oe", "\u00df"->"ss", "\u00f8"->"o",
        # "\u0142"->"l", "\u0111"->"d", "\u00f0"->"d",
        # "\u00fe"->"th", "\u0131"->"i".
        "\u00e6": "ae",
        "\u0153": "oe",
        "\u00df": "ss",
        "\u00f8": "o",
        "\u0142": "l",
        "\u0111": "d",
        "\u00f0": "d",
        "\u00fe": "th",
        "\u0131": "i",
    }
)


def _normalizar(nome: str) -> str:
    """Grafia comparável do nome: NFKC, minúsculas, sem disfarce invisível.

    "cred\u200bentials", ".e\u200bnv", ".ssh\u200b" ou ".env" com ponto
    fullwidth expõem o mesmo conteúdo que o nome conhecido; a
    comparação remove invisível/controle/marca combinante e espaço e
    dobra homóglifo cirílico/grego para a letra latina correspondente.
    A decomposição NFKD também dobra acento pré-composto: a mesma
    grafia disfarçada com acento expõe o mesmo conteúdo.
    """
    nfkc = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", nome))
    return "".join(
        caractere
        for caractere in nfkc.lower().translate(_HOMOGLIFOS)
        if not caractere.isspace()
        and unicodedata.category(caractere) not in {"Cf", "Cc", "Mn"}
    ).rstrip(".")


def _base_sem_backup(minusculo: str) -> str:
    """Remove sufixos de backup/rotação repetidos e confere o nome base."""
    base = minusculo.rstrip(".")
    while True:
        for sufixo in _SUFIXOS_BACKUP:
            if base.endswith(sufixo) and len(base) > len(sufixo):
                base = base[: -len(sufixo)].rstrip(".")
                break
        else:
            rotacao = _ROTACAO.search(base)
            if rotacao and rotacao.start() > 0:
                base = base[: rotacao.start()].rstrip(".")
                continue
            return base


def _variante_conhecida(minusculo: str) -> bool:
    """Nome conhecido com separador e qualificador de variante.

    Dotfile conhecido recusa com qualquer separador (".ssh-old",
    ".netrc-qualquer"); nome sem ponto inicial exige qualificador ou
    dígito ("credentials-old", "auth.json-novo"), sem bloquear código
    como "credentials-helper.py". A forma com qualificador no meio
    ("secrets-old.yaml", "auth-old.json") também é a mesma variante.
    """
    for nome in _ARQUIVOS_PROIBIDOS:
        if minusculo.startswith(nome) and len(minusculo) > len(nome):
            if minusculo[len(nome)] in _SEPARADORES_VARIANTE:
                resto = minusculo[len(nome) + 1 :]
                if nome.startswith(".") or resto[:1].isdigit():
                    return True
                qualificador = re.split(
                    r"[.]|" + _SEPARADORES_RE, resto, maxsplit=1
                )[0]
                if _qualificador_variante(qualificador):
                    return True
        if "." in nome and not nome.startswith("."):
            tronco = nome.split(".", 1)[0]
            if minusculo.startswith(tronco) and len(minusculo) > len(tronco):
                if minusculo[len(tronco)] in _SEPARADORES_VARIANTE:
                    resto = minusculo[len(tronco) + 1 :]
                    qualificador = re.split(
                        r"[.]|" + _SEPARADORES_RE, resto, maxsplit=1
                    )[0]
                    if _qualificador_variante(qualificador):
                        return True
    return False


def _variante_prefixo_numerica(minusculo: str) -> bool:
    """Nome conhecido com prefixo de variante ou sufixo numérico colado.

    "old-credentials", "my-credentials.json", "credentials2" e
    "secrets2.yaml" guardam o mesmo conteúdo que a forma clássica.
    Código sobre credencial continua permitido: "credentials-helper.py"
    e "test-credentials.py" não são a forma de arquivo de credencial.
    Só operações de string: a varredura confere até 10.000 nomes e
    regex compilada por nome/separador estouraria o cache de padrões.
    """
    for nome in _ARQUIVOS_PROIBIDOS:
        # Sufixo numérico colado: "credentials2", "credentials2.json".
        if minusculo.startswith(nome):
            resto = minusculo[len(nome) :]
            digitos = resto[: len(resto) - len(resto.lstrip("0123456789"))]
            if digitos and (len(digitos) == len(resto) or resto[len(digitos)] == "."):
                return True
        if "." in nome and not nome.startswith("."):
            tronco, extensao = nome.split(".", 1)
            # "secrets2.yaml", "auth2.json".
            if minusculo.startswith(tronco) and minusculo.endswith("." + extensao):
                meio = minusculo[len(tronco) : -len(extensao) - 1]
                if meio.isdigit():
                    return True
        # Prefixo com separador e nome no fim: "old-credentials" e
        # também com ponto, "my.secrets.yaml"/"my.credentials.json"
        # (código "test.credentials.py" continua permitido); nome com
        # extensão de configuração após o prefixo também recusa:
        # "my-credentials.json".
        if minusculo.endswith(nome) and len(minusculo) > len(nome):
            if minusculo[-len(nome) - 1] in (*_SEPARADORES_VARIANTE, "."):
                return True
        for extensao_config in _EXTENSOES_CONFIG:
            alvo = nome + "." + extensao_config
            if minusculo.endswith(alvo) and len(minusculo) > len(alvo):
                if minusculo[-len(alvo) - 1] in (*_SEPARADORES_VARIANTE, "."):
                    return True
    return False


def _nome_conhecido(minusculo: str) -> bool:
    # Arquivo de ambiente em qualquer grafia de separador: ".env",
    # ".env-backup", ".env_old", ".env2", "env.local", "prod.env-old".
    if (
        re.match(rf"\.env($|[.]|{_SEPARADORES_RE}|\d)", minusculo)
        or re.match(rf"env([.]|{_SEPARADORES_RE})", minusculo)
        or re.search(rf"\.env($|[.]|{_SEPARADORES_RE}|\d)", minusculo)
    ):
        return True
    if minusculo in _ARQUIVOS_PROIBIDOS:
        return True
    # Nome conhecido com extensão extra expõe o mesmo conteúdo:
    # "credentials.json.txt", "cert.pem.txt", "prod.tfvars.json".
    if any(minusculo.startswith(nome + ".") for nome in _ARQUIVOS_PROIBIDOS):
        return True
    if _variante_conhecida(minusculo) or _variante_prefixo_numerica(minusculo):
        return True
    # Sufixo conhecido seguido de separador: "cert.pem-old",
    # "private.key_backup".
    for sufixo in _SUFIXOS_PROIBIDOS:
        posicao = minusculo.find(sufixo)
        while posicao != -1:
            seguinte = posicao + len(sufixo)
            if seguinte < len(minusculo) and minusculo[seguinte] in (
                ".",
                *_SEPARADORES_VARIANTE,
            ):
                return True
            posicao = minusculo.find(sufixo, posicao + 1)
    if minusculo.startswith("id_") and not minusculo.endswith(".pub"):
        return True
    # Chave privada com separador trocado, ausente ou com prefixo:
    # "id-rsa", "id.rsa", "idrsa", "id-rsa2", "my-id-rsa" (exceto .pub).
    if re.search(
        rf"(^|[.]|{_SEPARADORES_RE})id([.]|{_SEPARADORES_RE})?"
        rf"(rsa|ed25519|ecdsa|dsa)(\d+)?($|[.]|{_SEPARADORES_RE})",
        minusculo,
    ) and not minusculo.endswith(".pub"):
        return True
    return minusculo.endswith(_SUFIXOS_PROIBIDOS)


def _nome_proibido(nome: str) -> bool:
    minusculo = _normalizar(nome)
    return _nome_conhecido(minusculo) or _nome_conhecido(_base_sem_backup(minusculo))


def _caminho_proibido(partes: tuple[str, ...]) -> bool:
    """Trecho contíguo do caminho é diretório de credencial conhecido.

    A forma de backup do diretório (".config/docker.bak", ".config/gh.bak")
    guarda o mesmo conteúdo e também recusa.
    """
    def _segmento(parte: str) -> str:
        base = _base_sem_backup(_normalizar(parte))
        while True:
            variante = re.search(rf"{_SEPARADORES_RE}([a-z]+|\d+)$", base)
            if variante and (
                variante.group(1).isdigit()
                or variante.group(1) in _QUALIFICADORES_VARIANTE
                or base[: variante.start()] in _SEGMENTOS_CAMINHO
            ):
                base = base[: variante.start()]
                continue
            rotacao = re.search(r"\d+$", base)
            if rotacao and base[: rotacao.start()] in _SEGMENTOS_CAMINHO:
                base = base[: rotacao.start()]
                continue
            return base

    normalizadas = tuple(_segmento(parte) for parte in partes)
    return any(
        normalizadas[i : i + len(caminho)] == caminho
        for caminho in _CAMINHOS_PROIBIDOS
        for i in range(len(normalizadas) - len(caminho) + 1)
    )


def _pontos_de_montagem(mountinfo: Path | None = None) -> set[Path]:
    """Pontos de montagem do processo (Linux), sem ecoar caminho algum."""
    padrao = mountinfo is None
    if padrao:
        mountinfo = Path("/proc/self/mountinfo")
    erro_montagem = "ponto de montagem ou outro sistema de arquivos na cópia"
    try:
        info = mountinfo.lstat()
    except FileNotFoundError:
        # No Linux o mountinfo padrão sempre existe: ausência é /proc
        # mascarado, não "sem montagem". Fora do Linux (ou caminho
        # sintético ausente) segue conjunto vazio e o dispositivo da
        # raiz contra o pai continua valendo.
        if padrao and sys.platform.startswith("linux"):
            raise SandboxError(erro_montagem) from None
        return set()
    except OSError as erro:
        raise SandboxError(erro_montagem) from erro
    if not stat.S_ISREG(info.st_mode):
        # Symlink (inclusive quebrado, que exists() trataria como
        # ausente), diretório, FIFO ou dispositivo no lugar do
        # mountinfo é mascaramento: recusa em vez de confiar ou travar.
        raise SandboxError(erro_montagem)
    try:
        with mountinfo.open("rb") as arquivo:
            bruto_bytes = arquivo.read(16 * 1024 * 1024 + 1)
    except OSError as erro:
        # Mountinfo presente mas ilegível não pode virar "sem montagem":
        # bind mount do mesmo dispositivo escaparia sem detecção.
        raise SandboxError(erro_montagem) from erro
    if len(bruto_bytes) > 16 * 1024 * 1024:
        raise SandboxError(erro_montagem)

    def desescapar(bruto: str) -> str:
        # O kernel escapa só espaço, tabulação, quebra de linha e a
        # própria barra invertida, em octal. Qualquer outra sequência
        # com barra (ex.: \\057 para "/") é mountinfo forjado que
        # esconderia o ponto de montagem real: recusa fail-closed.
        escapes = {"040": " ", "011": "\t", "012": "\n", "134": "\\"}
        partes = []
        indice = 0
        while indice < len(bruto):
            if bruto[indice] != "\\":
                partes.append(bruto[indice])
                indice += 1
                continue
            codigo = bruto[indice + 1 : indice + 4]
            if codigo not in escapes:
                raise SandboxError(erro_montagem)
            partes.append(escapes[codigo])
            indice += 4
        return "".join(partes)

    def caminho_canonico(bruto: str) -> Path:
        caminho = desescapar(bruto)
        # Ponto de montagem apagado depois de montado ganha o sufixo
        # "//deleted" do kernel; sem removê-lo, ele não casaria com a
        # raiz e o bind mount passaria atrás do nome apagado.
        if caminho.endswith("//deleted"):
            # Prefixo vazio ("//deleted" sozinho) viraria "/" e
            # satisfaria a montagem da raiz sem ela existir: o
            # kernel emite o caminho original antes do sufixo.
            caminho = caminho[: -len("//deleted")]
            if not caminho:
                raise SandboxError(erro_montagem)
        segmentos = caminho.split("/")
        # O kernel emite caminho absoluto canônico. Forma relativa,
        # com "//", "/./", "/../" ou barra final não casaria com a
        # raiz resolvida e esconderia o bind mount: recusa.
        if caminho != "/" and (
            segmentos[0] != ""
            or any(segmento in ("", ".", "..") for segmento in segmentos[1:])
        ):
            raise SandboxError(erro_montagem)
        return Path(caminho)

    pontos = set()
    ids = set()

    def numero(campo: str) -> bool:
        # O kernel emite inteiro ASCII sem zero à esquerda; dígito
        # Unicode ou "01" é mountinfo forjado (e furaria a unicidade
        # do id de montagem, comparada como texto). Id de montagem é
        # inteiro do kernel: forma desmedida também é forjada.
        return len(campo) <= 10 and bool(
            re.fullmatch(r"0|[1-9][0-9]*", campo)
        )

    def escape_valido(campo: str) -> bool:
        # Em qualquer campo, barra só aparece nos quatro escapes
        # octais do kernel (espaço, tabulação, quebra de linha e a
        # própria barra); "\057" na fonte ou nas opções é forjado.
        return all(
            campo[indice + 1 : indice + 4]
            in ("040", "011", "012", "134")
            for indice, caractere in enumerate(campo)
            if caractere == "\\"
        )

    def opcoes_validas(campo: str) -> bool:
        # Opções e super-opções do kernel começam com rw/ro, sem
        # rw+ro contraditórios, sem chave repetida e sem valor
        # vazio; chave do kernel começa com letra e não termina
        # em pontuação. rw/ro são flags sem valor: "rw,ro=x" ou
        # "ro,rw=x" codifica o modo contraditório em valor e o
        # kernel nunca emite, em nenhum dos dois campos (a
        # divergência entre os campos, porém, é legítima em bind
        # remount: opções ro com super-opções rw e vice-versa).
        # O mesmo vale para as demais flags genéricas sem valor
        # (nosuid, noexec, sync, relatime, seclabel...): flag com
        # valor, variante em caixa alta ("RW", "Ro=x") ou par
        # contraditório no mesmo campo ("suid,nosuid",
        # "sync,async", "relatime,noatime") é forma que o kernel
        # nunca emite. O mesmo vale para pares de sistema de
        # arquivos específico no mesmo campo ("discard,nodiscard",
        # "discard=async,nodiscard", "barrier=1,nobarrier",
        # "hard,soft", "ssd,nossd", "compress=zstd,nocompress"):
        # são o mesmo estado booleano, e o kernel emite no máximo
        # um lado, na grafia canônica em caixa baixa; flag
        # específica com valor ("hard=x", "nodiscard=x") ou em
        # caixa alta ("DISCARD", "Hard") também é forjada. Chave
        # que legitimamente leva valor em algum sistema
        # (discard=async, barrier=1, compress=zstd,
        # space_cache=v2, uuid=on, dax=always, data=ordered,
        # errors=remount-ro) não é bloqueada por levar valor, só
        # pelo par contraditório ou pela caixa. Valor também não
        # leva controle cru (CR,
        # demais C0, DEL): o kernel escapa em octal o que é
        # separador e não emite controle em valor de opção.
        # Forma fora disso é campo deslocado/forjado.
        if (
            any(
                ord(caractere) < 0x20 or ord(caractere) == 0x7F
                for caractere in campo
            )
            or not re.fullmatch(
                r"(rw|ro)(,[A-Za-z_]([A-Za-z0-9_.-]*[A-Za-z0-9_])?"
                r"(=[^,]*)?)*",
                campo,
            )
            or not escape_valido(campo)
        ):
            return False
        partes = campo.split(",")
        chaves = [parte.split("=", 1)[0] for parte in partes]
        # Flags genéricas que o kernel emite só sem valor e em
        # caixa baixa; chave com valor ou em caixa alta com esse
        # nome é forjada. Opção com valor legítimo (discard=async,
        # errors=remount-ro, context=...) não está na lista.
        flags_sem_valor = {
            "rw", "ro", "suid", "nosuid", "dev", "nodev", "exec",
            "noexec", "sync", "async", "dirsync", "mand", "nomand",
            "atime", "noatime", "diratime", "nodiratime", "relatime",
            "strictatime", "lazytime", "nolazytime", "iversion",
            "noiversion", "seclabel", "acl", "noacl", "user_xattr",
            "nouser_xattr", "private", "shared", "slave",
            "unbindable",
            # Flags de sistema de arquivos específico que o kernel
            # emite só sem valor e em caixa baixa. Chave com valor
            # legítimo em algum sistema (discard, barrier,
            # compress, space_cache, uuid, dax, quota, data,
            # errors, context...) fica fora desta lista e só entra
            # no par contraditório e na conferência de caixa.
            "nodiscard", "nobarrier", "hard", "soft",
            "delalloc", "nodelalloc", "block_validity",
            "noblock_validity", "journal_checksum",
            "nojournal_checksum", "journal_async_commit",
            "nojournal_async_commit", "dioread_lock",
            "dioread_nolock", "auto_da_alloc", "noauto_da_alloc",
            "oldalloc", "orlov", "bh", "nobh", "noload", "nodebug",
            "attr2", "noattr2", "inode32", "inode64", "bigtime",
            "nobigtime", "inobtcount", "noinobtcount", "reflink",
            "noreflink", "nouuid", "nodax", "wsync", "filestreams",
            "rtinherit", "nortinherit", "grpid", "nogrpid",
            "bsdgroups", "sysvgroups", "usrquota", "uquota",
            "grpquota", "gquota", "prjquota", "pquota", "noquota",
            "ssd", "nossd", "ssd_spread", "nospace_cache",
            "autodefrag", "noautodefrag", "datacow", "nodatacow",
            "datasum", "nodatasum", "nocompress", "flushoncommit",
            "noflushoncommit", "treelog", "notreelog", "check_int",
            "nocheck_int", "check_int_data", "nocheck_int_data",
            "enospc_debug", "noenospc_debug",
            "user_subvol_rm_allowed", "ref_verify", "skip_balance",
            "clear_cache", "gc_merge", "nogc_merge",
            "extent_cache", "noextent_cache", "inline_xattr",
            "noinline_xattr", "inline_data", "noinline_data",
            "inline_dentry", "noinline_dentry", "flush_merge",
            "noflush_merge", "atgc", "noatgc",
            "disable_roll_forward", "norecovery", "fastboot",
            "inlinecrypt", "test_dummy_encryption",
            "bg", "fg", "tcp", "udp", "lock", "nolock", "cto",
            "nocto", "ac", "noac", "fsc", "nofsc", "rdirplus",
            "nordirplus", "sharecache", "nosharecache", "resvport",
            "noresvport", "migration", "nomigration", "sloppy",
            "posix", "intr", "nointr", "serverino", "noserverino",
            "setuids", "nosetuids", "dynperm", "nodynperm",
            "mapchars", "nomapchars", "cifsacl", "nocifsacl",
            "brl", "nobrl", "seal", "noseal", "noperm", "nounix",
            "directio", "strictcache", "mfsymlinks", "sfu",
            "rwpidforward", "forceuid", "forcegid", "multiuser",
            "forcemand", "nosync", "nodirsync", "symfollow",
            "nosymfollow", "async_read", "sync_read",
            "default_permissions", "allow_other", "big_writes",
            "dcache", "nodcache", "rbytes", "norbytes",
            "asyncreaddir", "noasyncreaddir", "osdkeepalive",
            "flush", "noflush", "showexec", "quiet", "rodir",
            "numtail", "nonumtail", "usefree", "sys_immutable",
            "utf8", "nocase", "sparse", "nosparse", "showmeta",
            "noshowmeta", "hide_dot_files", "nohide_dot_files",
            "windows_names", "nowindows_names", "prealloc",
            "rock", "norock", "joliet", "nojoliet", "unhide",
            "cruft", "nointegrity", "tail", "notail",
            "hashed_relocation", "nohashed_relocation",
            "userxattr", "nouserxattr", "volatile", "novolatile",
            "memory_recursiveprot", "nsdelegate", "posixacl",
            "noposixacl", "xattr", "noxattr", "clone_children",
            "noclone_children", "cpu", "cpuacct", "cpuset",
            "blkio", "devices", "freezer", "net_cls", "net_prio",
            "perf_event", "hugetlb", "pids", "rdma", "misc",
            "systemd", "indirect", "nofsync", "kmsg_dump",
            "newinstance", "noswap", "loose", "fscache",
            # Revisão independente: lado de par que só estava no
            # par contraditório também é flag sem valor
            # ("load=x", "quota=x", "swap=x" passavam), e flags
            # específicas fora da lista (largeio/ikeep do XFS,
            # sign/forcedirectio do CIFS, allow_root do FUSE,
            # nologreplay do btrfs, uqnoenforce e afins).
            "load", "debug", "perm", "unix", "integrity",
            "direct", "swap", "quota", "largeio",
            "nolargeio", "ikeep", "noikeep", "nowsync",
            "nofilestreams", "sign", "nosign", "allow_root",
            "forcedirectio", "mapposix", "resilienthandles",
            "persistenthandles", "nostrictsync", "swalloc",
            "nologreplay", "uqnoenforce", "gqnoenforce",
            "pqnoenforce",
            # Revisão independente rodada das 06:50: flags dos
            # pares restantes (orphan_file do ext4, localio do
            # NFS, norwpidforward do CIFS, data_flush do F2FS)
            # também só sem valor e em caixa baixa.
            "orphan_file", "noorphan_file", "localio",
            "nolocalio", "norwpidforward", "data_flush",
            "nodata_flush",
            # Revisão rodada das 12:05: flags restantes do
            # mesmo mecanismo (noforceuid/noforcegid e
            # strictsync do CIFS, auto_unmount do FUSE,
            # bsddf/minixdf e noalign do ext4/XFS,
            # undelete/nostrict do UDF e dotsOK do vfat na
            # grafia mista canônica) só sem valor.
            "noforceuid", "noforcegid", "strictsync",
            "auto_unmount", "bsddf", "minixdf", "noalign",
            "undelete", "nostrict", "dotsOK",
        }
        # Pares que o kernel nunca emite juntos no mesmo campo:
        # genéricos, de sistema de arquivos específico e o lado
        # com valor do mesmo estado (discard=async com nodiscard,
        # barrier=1 com nobarrier, compress=zstd com nocompress,
        # space_cache=v2 com nospace_cache, uuid=on com nouuid,
        # dax=always com nodax). relatime/noatime/strictatime/
        # atime são um eixo só e diratime/nodiratime outro
        # (nodiratime coexiste com qualquer eixo atime, mas nunca
        # com diratime); eixos de sinônimos do mesmo estado
        # (user_xattr/userxattr, grpid/bsdgroups, mand/forcemand,
        # acl/posixacl, usrquota/uquota...) também emitem no
        # máximo uma forma por campo. Opções que coexistem
        # legitimamente não viram par: usrquota com grpquota e
        # prjquota, ssd com ssd_spread, compress_extension com
        # nocompress_extension, sync com dirsync, acl com
        # user_xattr, eixo atime único com nodiratime.
        pares_contraditorios = (
            {"rw", "ro"},
            {"suid", "nosuid"},
            {"dev", "nodev"},
            {"exec", "noexec"},
            {"sync", "async"},
            {"sync", "nosync"},
            {"dirsync", "nodirsync"},
            {"dirsync", "nosync"},
            {"symfollow", "nosymfollow"},
            {"lazytime", "nolazytime"},
            {"iversion", "noiversion"},
            {"diratime", "nodiratime"},
            {"discard", "nodiscard"},
            {"barrier", "nobarrier"},
            {"hard", "soft"},
            {"delalloc", "nodelalloc"},
            {"block_validity", "noblock_validity"},
            {"journal_checksum", "nojournal_checksum"},
            {"journal_async_commit", "nojournal_async_commit"},
            {"dioread_lock", "dioread_nolock"},
            {"auto_da_alloc", "noauto_da_alloc"},
            {"oldalloc", "orlov"},
            {"bh", "nobh"},
            {"load", "noload"},
            {"debug", "nodebug"},
            {"attr2", "noattr2"},
            {"inode32", "inode64"},
            {"bigtime", "nobigtime"},
            {"inobtcount", "noinobtcount"},
            {"reflink", "noreflink"},
            {"uuid", "nouuid"},
            {"dax", "nodax"},
            {"rtinherit", "nortinherit"},
            {"quota", "noquota"},
            {"usrquota", "noquota"},
            {"uquota", "noquota"},
            {"grpquota", "noquota"},
            {"gquota", "noquota"},
            {"prjquota", "noquota"},
            {"pquota", "noquota"},
            {"ssd", "nossd"},
            {"space_cache", "nospace_cache"},
            {"autodefrag", "noautodefrag"},
            {"datacow", "nodatacow"},
            {"datasum", "nodatasum"},
            {"compress", "nocompress"},
            {"compress-force", "nocompress"},
            # compress= e compress-force= são o mesmo eixo
            # do btrfs: o kernel emite no máximo um dos dois.
            {"compress", "compress-force"},
            {"flushoncommit", "noflushoncommit"},
            {"treelog", "notreelog"},
            {"check_int", "nocheck_int"},
            {"check_int_data", "nocheck_int_data"},
            {"enospc_debug", "noenospc_debug"},
            {"gc_merge", "nogc_merge"},
            {"extent_cache", "noextent_cache"},
            {"inline_xattr", "noinline_xattr"},
            {"inline_data", "noinline_data"},
            {"inline_dentry", "noinline_dentry"},
            {"flush_merge", "noflush_merge"},
            {"atgc", "noatgc"},
            {"bg", "fg"},
            {"tcp", "udp"},
            {"lock", "nolock"},
            {"cto", "nocto"},
            {"ac", "noac"},
            {"fsc", "nofsc"},
            {"rdirplus", "nordirplus"},
            {"sharecache", "nosharecache"},
            {"resvport", "noresvport"},
            {"migration", "nomigration"},
            {"intr", "nointr"},
            {"serverino", "noserverino"},
            {"setuids", "nosetuids"},
            {"dynperm", "nodynperm"},
            {"mapchars", "nomapchars"},
            {"cifsacl", "nocifsacl"},
            {"brl", "nobrl"},
            {"seal", "noseal"},
            {"perm", "noperm"},
            {"unix", "nounix"},
            {"async_read", "sync_read"},
            {"dcache", "nodcache"},
            {"rbytes", "norbytes"},
            {"asyncreaddir", "noasyncreaddir"},
            {"flush", "noflush"},
            {"case", "nocase"},
            {"sparse", "nosparse"},
            {"showmeta", "noshowmeta"},
            {"hide_dot_files", "nohide_dot_files"},
            {"windows_names", "nowindows_names"},
            {"rock", "norock"},
            {"joliet", "nojoliet"},
            {"integrity", "nointegrity"},
            {"tail", "notail"},
            {"hashed_relocation", "nohashed_relocation"},
            {"volatile", "novolatile"},
            {"xattr", "noxattr"},
            {"clone_children", "noclone_children"},
            {"direct", "indirect"},
            {"fsync", "nofsync"},
            {"swap", "noswap"},
            {"loose", "fscache"},
            # Revisão independente: pares específicos que ainda
            # passavam no mesmo campo (XFS largeio/ikeep, CIFS
            # sign/nosign) e sinônimo do mesmo estado
            # (disable_roll_forward é o norecovery do F2FS;
            # noquota com uqnoenforce e afins do XFS).
            {"largeio", "nolargeio"},
            {"ikeep", "noikeep"},
            {"wsync", "nowsync"},
            {"filestreams", "nofilestreams"},
            {"sign", "nosign"},
            {"disable_roll_forward", "norecovery"},
            {"noquota", "uqnoenforce"},
            {"noquota", "gqnoenforce"},
            {"noquota", "pqnoenforce"},
            # Revisão independente rodada das 06:50: pares
            # específicos restantes no mesmo campo
            # (orphan_file/noorphan_file do ext4,
            # localio/nolocalio do NFS, rwpidforward/
            # norwpidforward e mfsymlinks/sfu do CIFS — esquema
            # de symlink é estado único —, data_flush/
            # nodata_flush do F2FS) e sinônimo quota ao lado do
            # tipo de quota (o kernel emite usrquota/grpquota/
            # prjquota, nunca quota junto do tipo).
            {"orphan_file", "noorphan_file"},
            {"localio", "nolocalio"},
            {"rwpidforward", "norwpidforward"},
            {"data_flush", "nodata_flush"},
            {"mfsymlinks", "sfu"},
            {"quota", "usrquota"},
            {"quota", "grpquota"},
            {"quota", "prjquota"},
            {"quota", "uquota"},
            {"quota", "gquota"},
            {"quota", "pquota"},
            # Follow-up rodada das 07:20: sinônimo de valor de
            # eixo em chave não enumerada — cache= do CIFS/9p é
            # o mesmo estado que directio/forcedirectio
            # (cache=none) e strictcache (cache=strict), e
            # directio/forcedirectio nunca coexistem com
            # strictcache; allow_other e allow_root do FUSE são
            # o mesmo eixo de acesso (allow_other é superconjunto
            # de allow_root), nunca os dois no mesmo campo.
            # directio com forcedirectio segue permitido: são
            # formas distintas que podem coexistir.
            {"cache", "directio"},
            {"cache", "forcedirectio"},
            {"cache", "strictcache"},
            {"directio", "strictcache"},
            {"forcedirectio", "strictcache"},
            {"allow_other", "allow_root"},
            # Revisão independente rodada das 07:20: cache= do
            # 9p/CIFS também nunca coexiste com a flag do mesmo
            # estado (loose/fscache do 9p, fsc do cachefiles).
            {"cache", "loose"},
            {"cache", "fscache"},
            {"cache", "fsc"},
            # Revisão rodada das 12:05: mesmo eixo em duas
            # grafias (strictsync/nostrictsync e
            # forceuid/noforceuid, forcegid/noforcegid do
            # CIFS; bsddf/minixdf do ext4).
            {"strictsync", "nostrictsync"},
            {"forceuid", "noforceuid"},
            {"forcegid", "noforcegid"},
            {"bsddf", "minixdf"},
        )
        eixos_contraditorios = (
            {"atime", "noatime", "relatime", "strictatime"},
            # Propagação é estado único: private/shared/slave/
            # unbindable nunca coexistem no mesmo campo.
            {"private", "shared", "slave", "unbindable"},
            {"user_xattr", "nouser_xattr", "userxattr",
             "nouserxattr"},
            {"grpid", "nogrpid", "bsdgroups", "sysvgroups"},
            {"mand", "nomand", "forcemand"},
            {"acl", "noacl", "posixacl", "noposixacl"},
            {"usrquota", "uquota"},
            {"grpquota", "gquota"},
            {"prjquota", "pquota"},
        )
        # Chaves com valor legítimo cuja grafia canônica do
        # kernel é caixa baixa: variante em caixa alta ("DATA=",
        # "Errors=", "VERS=") é forjada, mas o valor segue livre
        # (errors=remount-ro, data=ordered, context=...). A
        # grafia mista legítima conhecida (dotsOK do vfat) fica
        # fora de propósito.
        chaves_valor_conhecidas = {
            "vers", "nfsvers", "proto", "sec", "rsize", "wsize",
            "minorversion", "mountaddr", "case", "fsync",
            "timeo", "retrans", "actimeo", "acregmin", "acregmax",
            "acdirmin", "acdirmax", "namlen", "port", "mountport",
            "mountvers", "mountproto", "lookupcache", "local_lock",
            "clientaddr", "addr", "xprtsec", "nconnect",
            "max_connect", "data", "data_err", "errors", "commit",
            "journal_ioprio", "usrjquota", "grpjquota", "jqfmt",
            "stripe", "sb", "init_itable", "max_batch_time",
            "min_batch_time", "resize", "logbufs", "logbsize",
            "logdev", "rtdev", "rtextsize", "sunit", "swidth",
            "allocsize", "subvol", "subvolid", "device", "ratio",
            "metadata_ratio", "max_inline", "thread_pool",
            "alloc_start", "rescue", "fragment",
            "check_int_print_mask", "active_logs",
            "background_gc", "discard_unit", "alloc_mode",
            "fsync_mode", "checkpoint", "compress_algorithm",
            "compress_log_size", "compress_extension",
            "nocompress_extension", "memory", "block_unit",
            "unusable_cap", "cache", "trans", "access", "msize",
            "dfltuid", "dfltgid", "afid", "aname", "uname",
            "lowerdir", "upperdir", "workdir", "redirect_dir",
            "metacopy", "index", "xino", "nfs_export", "user_id",
            "group_id", "max_read", "blksize", "size",
            "nr_inodes", "mode", "uid", "gid", "mpol", "huge",
            "pagesize", "min_size", "hidepid", "subset",
            "ptmxmode", "fd", "pgrp", "timeout", "minproto",
            "maxproto", "iocharset", "codepage", "shortname",
            "tz", "time_offset", "check", "umask", "fmask",
            "dmask", "file_mode", "dir_mode", "domain",
            "username", "cruid", "backupuid", "backupgid",
            "echo_interval", "rasize", "bsize", "snapshot",
            "cache_strategy", "threads", "hash", "context",
            "fscontext", "defcontext", "rootcontext", "map",
            "block", "session", "sbsector", "creator", "type",
            "name", "recover_session", "osd_idle_ttl",
            "crush_location", "write_from_replica",
            "snapdirname", "mds_namespace",
            # Revisão rodada das 06:50: chaves com valor do FUSE
            # em caixa alta (FSNAME=, SUBTYPE=) também forjadas.
            "fsname", "subtype", "rootmode",
            # Revisão rodada das 12:05: chaves com valor
            # restantes em caixa alta também forjadas
            # (pipe_ino do autofs, nr_blocks do tmpfs,
            # snapshot/map do CIFS/iso9660, fatal_errors do
            # btrfs, limites do FUSE, reserva do F2FS,
            # journal do ext4, allow_utime do exfat e
            # sessão/bloco do UDF).
            "pipe_ino", "nr_blocks", "map",
            "fatal_errors", "max_background",
            "congestion_threshold", "time_gran",
            "reserve_root", "resuid", "resgid",
            "journal_dev", "max_dir_size_kb",
            "inodel_readahead_blks", "allow_utime",
            "session", "lastblock", "fileset", "rootdir",
            "anchor",
        }
        chaves_conhecidas = (
            flags_sem_valor
            | chaves_valor_conhecidas
            | {chave for par in pares_contraditorios for chave in par}
            | {chave for eixo in eixos_contraditorios for chave in eixo}
        )
        # Domínio de valor enumerado: chave cujo valor do kernel
        # é um conjunto fechado (cache= do CIFS/9p, fsync= do
        # overlay, case= do vfat, rescue= do btrfs) com valor
        # fora do domínio ou em caixa alta (cache=x, cache=NONE,
        # fsync=x, case=x, rescue=x) é forma que o kernel nunca
        # emite. Valor legítimo de cada domínio segue aceito
        # (cache=strict/none/loose/mmap/fscache,
        # fsync=volatile, case=lower/upper/asis,
        # rescue=nologreplay/usebackuproot e afins), assim como
        # a flag sem valor (fsync, case, nologreplay).
        dominios_valor = {
            "cache": {"none", "strict", "loose", "mmap", "fscache"},
            "fsync": {"volatile"},
            "case": {"lower", "upper", "asis"},
            "rescue": {
                "usebackuproot", "nologreplay", "ignorebadroots",
                "ignoredatacsums", "ignoreqgroups",
            },
            # Revisão independente rodada das 07:20: o mesmo
            # domínio fechado vale para as demais chaves
            # enumeradas do kernel (data=x, errors=x,
            # compress=x e caixa alta no valor passavam).
            # Valor legítimo de cada domínio segue aceito,
            # inclusive o do mountinfo real (errors=continue,
            # dax=always, space_cache=v2, uuid=on,
            # metacopy=on, redirect_dir=on, xino=on).
            "data": {"ordered", "writeback", "journal"},
            "data_err": {"abort", "ignore"},
            "errors": {"continue", "remount-ro", "panic"},
            "proto": {"tcp", "udp", "rdma"},
            "mountproto": {"tcp", "udp"},
            "sec": {
                "none", "sys", "krb5", "krb5i", "krb5p", "lkey",
                "lkeyi", "lkeyp", "spkm", "spkmi", "spkmp",
            },
            "lookupcache": {"all", "none", "pos"},
            "local_lock": {"all", "none", "flock", "posix"},
            "dax": {"always", "inode", "never"},
            "space_cache": {"v1", "v2"},
            "uuid": {"on", "off"},
            "barrier": {"0", "1"},
            "discard": {"async", "sync"},
            "trans": {"virtio", "unix", "tcp", "fd", "rdma"},
            "access": {"client", "user", "any"},
            "redirect_dir": {"on", "off", "follow", "nofollow"},
            "metacopy": {"on", "off"},
            "index": {"on", "off"},
            "xino": {"on", "off", "auto"},
            "nfs_export": {"on", "off"},
            "check": {"r", "n", "s", "relaxed", "normal", "strict"},
            "shortname": {"lower", "win95", "winnt", "mixed"},
            "hidepid": {"0", "1", "2", "invisible", "noaccess"},
            "huge": {
                "always", "never", "within_size", "advise",
                "deny", "force",
            },
            "mpol": {
                "default", "prefer", "bind", "interleave",
                "local", "prefer-many", "weighted-interleave",
            },
            "background_gc": {"on", "off", "sync"},
            "alloc_mode": {"default", "reuse"},
            "fsync_mode": {"posix", "nobarrier"},
            "checkpoint": {"enable", "disable"},
            "compress_algorithm": {"lzo", "lz4", "zstd", "lzo-rle"},
            "memory": {"normal", "low"},
            "discard_unit": {"block", "segment", "section"},
            "subset": {"pid"},
            "jqfmt": {"vfsv0", "vfsv1"},
            # Revisão rodada das 08:05: domínio fechado das
            # chaves enumeradas restantes (xprtsec do NFS,
            # minorversion, recover_session e
            # write_from_replica do Ceph).
            "xprtsec": {"none", "tls", "mtls"},
            "minorversion": {"0", "1", "2"},
            "recover_session": {"no", "clean"},
            "write_from_replica": {
                "false", "no", "balance", "localize", "read",
            },
            # Follow-up rodada das 08:05: domínio das chaves
            # de valor livre nomeadas no PR #776
            # (cache_strategy=, hash=) e das demais do mesmo
            # mecanismo (threads=, type=, tz=, iocharset=
            # abaixo). Valor legítimo segue aceito, inclusive
            # o do mountinfo real (cache_strategy=readaround,
            # threads=percpu).
            "cache_strategy": {
                "readaround", "readahead", "none", "loose",
                "strict", "mmap", "fscache", "auto", "always",
                "writethrough", "writeback", "write-through",
                "write-back", "direct", "buffered",
            },
            # Follow-up rodada das 09:50: versão de protocolo
            # também é domínio fechado (vers=999, nfsvers=9,
            # mountvers=9, minproto=9 passavam só por serem
            # numéricos); NFS 2/3/4.x, CIFS 1.0-3.1.1/default,
            # mount protocol 1-3, autofs 2-5 e journal_ioprio
            # 0-7 seguem aceitos.
            "vers": {
                "1.0", "2", "2.0", "2.1", "3", "3.0", "3.02",
                "3.1.1", "4", "4.0", "4.1", "4.2", "default",
            },
            "nfsvers": {"2", "3", "4", "4.0", "4.1", "4.2"},
            "mountvers": {"1", "2", "3"},
            "minproto": {"2", "3", "4", "5"},
            "maxproto": {"2", "3", "4", "5"},
            "journal_ioprio": {
                "0", "1", "2", "3", "4", "5", "6", "7",
            },
            # Revisão rodada das 12:05: domínio fechado
            # restante (map= do iso9660, fatal_errors= do
            # btrfs).
            "map": {"normal", "off", "acorn"},
            "fatal_errors": {"bug", "panic"},
            "hash": {
                "md5", "sha1", "sha224", "sha256", "sha384",
                "sha512", "sha3-256", "crc32", "crc32c",
                "xxhash", "xxhash64", "blake2b", "blake3",
                "legacy", "half_md4", "tea", "legacy_unsigned",
                "half_md4_unsigned", "tea_unsigned", "siphash",
            },
        }
        # Chave de valor numérico ou octal: uid=x, port=x,
        # rsize=x, mode=999 e umask=888 são forma que o kernel
        # nunca emite. Valor legítimo segue aceito, inclusive
        # com sufixo de tamanho (size=1024k, logbsize=32k) e
        # percentual (size=50%, nr_inodes=50%); threads=
        # fica fora (threads=percpu do mountinfo real).
        chaves_valor_numerico = {
            "rsize", "wsize", "timeo", "retrans", "actimeo",
            "acregmin", "acregmax", "acdirmin", "acdirmax",
            "namlen", "port", "mountport", "nconnect",
            "max_connect", "commit", "journal_ioprio", "stripe",
            "sunit", "swidth", "subvolid", "thread_pool",
            "active_logs", "check_int_print_mask",
            "compress_log_size", "msize", "dfltuid", "dfltgid",
            "backupuid", "backupgid", "echo_interval", "rasize",
            "bsize", "osd_idle_ttl", "fd", "pgrp", "timeout",
            "minproto", "maxproto", "codepage",
            "max_read", "blksize", "user_id", "group_id", "uid",
            "gid", "init_itable", "max_batch_time",
            "min_batch_time", "logbufs", "allocsize", "rtextsize",
            "max_inline", "alloc_start", "fragment", "logbsize",
            "size", "nr_inodes", "pagesize", "min_size",
            "sb", "resize", "ratio", "metadata_ratio",
            "sbsector", "block_unit", "unusable_cap",
            # Revisão rodada das 08:05: afid/cruid/creator
            # também só levam número (uid/fid).
            "afid", "cruid", "creator",
            # Revisão rodada das 12:05: chave numérica
            # restante (pipe_ino=x, nr_blocks=x,
            # snapshot=x, max_background=x,
            # reserve_root=x, journal_dev=x, session=x e
            # afins passavam com valor livre).
            "pipe_ino", "nr_blocks", "snapshot",
            "max_background", "congestion_threshold",
            "time_gran", "reserve_root", "resuid",
            "resgid", "journal_dev", "max_dir_size_kb",
            "inodel_readahead_blks", "session",
            "lastblock", "fileset", "rootdir", "anchor",
        }
        chaves_valor_octal = {
            "mode", "umask", "fmask", "dmask", "file_mode",
            "dir_mode", "ptmxmode", "rootmode",
            # allow_utime= do exfat é máscara octal.
            "allow_utime",
        }
        # Chave que o kernel só emite com valor: a forma de
        # flag sem valor (cache, rescue, data, errors, proto,
        # vers, sec, trans...) é forjada. Flag legítima de
        # outro sistema com o mesmo nome de chave de valor
        # (fsync, case, compress, discard, dax, space_cache,
        # barrier) segue aceita sem valor.
        chaves_so_com_valor = {
            "cache", "rescue", "data", "data_err", "errors",
            "proto", "mountproto", "vers", "nfsvers", "sec",
            "lookupcache", "local_lock", "trans", "access",
            "alloc_mode", "fsync_mode", "compress_algorithm",
            "discard_unit", "background_gc", "subset",
            "hidepid", "shortname", "redirect_dir", "metacopy",
            "xino", "nfs_export", "uuid", "jqfmt", "xprtsec",
            "minorversion", "recover_session",
            "write_from_replica", "cache_strategy", "threads",
            "hash", "type", "tz", "iocharset",
            # Revisão rodada das 08:05: chave de nome/caminho/
            # endereço que o kernel só emite com valor; a
            # forma de flag sem valor é forjada (o valor de
            # nome/caminho segue livre, sem catálogo fechado).
            "mountvers", "addr", "clientaddr", "mountaddr",
            "lowerdir", "upperdir", "workdir", "subvol",
            "logdev", "rtdev",
            # Follow-up rodada das 09:50: chave enumerada ou
            # de nome restante que o kernel só emite com valor
            # (checkpoint do F2FS, mpol/huge do tmpfs,
            # fsname/subtype do FUSE, aname/uname do 9p,
            # domain/username do CIFS, snapdirname/
            # mds_namespace/crush_location do Ceph,
            # usrjquota/grpjquota do ext4 e
            # compress_extension/nocompress_extension do
            # F2FS); forma de flag ambígua (name/device/
            # context) segue fora, como na revisão anterior, e
            # memory sem valor também: é a flag do controlador
            # memory do cgroup v1 no mountinfo real (o domínio
            # memory=normal/low do F2FS segue conferido).
            "checkpoint", "mpol", "huge", "fsname",
            "subtype", "aname", "uname", "domain", "username",
            "snapdirname", "mds_namespace", "crush_location",
            "usrjquota", "grpjquota", "compress_extension",
            "nocompress_extension", "time_offset",
            # Revisão rodada das 12:05: map=/fatal_errors=
            # só com valor, como as demais enumeradas.
            "map", "fatal_errors",
        } | chaves_valor_numerico | chaves_valor_octal
        conjunto = set(chaves)
        valores = {
            parte.split("=", 1)[0]: parte.split("=", 1)[1]
            for parte in partes
            if "=" in parte
        }

        def endereco_valido(valor: str) -> bool:
            # NFS aceita IP (v4/v6) ou nome DNS pontuado. A regex
            # anterior aceitava octetos IPv4 >255 e pseudo-IPv6;
            # valida IP pela biblioteca padrão e mantém DNS com
            # rótulos ASCII válidos, sem aceitar IP numérico inválido
            # como se fosse nome de host.
            if "%" in valor:
                return False
            try:
                ipaddress.ip_address(valor)
                return True
            except ValueError:
                rotulos = valor.split(".")
                if (
                    len(valor) > 253
                    or len(rotulos) < 2
                    or all(
                        rotulo.isascii() and rotulo.isdigit()
                        for rotulo in rotulos
                    )
                    or not (
                        re.fullmatch(r"[a-z]{2,}", rotulos[-1])
                        or re.fullmatch(
                            r"xn--[a-z0-9](?:[a-z0-9-]*[a-z0-9])?",
                            rotulos[-1],
                        )
                    )
                ):
                    return False
                return all(
                    1 <= len(rotulo) <= 63
                    and re.fullmatch(
                        r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?",
                        rotulo,
                    )
                    for rotulo in rotulos
                )

        def numerico_valido(chave: str, valor: str) -> bool:
            # Sufixo de tamanho só nas chaves de tamanho
            # (size=1024k, logbsize=32k) e percentual só nas
            # de fração do total; nas demais o valor é dígito
            # puro (uid=1000k, uid=1000%, port=1k e
            # codepage=437k passavam, e port=1k ainda quebrava
            # o int() da faixa de porta em vez de recusar
            # fail-closed).
            if chave == "size":
                padrao = r"\d+([kKmMgG]|%)?"
            elif chave in {
                "nr_inodes", "nr_blocks", "resize", "ratio",
                "metadata_ratio", "unusable_cap",
            }:
                padrao = r"\d+%?"
            elif chave in {
                "logbsize", "allocsize", "pagesize",
                "min_size", "max_inline",
            }:
                padrao = r"\d+[kKmMgG]?"
            else:
                padrao = r"\d+"
            return re.fullmatch(padrao, valor) is not None

        return (
            not any(
                "=" in parte
                and parte.split("=", 1)[0] in flags_sem_valor
                for parte in partes
            )
            and not any(
                (
                    chave.lower() in chaves_conhecidas
                    and chave not in chaves_conhecidas
                )
                # dotsOK é a única grafia mista canônica;
                # DOTSOK/dotsok é forjada.
                or (chave.lower() == "dotsok" and chave != "dotsOK")
                for chave in chaves
            )
            and not any(par <= conjunto for par in pares_contraditorios)
            and all(
                len(conjunto & eixo) <= 1
                for eixo in eixos_contraditorios
            )
            # Sinônimo de chave distinta do mesmo eixo NFS: o
            # kernel canoniza em vers=/proto= e nunca emite
            # nfsvers= ao lado de vers= nem flag tcp/udp/rdma ao
            # lado de proto=/mountproto= (proto=tcp com udp é
            # contraditório, proto=tcp com tcp é a mesma forma
            # duplicada e proto=rdma com rdma também). actimeo=
            # é o atalho dos quatro tempos de cache: o kernel
            # emite actimeo= sozinho ou os tempos individuais,
            # nunca os dois no mesmo campo.
            and not {"vers", "nfsvers"} <= conjunto
            and not (
                {"proto", "mountproto"} & valores.keys()
                and conjunto & {"tcp", "udp", "rdma"}
            )
            # rescue=nologreplay é o sinônimo em valor da flag
            # nologreplay do btrfs: os dois no mesmo campo é a
            # mesma forma duplicada, e o mesmo vale para os
            # demais valores de rescue= ao lado da flag de
            # mesmo nome (rescue=usebackuproot,usebackuproot).
            # Outro rescue= com a flag
            # (rescue=usebackuproot,nologreplay) coexiste
            # legitimamente e segue aceito.
            and not (
                valores.get("rescue") in dominios_valor["rescue"]
                and valores.get("rescue") in conjunto
            )
            and not any(
                chave in chaves_so_com_valor and chave not in valores
                for chave in chaves
            )
            and all(
                chave not in dominios_valor
                or valor in dominios_valor[chave]
                for chave, valor in valores.items()
            )
            # compress=/compress-force= do btrfs levam
            # algoritmo do domínio fechado com nível opcional
            # (compress=zstd:3 do mountinfo real);
            # vers=/nfsvers= levam versão numérica (vers=4.2,
            # vers=3.1.1) ou o default do CIFS.
            and all(
                chave not in {"compress", "compress-force"}
                or re.fullmatch(
                    # Nível por algoritmo: zlib 1-9, zstd
                    # -15..15, lzo/no sem nível
                    # (compress=zstd:999, zlib:0, lzo:3 e
                    # no:3 passavam).
                    r"zlib(:[1-9])?|lzo|no"
                    r"|zstd(:(-1[0-5]|-[1-9]|0|[1-9]|1[0-5]))?",
                    valor,
                )
                for chave, valor in valores.items()
            )
            and not (
                "trans" in valores
                and conjunto & {"tcp", "udp", "rdma"}
            )
            and all(
                chave not in chaves_valor_numerico
                or numerico_valido(chave, valor)
                for chave, valor in valores.items()
            )
            and all(
                chave not in chaves_valor_octal
                or re.fullmatch(r"[0-7]{1,4}", valor)
                for chave, valor in valores.items()
            )
            # threads= leva contagem, o percpu do mountinfo
            # real ou o single do squashfs (linha real de
            # runner no ensaio-docker-real desta rodada)
            # real; type= leva nome de tipo em caixa baixa
            # (ext4, 9p, autofs), nunca uma letra só nem caixa
            # alta; tz= do vfat leva UTC ou deslocamento em
            # minutos com sinal; iocharset= leva nome de
            # charset (utf8, iso8859-1), nunca uma letra só.
            and all(
                chave != "threads"
                or valor in {"percpu", "single"}
                or (
                    re.fullmatch(r"\d+", valor)
                    and len(valor) <= 9 and int(valor) >= 1
                )
                for chave, valor in valores.items()
            )
            and all(
                chave != "type"
                or (
                    re.fullmatch(
                        r"[a-z0-9][a-z0-9]*([._-][a-z0-9]+)*", valor,
                    )
                    and len(valor) >= 2
                )
                for chave, valor in valores.items()
            )
            and all(
                chave != "tz"
                or valor == "UTC"
                or (
                    re.fullmatch(r"-?\d+", valor)
                    and len(valor) <= 4
                    and -720 <= int(valor) <= 840
                )
                for chave, valor in valores.items()
            )
            and all(
                chave != "iocharset"
                or (
                    re.fullmatch(r"[a-z][a-z0-9_-]*[a-z0-9]", valor)
                    and len(valor) >= 3
                )
                for chave, valor in valores.items()
            )
            # addr=/clientaddr=/mountaddr= do NFS levam
            # endereço IP válido ou nome pontuado, nunca nome
            # solto nem IP forjado (addr=x, addr=999.999.999.999,
            # addr=:::, addr=-exemplo.com passavam).
            and all(
                chave not in {"addr", "clientaddr", "mountaddr"}
                or endereco_valido(valor)
                for chave, valor in valores.items()
            )
            # Percentual de size/nr_inodes/resize/ratio/
            # metadata_ratio/unusable_cap é fração do total:
            # acima de 100% (size=999%) o kernel não emite.
            and all(
                chave not in {
                    "size", "nr_inodes", "nr_blocks", "resize",
                    "ratio", "metadata_ratio", "unusable_cap",
                }
                or not valor.endswith("%")
                or (len(valor) <= 4 and int(valor[:-1]) <= 100)
                for chave, valor in valores.items()
            )
            # Porta do NFS/CIFS cabe em 16 bits e não é
            # zero (port=99999 e port=0 passavam só por
            # serem numéricos; o kernel emite a porta real).
            and all(
                chave not in {"port", "mountport"}
                or (
                    len(valor) <= 5
                    and 1 <= int(valor) <= 65535
                )
                for chave, valor in valores.items()
            )
            # time_offset= do vfat é deslocamento em minutos
            # com sinal (-720..840); a forma negativa legítima
            # era recusada e 9999 passava.
            and all(
                chave != "time_offset"
                or (
                    re.fullmatch(r"-?\d+", valor)
                    and len(valor) <= 4 and -720 <= int(valor) <= 840
                )
                for chave, valor in valores.items()
            )
            # Mesmo estado em duas chaves: extensão ao mesmo
            # tempo comprimida e não comprimida, local_lock=
            # ao lado da flag lock/nolock (iocharset=utf8 ao
            # lado da flag utf8 coexiste legitimamente no
            # vfat e segue aceito).
            and not (
                valores.get("compress_extension") is not None
                and valores.get("compress_extension")
                == valores.get("nocompress_extension")
            )
            and not (
                "local_lock" in valores
                and conjunto & {"lock", "nolock"}
            )
            and not (
                "actimeo" in valores
                and conjunto
                & {"acregmin", "acregmax", "acdirmin", "acdirmax"}
            )
            # Faixas restantes do mesmo mecanismo: uid/gid
            # cabem em 32 bits, nconnect do NFS é 1-16,
            # logbufs do XFS é 2-8, tamanho/bloco/subvolid
            # zero o kernel não emite e ratio/metadata_ratio/
            # unusable_cap sem % também são fração até 100.
            and all(
                chave
                not in {
                    "uid", "gid", "dfltuid", "dfltgid",
                    "backupuid", "backupgid", "resuid", "resgid",
                    "user_id",
                    "group_id", "cruid", "creator",
                }
                or (len(valor) <= 10 and int(valor) <= 4294967295)
                for chave, valor in valores.items()
            )
            and all(
                chave != "nconnect"
                or (len(valor) <= 2 and 1 <= int(valor) <= 16)
                for chave, valor in valores.items()
            )
            and all(
                chave != "logbufs"
                or (len(valor) <= 1 and 2 <= int(valor) <= 8)
                for chave, valor in valores.items()
            )
            and all(
                chave
                not in {
                    "rsize", "wsize", "msize", "bsize",
                    "rasize", "max_read", "blksize",
                    "subvolid", "thread_pool", "echo_interval",
                    "codepage",
                    "timeo", "active_logs", "fragment",
                    "sbsector", "block_unit", "max_connect",
                }
                or (len(valor) <= 19 and int(valor) >= 1)
                for chave, valor in valores.items()
            )
            and all(
                chave
                not in {"ratio", "metadata_ratio", "unusable_cap"}
                or valor.endswith("%")
                or (len(valor) <= 3 and int(valor) <= 100)
                for chave, valor in valores.items()
            )
            # Mínimo acima do máximo do mesmo eixo e chave de
            # valor da flag desligada no mesmo campo são o
            # mesmo estado contraditório dos pares acima.
            and not any(
                minimo in valores
                and maximo in valores
                and len(valores[minimo]) <= 9
                and len(valores[maximo]) <= 9
                and int(valores[minimo]) > int(valores[maximo])
                for minimo, maximo in (
                    ("minproto", "maxproto"),
                    ("acregmin", "acregmax"),
                    ("acdirmin", "acdirmax"),
                    ("min_batch_time", "max_batch_time"),
                )
            )
            and not (
                "nodiscard" in conjunto
                and "discard_unit" in valores
            )
            and not (
                "nocheck_int" in conjunto
                and "check_int_print_mask" in valores
            )
            # Caminho de subvol/device/logdev/rtdev é absoluto
            # sem componente .., arquivo de quota é nome sem
            # barra e extensão de compressão é nome simples
            # sem ponto nem barra (subvol=relativo,
            # device=x, usrjquota=/etc/x e
            # compress_extension=../x passavam).
            and all(
                chave not in {"subvol", "device", "logdev", "rtdev"}
                or (
                    valor.startswith("/")
                    and "/../" not in valor
                    and not valor.endswith("/..")
                )
                for chave, valor in valores.items()
            )
            and all(
                chave not in {"usrjquota", "grpjquota"}
                or re.fullmatch(
                    r"[A-Za-z0-9_][A-Za-z0-9_.-]*", valor,
                )
                for chave, valor in valores.items()
            )
            and all(
                chave
                not in {
                    "compress_extension",
                    "nocompress_extension",
                }
                or re.fullmatch(r"[a-z0-9][a-z0-9_-]*", valor)
                for chave, valor in valores.items()
            )
            # Revisão rodada das 12:35: mesmo mecanismo
            # restante só com sintético. Valor numérico
            # acima de int64, namlen fora de 1-255 e
            # rsize/wsize acima de 16 MiB o kernel não
            # emite; componente ".." em caminho/nome de
            # overlay, Ceph, CIFS, 9p, FUSE e cgroup é
            # nome forjado (lowerdir=/a:/b, fsname=portal,
            # name=systemd e context=system_u:...:s0
            # seguem aceitos); minorversion só existe no
            # NFSv4 e NFSv4 não usa protocolo de montagem
            # (vers=3,minorversion=1 e
            # vers=4,mountproto=tcp passavam;
            # vers=4.2,minorversion=2, vers=4.2,proto=udp
            # e vers=3,proto=udp seguem aceitos).
            and all(
                chave not in chaves_valor_numerico
                or len(valor.rstrip("%kKmMgG")) <= 19
                for chave, valor in valores.items()
            )
            and all(
                chave != "namlen"
                or (len(valor) <= 3 and 1 <= int(valor) <= 255)
                for chave, valor in valores.items()
            )
            and all(
                chave not in {"rsize", "wsize"}
                or (
                    len(valor) <= 8
                    and int(valor) <= 16777216
                )
                for chave, valor in valores.items()
            )
            and all(
                chave
                not in {
                    "lowerdir", "upperdir", "workdir",
                    "snapdirname", "mds_namespace",
                    "crush_location", "domain", "username",
                    "aname", "uname", "fsname", "subtype",
                    "name", "context", "fscontext",
                    "defcontext", "rootcontext",
                }
                or ".." not in re.split(r"[/:]", valor)
                for chave, valor in valores.items()
            )
            and not (
                "minorversion" in valores
                and (
                    valores.get("vers")
                    in {"1.0", "2", "2.0", "2.1", "3", "3.0",
                        "3.02", "3.1.1", "default"}
                    or valores.get("nfsvers") in {"2", "3"}
                )
            )
            and not (
                (
                    valores.get("vers") in {"4", "4.0", "4.1", "4.2"}
                    or valores.get("nfsvers")
                    in {"4", "4.0", "4.1", "4.2"}
                )
                and (
                    "mountproto" in valores
                    or "mountport" in valores
                )
            )
            # Revisão rodada das 14:20 (redespacho): mesmo
            # mecanismo restante só com sintético. Número
            # decimal do kernel não leva zero à esquerda
            # (uid=01000, port=02049, size=050%, threads=04
            # passavam; octal mode=0755/umask=0022 segue
            # aceito), máscara octal não passa de 0777
            # (umask=1777, fmask=7777 passavam; mode=1777
            # segue aceito), active_logs do F2FS é
            # 2/4/6/8/16, fragment é percentual até 100 e
            # codepage cabe em 16 bits.
            and all(
                chave not in chaves_valor_numerico
                or not (
                    len(digitos := valor.rstrip("%kKmMgG")) > 1
                    and digitos.startswith("0")
                )
                for chave, valor in valores.items()
            )
            and all(
                chave not in {"threads", "tz", "time_offset"}
                or not (
                    len(digitos := valor.lstrip("-")) > 1
                    and digitos.isdigit()
                    and digitos.startswith("0")
                )
                for chave, valor in valores.items()
            )
            and all(
                chave
                not in {
                    "umask", "fmask", "dmask", "file_mode",
                    "dir_mode", "ptmxmode",
                }
                or int(valor, 8) <= 0o777
                for chave, valor in valores.items()
            )
            and all(
                chave != "active_logs"
                or valor in {"2", "4", "6", "8", "16"}
                for chave, valor in valores.items()
            )
            and all(
                chave != "fragment"
                or (len(valor) <= 3 and int(valor) <= 100)
                for chave, valor in valores.items()
            )
            and all(
                chave != "codepage"
                or (len(valor) <= 5 and int(valor) <= 65535)
                for chave, valor in valores.items()
            )
            # Mesmo estado em duas chaves/valores restantes:
            # upperdir sem workdir (e vice-versa), upper ou
            # work igual a um lower ou entre si, lower
            # repetido, mesmo arquivo de quota de usuário e
            # grupo, mesmo dispositivo em device/logdev/
            # rtdev, swidth que não é múltiplo de sunit,
            # congestion_threshold acima de max_background,
            # flag desligada com a chave do mesmo estado
            # (nocheck_int com check_int_data,
            # nocheck_int_data com a máscara) e assinatura
            # CIFS divergente do sec= (sign com sec=none,
            # nosign com sec=krb5p/lkeyp/spkmp).
            and ("upperdir" in valores) == ("workdir" in valores)
            and not (
                valores.get("upperdir") is not None
                and valores.get("upperdir") == valores.get("workdir")
            )
            and not (
                "lowerdir" in valores
                and (
                    len(
                        componentes := valores["lowerdir"].split(":")
                    )
                    != len(set(componentes))
                    or valores.get("upperdir") in componentes
                    or valores.get("workdir") in componentes
                )
            )
            and not (
                valores.get("usrjquota") is not None
                and valores.get("usrjquota")
                == valores.get("grpjquota")
            )
            and len(
                {
                    valores[chave]
                    for chave in ("device", "logdev", "rtdev")
                    if chave in valores
                }
            )
            == sum(
                chave in valores
                for chave in ("device", "logdev", "rtdev")
            )
            and not (
                "sunit" in valores
                and "swidth" in valores
                and len(valores["sunit"]) <= 9
                and len(valores["swidth"]) <= 9
                and int(valores["sunit"]) >= 1
                and int(valores["swidth"]) % int(valores["sunit"])
            )
            and not (
                "max_background" in valores
                and "congestion_threshold" in valores
                and len(valores["max_background"]) <= 9
                and len(valores["congestion_threshold"]) <= 9
                and int(valores["congestion_threshold"])
                > int(valores["max_background"])
            )
            and not (
                "nocheck_int" in conjunto
                and "check_int_data" in conjunto
            )
            and not (
                "nocheck_int_data" in conjunto
                and "check_int_print_mask" in valores
            )
            and not (
                "sign" in conjunto
                and valores.get("sec") == "none"
            )
            and not (
                "nosign" in conjunto
                and valores.get("sec") in {"krb5p", "lkeyp", "spkmp"}
            )
            # Componente vazio ou "." em caminho/nome é a
            # mesma forma não canônica do ".." acima
            # (subvol=/a//b, subvol=/a/./b, subvol=/a/,
            # lowerdir=/a//b, fsname=./x, name=. passavam;
            # subvol=/, lowerdir=/a:/b, name=systemd e
            # fsname=portal seguem aceitos).
            and all(
                chave
                not in {
                    "subvol", "device", "logdev", "rtdev",
                    "lowerdir", "upperdir", "workdir",
                }
                or valor == "/"
                or (
                    all(
                    componente not in ("", ".", "..")
                    for caminho in valor.split(":")
                    for componente in caminho.split("/")[1:]
                    if caminho.startswith("/")
                )
                and all(
                    componente not in ("", ".", "..")
                    for caminho in valor.split(":")
                    if not caminho.startswith("/")
                    for componente in caminho.split("/")
                    )
                )
                for chave, valor in valores.items()
            )
            and all(
                chave
                not in {
                    "snapdirname", "mds_namespace",
                    "crush_location", "domain", "username",
                    "aname", "uname", "fsname", "subtype",
                    "name", "context", "fscontext",
                    "defcontext", "rootcontext",
                }
                or "." not in re.split(r"[/:]", valor)
                for chave, valor in valores.items()
            )
            and len(set(chaves)) == len(chaves)
            and all(not parte.endswith("=") for parte in partes)
        )

    def opcionais_validos(opcionais: list[str]) -> bool:
        # O kernel emite os campos opcionais numa ordem só
        # (shared, master, propagate_from, unbindable), sem
        # repetir tipo; unbindable é exclusivo e propagate_from
        # só aparece em montagem escrava (com master), embora
        # shared e master possam coexistir. Combinação ou ordem
        # fora disso é mountinfo forjado.
        ordem = {
            "shared": 0,
            "master": 1,
            "propagate_from": 2,
            "unbindable": 3,
        }
        tipos = [op.split(":", 1)[0] for op in opcionais]
        return (
            all(
                op == "unbindable"
                or re.fullmatch(
                    r"(shared|master|propagate_from):[1-9][0-9]{0,9}",
                    op,
                )
                for op in opcionais
            )
            and [ordem[tipo] for tipo in tipos]
            == sorted(ordem[tipo] for tipo in tipos)
            and len(set(tipos)) == len(tipos)
            and not ("unbindable" in tipos and len(tipos) > 1)
            and ("propagate_from" not in tipos or "master" in tipos)
        )

    # surrogateescape: nome de ponto de montagem com bytes não UTF-8
    # precisa casar com o caminho da raiz como o sistema de arquivos o
    # devolve; "replace" trocaria o byte por U+FFFD e o bind mount do
    # mesmo dispositivo passaria atrás do nome ilegível.
    # Linha termina só em "\n" e campo é separado só por espaço
    # simples: o kernel escapa espaço, tabulação, quebra de linha e
    # barra em octal e emite cru qualquer outro caractere do nome
    # (NBSP, U+2028, form feed...). split()/splitlines() quebrariam
    # nome legítimo com esses caracteres e, pior, linha forjada com
    # espaço/NBSP/tabulação crus no ponto de montagem e um campo
    # omitido truncava o caminho no campo 5 e passava como válida,
    # escondendo o bind mount da cópia atrás do nome truncado.
    # Byte NUL não existe em nome nem em campo do kernel, e a
    # última linha do kernel sempre termina em "\n": mountinfo
    # truncado ou com NUL é mascarado/forjado.
    if b"\x00" in bruto_bytes or not bruto_bytes.endswith(b"\n"):
        raise SandboxError(erro_montagem)
    texto = bruto_bytes.decode("utf-8", errors="surrogateescape")
    linhas = texto.split("\n")
    linhas.pop()
    for numero_linha, linha in enumerate(linhas, start=1):
        campos = linha.split(" ")
        # Linha malformada não é pulada em silêncio: mountinfo
        # mascarado/forjado com a montagem da cópia numa linha curta,
        # sem o separador "-" ou com campo opcional desconhecido
        # viraria "sem montagem" com a raiz "/" presente. Opções de
        # montagem do kernel começam sempre com rw/ro: campo
        # deslocado (resto do nome truncado no lugar das opções) ou
        # tipo de sistema de arquivos em forma de caminho recusa.
        if (
            len(campos) < 10
            or any(campo == "" for campo in campos)
            # Tabulação crua em qualquer campo é forjada: o kernel
            # a escapa em octal, como espaço e quebra de linha.
            or any("\t" in campo for campo in campos)
            or not numero(campos[0])
            or not numero(campos[1])
            or not re.fullmatch(
                r"(0|[1-9][0-9]{0,9}):(0|[1-9][0-9]{0,9})", campos[2]
            )
            # Id de montagem do kernel nunca é 0 (como o grupo
            # opcional ":0" já recusado) e major:minor 0:0 não é
            # dispositivo nem anon dev de pseudo-sistema.
            or campos[0] == "0"
            or campos[2] == "0:0"
            or not opcoes_validas(campos[5])
            or campos[-4] != "-"
            # Tipo de sistema de arquivos do kernel é nome em
            # segmentos (ext4, fuse.portal, binfmt_misc, 9p), nunca
            # ".", "..", "-" nem forma de caminho.
            or not re.fullmatch(
                r"[A-Za-z0-9]+([._-][A-Za-z0-9]+)*", campos[-3]
            )
            # Fonte (dispositivo, tmpfs, servidor:/export,
            # //servidor/compartilhamento) sem controle cru e com
            # escape só dos quatro do kernel.
            or any(
                ord(caractere) < 0x20 or ord(caractere) == 0x7F
                for caractere in campos[-2]
            )
            or not escape_valido(campos[-2])
            or not opcoes_validas(campos[-1])
            # Campo opcional repetido, em combinação ou ordem que
            # o kernel não emite também recusa.
            or not opcionais_validos(campos[6:-4])
            or campos[0] in ids
        ):
            # Diagnóstico sem ecoar caminho nem valor: só
            # número da linha, tipo e nomes de chave
            # saneados, para isolar variante legítima de
            # runner sem afrouxar a regra nem vazar o
            # mountinfo no log.
            def saneado(texto_campo: str) -> str:
                return (
                    texto_campo
                    if re.fullmatch(
                        r"[A-Za-z0-9_.-]{1,40}", texto_campo,
                    )
                    else "?"
                )

            tipo = (
                saneado(campos[-3]) if len(campos) >= 10 else "?"
            )
            chaves_linha = []
            if len(campos) >= 10:
                for campo_opcoes in (campos[5], campos[-1]):
                    chaves_linha.extend(
                        saneado(parte.split("=", 1)[0])
                        for parte in campo_opcoes.split(",")
                    )
            raise SandboxError(
                f"{erro_montagem} (mountinfo linha "
                f"{numero_linha}, tipo {tipo}, chaves "
                f"{','.join(chaves_linha[:40])})"
            )
        ids.add(campos[0])
        # A raiz dentro do sistema de arquivos (campo 4) também é
        # caminho absoluto canônico do kernel, inclusive na forma de
        # arquivo apagado ("/.#nome//deleted" em máscaras de /proc);
        # forma relativa ou não canônica é mountinfo forjado.
        try:
            caminho_canonico(campos[3])
            pontos.add(caminho_canonico(campos[4]))
        except SandboxError:
            raise SandboxError(
                f"{erro_montagem} (mountinfo linha "
                f"{numero_linha}, caminho nao canonico)"
            ) from None
    if Path("/") not in pontos:
        # Mountinfo presente mas vazio/mascarado (sem nem a montagem da
        # raiz) não prova ausência de montagem: recusa fail-closed.
        raise SandboxError(erro_montagem)
    return pontos


def validar_worktree(worktree: Path) -> Path:
    """Valida a cópia descartável antes de qualquer chamada ao Docker."""
    origem = Path(worktree)
    if origem.is_symlink() or not origem.is_dir():
        raise SandboxError("worktree deve ser diretório real, não symlink")
    raiz = origem.resolve()
    if "," in str(raiz) or "\n" in str(raiz):
        # A vírgula separa opções do --mount: caminho com vírgula poderia
        # injetar opção (ex.: segundo src) e montar outra origem.
        raise SandboxError("caminho da cópia descartável não pode conter vírgula")
    casa = Path.home().resolve()
    if raiz == Path(raiz.anchor) or raiz == casa or raiz in casa.parents:
        raise SandboxError("worktree não pode ser a raiz nem a home do usuário")
    # A raiz também não pode estar dentro de diretório de credencial/VCS:
    # montar ".config/gh" ou ".ssh/sub" exporia o mesmo conteúdo que a
    # varredura recusa dentro da cópia.
    partes_raiz = tuple(_normalizar(parte) for parte in raiz.parts)
    # Raiz dentro de diretório com nome proibido ("credentials/sub",
    # "prod.env/sub", "cert.pem.bak/sub") expõe o mesmo conteúdo que o
    # diretório recusado dentro da cópia.
    if (
        any(parte in _DIRETORIOS_PROIBIDOS for parte in partes_raiz)
        or any(_nome_proibido(parte) for parte in partes_raiz)
        or _caminho_proibido(partes_raiz)
    ):
        raise SandboxError("worktree não pode ser diretório de credencial/VCS")

    def _erro_de_leitura(erro: OSError) -> None:
        # Sem isto o os.walk pula em silêncio diretório ilegível e a
        # validação aprova conteúdo que nunca conferiu (fail-open).
        raise SandboxError("cópia descartável ilegível durante a validação") from erro

    # Ponto de montagem ou outro sistema de arquivos dentro da cópia
    # exporia conteúdo de fora dela (gravável) atrás de nome inocente:
    # a cópia descartável é uma árvore só, no mesmo dispositivo da raiz.
    # Bind mount do mesmo sistema de arquivos tem o mesmo st_dev, então
    # o ponto de montagem estritamente dentro da raiz também recusa. A
    # raiz ela própria como ponto de montagem recusa pelo mesmo motivo:
    # bind mount de diretório do host (ou outro sistema de arquivos
    # montado nela) atrás de nome inocente não é cópia descartável, e a
    # escrita do agente iria para fora dela.
    if any(
        ponto == raiz or raiz in ponto.parents
        for ponto in _pontos_de_montagem()
    ):
        raise SandboxError(
            "ponto de montagem ou outro sistema de arquivos na cópia"
        )
    dispositivo_raiz = os.lstat(raiz).st_dev
    # Sem mountinfo (fora do Linux), raiz em dispositivo diferente do
    # pai também é ponto de montagem; cópia comum dentro de um ponto de
    # montagem (ex.: subdiretório de /tmp) tem o mesmo dispositivo do pai
    # e continua permitida.
    try:
        dispositivo_pai = os.lstat(raiz.parent).st_dev
    except OSError as erro:
        raise SandboxError(
            "cópia descartável ilegível durante a validação"
        ) from erro
    if dispositivo_pai != dispositivo_raiz:
        raise SandboxError(
            "ponto de montagem ou outro sistema de arquivos na cópia"
        )
    arquivos = 0
    diretorios = 0
    bytes_total = 0
    for diretorio, subdiretorios, nomes in os.walk(
        raiz, followlinks=False, onerror=_erro_de_leitura
    ):
        base = Path(diretorio)
        for nome in list(subdiretorios):
            caminho = base / nome
            diretorios += 1
            if diretorios > _MAX_ARQUIVOS:
                raise SandboxError("cópia descartável acima dos limites de tamanho")
            # Diretório com nome de arquivo proibido ("credentials/",
            # "prod.env/") esconderia o mesmo conteúdo atrás de nomes
            # internos inocentes.
            # O nome recusado não é ecoado: nome com controle/ANSI
            # poderia falsificar o registro do operador.
            if _normalizar(nome) in _DIRETORIOS_PROIBIDOS or _nome_proibido(nome):
                raise SandboxError("diretório proibido na cópia descartável")
            relativo = caminho.relative_to(raiz).parts
            if _caminho_proibido(relativo):
                raise SandboxError("diretório de credencial na cópia descartável")
            if caminho.is_symlink() or not caminho.is_dir():
                raise SandboxError("symlink ou arquivo especial na cópia descartável")
            if os.lstat(caminho).st_dev != dispositivo_raiz:
                raise SandboxError(
                    "ponto de montagem ou outro sistema de arquivos na cópia"
                )
        for nome in nomes:
            caminho = base / nome
            if _nome_proibido(nome):
                raise SandboxError("arquivo proibido na cópia descartável")
            info = os.lstat(caminho)
            if not stat.S_ISREG(info.st_mode):
                raise SandboxError("somente arquivos regulares na cópia descartável")
            if info.st_dev != dispositivo_raiz:
                raise SandboxError(
                    "ponto de montagem ou outro sistema de arquivos na cópia"
                )
            if info.st_nlink > 1:
                # Hardlink expõe (e deixa escrever) o inode de fora da cópia.
                raise SandboxError("hardlink na cópia descartável")
            arquivos += 1
            bytes_total += info.st_size
            if info.st_size > _MAX_BYTES_ARQUIVO:
                raise SandboxError("arquivo acima do limite de 64 MiB na cópia")
            if arquivos > _MAX_ARQUIVOS or bytes_total > _MAX_BYTES_TOTAL:
                raise SandboxError("cópia descartável acima dos limites de tamanho")
    if arquivos == 0:
        raise SandboxError("cópia descartável vazia")
    return raiz


def validar_comando(comando: list[str]) -> list[str]:
    """Comando do agente como argv: executável absoluto, sem shell."""
    if not comando or len(comando) > 64:
        raise SandboxError("comando deve ter entre 1 e 64 argumentos")
    for argumento in comando:
        if not isinstance(argumento, str) or not argumento or len(argumento) > 4096:
            raise SandboxError("argumento inválido no comando do agente")
        if any(unicodedata.category(c) == "Cc" for c in argumento):
            raise SandboxError("argumento inválido no comando do agente")
    executavel = comando[0]
    if not executavel.startswith("/") or ".." in Path(executavel).parts:
        raise SandboxError("executável do agente deve ser caminho absoluto na imagem")
    nome_executavel = _normalizar(Path(executavel).name)
    if any(
        re.search(
            rf"(^|[.]|{_SEPARADORES_RE}){shell}($|[.]|{_SEPARADORES_RE}|\d)",
            nome_executavel,
        )
        for shell in _SHELLS_PROIBIDOS
    ):
        raise SandboxError("shell não é comando de agente; invoque a ferramenta direta")
    return list(comando)


def executar_agente(
    worktree: Path,
    imagem_digest: str,
    comando: list[str],
    *,
    docker_bin: str = "docker",
    timeout_s: int = 300,
) -> int:
    """Executa o agente na cópia descartável; retorna o exit code isolado."""
    if not 1 <= timeout_s <= _TIMEOUT_MAX_S:
        raise SandboxError(f"timeout deve estar entre 1 e {_TIMEOUT_MAX_S} segundos")
    raiz = validar_worktree(worktree)
    argv = validar_comando(comando)
    image_id = sandbox_codigo.validar_imagem_local(docker_bin, imagem_digest)

    with tempfile.TemporaryDirectory(prefix="vtx-sandbox-agente-") as temporary:
        cidfile = Path(temporary) / "container.id"
        command = [
            docker_bin,
            "run",
            f"--cidfile={cidfile}",
            *sandbox_codigo.flags_isolamento(
                memoria="1g",
                cpus="2",
                pids=128,
                tmpfs_mib=64,
                nofile=256,
                fsize_bytes=67108864,
            ),
            # Único mount gravável: a cópia descartável validada. Sem
            # .git/credenciais, o agente não integra nada sozinho.
            "--mount",
            f"type=bind,src={raiz},dst=/workspace",
            "--workdir=/workspace",
            f"--entrypoint={argv[0]}",
            image_id,
            *argv[1:],
        ]
        return sandbox_codigo.executar_container(
            docker_bin, command, cidfile, timeout_s=timeout_s
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worktree", type=Path, required=True)
    parser.add_argument(
        "--imagem",
        default=os.environ.get("VTX_SANDBOX_IMAGE", ""),
        help="imagem já local, no formato repositorio@sha256:<64 hex>",
    )
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument(
        "comando",
        nargs=argparse.REMAINDER,
        help="comando do agente após --, ex.: -- /usr/bin/python3 /workspace/agente.py",
    )
    args = parser.parse_args(argv)
    comando = args.comando[1:] if args.comando[:1] == ["--"] else args.comando
    try:
        return executar_agente(
            args.worktree, args.imagem, comando, timeout_s=args.timeout
        )
    except SandboxError as exc:
        print(f"sandbox-agente: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
