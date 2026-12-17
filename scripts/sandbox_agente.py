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
import os
import re
import stat
import sys
import tempfile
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
)
_SHELLS_PROIBIDOS = {"sh", "bash", "zsh", "fish", "dash", "ash", "ksh", "csh", "tcsh"}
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


def _base_sem_backup(minusculo: str) -> str:
    """Remove sufixos de backup/rotação repetidos e confere o nome base."""
    base = minusculo.strip().rstrip(".")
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


def _nome_conhecido(minusculo: str) -> bool:
    if minusculo == ".env" or minusculo.startswith(".env.") or ".env." in minusculo:
        return True
    if minusculo in _ARQUIVOS_PROIBIDOS:
        return True
    # Nome conhecido com extensão extra expõe o mesmo conteúdo:
    # "credentials.json.txt", "cert.pem.txt", "prod.tfvars.json".
    if any(minusculo.startswith(nome + ".") for nome in _ARQUIVOS_PROIBIDOS):
        return True
    if any(sufixo + "." in minusculo for sufixo in _SUFIXOS_PROIBIDOS):
        return True
    if minusculo.startswith("id_") and not minusculo.endswith(".pub"):
        return True
    return minusculo.endswith(_SUFIXOS_PROIBIDOS)


def _nome_proibido(nome: str) -> bool:
    minusculo = nome.lower().strip().rstrip(".")
    return _nome_conhecido(minusculo) or _nome_conhecido(_base_sem_backup(minusculo))


def _caminho_proibido(partes: tuple[str, ...]) -> bool:
    """Trecho contíguo do caminho é diretório de credencial conhecido.

    A forma de backup do diretório (".config/docker.bak", ".config/gh.bak")
    guarda o mesmo conteúdo e também recusa.
    """
    normalizadas = tuple(_base_sem_backup(parte.lower()) for parte in partes)
    return any(
        normalizadas[i : i + len(caminho)] == caminho
        for caminho in _CAMINHOS_PROIBIDOS
        for i in range(len(normalizadas) - len(caminho) + 1)
    )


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
    partes_raiz = tuple(parte.lower() for parte in raiz.parts)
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
            if nome.lower() in _DIRETORIOS_PROIBIDOS or _nome_proibido(nome):
                raise SandboxError(f"diretório proibido na cópia descartável: {nome}")
            relativo = tuple(
                parte.lower() for parte in caminho.relative_to(raiz).parts
            )
            if _caminho_proibido(relativo):
                raise SandboxError(
                    f"diretório de credencial na cópia descartável: {nome}"
                )
            if caminho.is_symlink() or not caminho.is_dir():
                raise SandboxError("symlink ou arquivo especial na cópia descartável")
        for nome in nomes:
            caminho = base / nome
            if _nome_proibido(nome):
                raise SandboxError(f"arquivo proibido na cópia descartável: {nome}")
            info = caminho.lstat()
            if not stat.S_ISREG(info.st_mode):
                raise SandboxError("somente arquivos regulares na cópia descartável")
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
        if "\x00" in argumento or "\n" in argumento:
            raise SandboxError("argumento inválido no comando do agente")
    executavel = comando[0]
    if not executavel.startswith("/") or ".." in Path(executavel).parts:
        raise SandboxError("executável do agente deve ser caminho absoluto na imagem")
    if Path(executavel).name.lower() in _SHELLS_PROIBIDOS:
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
