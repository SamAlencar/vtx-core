"""Partida única do vtx-core: valida o ambiente e instala o hook local.

Uso: python scripts/partida.py [--check-only]
O modo padrão prepara o clone; --check-only não altera arquivos locais.
"""
import argparse
import shutil
import stat
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CHECAGENS = {
    "AGENTS.md": "leia o cartão de partida",
    "docs/instrucoes-de-uso.md": "instruções para humano e agentes",
    ".cursor/rules": "regras do Cursor",
    ".github/prompts": "prompts do Copilot",
    "backlog/projeto.yaml": "fila de tarefas",
    "scripts/doctor.py": "diagnóstico de ferramentas da partida",
    ".githooks/pre-push": "hook local instalado pela partida",
    ".vscode/tasks.json": "tarefa de abertura do editor",
}
MARCA_HOOK = "vtx-core VTX-225"


def diagnosticar(raiz=RAIZ, localizar=shutil.which, versao_python=None):
    """Retorna ausências estruturais sem alterar o clone."""
    problemas = []
    for caminho, descricao in CHECAGENS.items():
        if not (raiz / caminho).exists():
            problemas.append(f"falta {caminho} ({descricao})")
    if localizar("git") is None:
        problemas.append("Git não encontrado no PATH; instale o Git e repita a partida")
    # A partida também diagnostica Python antigo do usuário (UP036 não se aplica).
    versao = versao_python or sys.version_info
    if versao < (3, 12):  # noqa: UP036
        problemas.append("Python 3.12 ou superior é necessário")
    return problemas


def instalar_hook(raiz=RAIZ):
    """Instala o pre-push versionado sem sobrescrever hooks de terceiros."""
    origem = raiz / ".githooks" / "pre-push"
    if not origem.is_file():
        raise RuntimeError(f"hook versionado não encontrado: {origem}")

    hooks_path = subprocess.run(
        ["git", "config", "--local", "--get", "core.hooksPath"],
        cwd=raiz, capture_output=True, text=True, check=False,
    )
    if hooks_path.returncode == 0 and hooks_path.stdout.strip():
        raise RuntimeError(
            "core.hooksPath está definido; não alterei a configuração. "
            "Instale o hook no diretório configurado sem substituir hooks existentes."
        )

    resultado = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-path", "hooks"],
        cwd=raiz, capture_output=True, text=True, check=False,
    )
    if resultado.returncode != 0 or not resultado.stdout.strip():
        detalhe = resultado.stderr.strip() or "diretório Git não identificado"
        raise RuntimeError(f"não foi possível localizar hooks do clone: {detalhe}")

    destino = Path(resultado.stdout.strip()) / "pre-push"
    if destino.is_symlink() or (destino.exists() and not destino.is_file()):
        raise RuntimeError(
            f"hook pre-push existente não é arquivo regular em {destino}; "
            "não sobrescrevi."
        )
    if destino.exists() and MARCA_HOOK.encode() not in destino.read_bytes():
        raise RuntimeError(
            f"já existe hook pre-push de terceiros em {destino}; não sobrescrevi."
        )

    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, destino)
    destino.chmod(destino.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return destino


def main(argv=None, raiz=RAIZ, executar=subprocess.run, instalar=instalar_hook):
    parser = argparse.ArgumentParser(description="Preparar o ambiente de trabalho VTX.")
    parser.add_argument(
        "--check-only", action="store_true",
        help="executa os diagnósticos sem instalar ou alterar hooks",
    )
    args = parser.parse_args(argv)

    problemas = diagnosticar(raiz)
    if problemas:
        raise SystemExit("\n".join(problemas))

    doctor = executar(
        [sys.executable, str(raiz / "scripts" / "doctor.py")],
        cwd=raiz, check=False,
    )
    if doctor.returncode:
        raise SystemExit(
            f"Doctor encontrou problemas (código {doctor.returncode}); "
            "corrija os itens acima e repita a partida."
        )

    if not args.check_only:
        try:
            destino = instalar(raiz)
        except (OSError, RuntimeError) as erro:
            raise SystemExit(f"partida interrompida: {erro}") from erro
        print(f"hook pre-push instalado: {destino}")

    print("ambiente pronto: leia AGENTS.md e docs/instrucoes-de-uso.md.")
    print("próximo passo: solicite uma tarefa ou informe um ID do backlog.")
    return 0


if __name__ == "__main__":
    main()
