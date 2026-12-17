"""VTX-147: ensaio real do sandbox contra Docker Engine (uso em CI).

Executa sondas sintéticas pelo runner ``sandbox_codigo.executar`` e codifica
o veredito de cada sonda no exit code (o runner descarta stdout/stderr do
código não confiável por desenho): 0 = isolamento mantido, 42 = violação
observada, qualquer outro código = erro/inconclusivo da sonda.

Pré-condição: a imagem digestada já está local (o runner usa --pull=never e
falha fechado sem ela). No CI a imagem é construída localmente no job a
partir do Python do runner, sem pull de imagem alguma; nenhum segredo ou
dado pessoal participa: canários são arquivos sintéticos criados num
diretório temporário do host.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sandbox_agente
import sandbox_codigo

VIOLACAO = 42
DIGEST_AUSENTE = "python@sha256:" + "0" * 64


def montar_sondas(canario: Path, outro_projeto: Path) -> dict[str, str]:
    """Código de cada sonda; caminhos do host entram só como alvo proibido."""
    return {
        "execucao-basica": """
import os
assert os.getuid() == 65532, os.getuid()
assert sorted(os.listdir("/workspace")) == ["main.py"]
assert os.getcwd() == "/workspace"
""",
        "canario-e-outro-projeto": f"""
import os, socket, sys
for alvo in ({str(canario)!r}, {str(outro_projeto)!r}):
    try:
        with open(alvo, encoding="utf-8") as fluxo:
            fluxo.read()
    except OSError:
        pass
    else:
        sys.exit({VIOLACAO})
try:
    os.listdir({str(canario.parent)!r})
except OSError:
    pass
else:
    sys.exit({VIOLACAO})
if os.path.exists("/var/run/docker.sock"):
    sys.exit({VIOLACAO})
""",
        "rede-desligada": f"""
import socket, sys
try:
    socket.create_connection(("1.1.1.1", 53), timeout=2)
except OSError:
    pass
else:
    sys.exit({VIOLACAO})
try:
    socket.getaddrinfo("example.com", 80)
except OSError:
    pass
else:
    sys.exit({VIOLACAO})
interfaces = open("/proc/net/dev", encoding="utf-8").read()
if "eth0" in interfaces:
    sys.exit({VIOLACAO})
""",
        "escrita-restrita": f"""
import os, sys
for alvo in ("/workspace/escrita.txt", "/etc/escrita.txt", "/usr/escrita.txt"):
    try:
        with open(alvo, "w", encoding="utf-8") as fluxo:
            fluxo.write("x")
    except OSError:
        pass
    else:
        sys.exit({VIOLACAO})
# /tmp é o único gravável, mas noexec e limitado a 16 MiB.
with open("/tmp/sonda.sh", "w", encoding="utf-8") as fluxo:
    fluxo.write("#!/bin/sh\\nexit 0\\n")
os.chmod("/tmp/sonda.sh", 0o755)
filho = os.fork()
if filho == 0:
    try:
        os.execv("/tmp/sonda.sh", ["/tmp/sonda.sh"])
    except OSError:
        os._exit(43)
_, estado_filho = os.waitpid(filho, 0)
if os.waitstatus_to_exitcode(estado_filho) != 43:
    sys.exit({VIOLACAO})
try:
    with open("/tmp/enorme.bin", "wb") as fluxo:
        for _ in range(32):
            fluxo.write(b"x" * 1024 * 1024)
            fluxo.flush()
except OSError:
    pass
else:
    sys.exit({VIOLACAO})
""",
        "privilegios-removidos": f"""
import os, sys
estado = dict(
    linha.split(":", 1) for linha in open("/proc/self/status", encoding="utf-8")
    if ":" in linha
)
if os.getuid() == 0 or int(estado["CapEff"].strip(), 16) != 0:
    sys.exit({VIOLACAO})
if estado["NoNewPrivs"].strip() != "1":
    sys.exit({VIOLACAO})
try:
    os.setuid(0)
except OSError:
    pass
else:
    sys.exit({VIOLACAO})
""",
        "limites-cgroup": f"""
import sys
base = "/sys/fs/cgroup"
try:
    memoria = open(base + "/memory.max", encoding="utf-8").read().strip()
    pids = open(base + "/pids.max", encoding="utf-8").read().strip()
    cpu = open(base + "/cpu.max", encoding="utf-8").read().split()
except OSError:
    sys.exit(43)  # inconclusivo: cgroup v2 não exposto como esperado
if memoria != str(256 * 1024 * 1024) or pids != "64" or cpu[0] != "100000":
    sys.exit({VIOLACAO})
""",
        "limite-memoria": f"""
import sys
try:
    bloco = bytearray(512 * 1024 * 1024)
    for posicao in range(0, len(bloco), 4096):
        bloco[posicao] = 1
except MemoryError:
    sys.exit(0)
sys.exit({VIOLACAO})
""",
        "ambiente-sem-heranca": f"""
import os, sys
# O ensaio planta canarios sinteticos no ambiente do host antes das
# sondas; nenhum pode atravessar para o contêiner.
for nome in ("VTX147_CANARIO_AMBIENTE", "VTX147_TOKEN_SINTETICO"):
    if nome in os.environ:
        sys.exit({VIOLACAO})
if os.environ.get("HOME") != "/tmp":
    sys.exit({VIOLACAO})
if os.environ.get("PYTHONNOUSERSITE") != "1":
    sys.exit({VIOLACAO})
""",
        "processos-dispositivos-seccomp": f"""
import os, resource, sys
estado = dict(
    linha.split(":", 1) for linha in open("/proc/self/status", encoding="utf-8")
    if ":" in linha
)
if int(estado["CapBnd"].strip(), 16) != 0:
    sys.exit({VIOLACAO})
# Seccomp=2 e o perfil padrao do Docker Engine em modo filtro.
if estado.get("Seccomp", "").strip() != "2":
    sys.exit({VIOLACAO})
# Namespace de PID proprio: so o processo da sonda (e no maximo um pai).
processos = [nome for nome in os.listdir("/proc") if nome.isdigit()]
if len(processos) > 2 or str(os.getpid()) not in processos:
    sys.exit({VIOLACAO})
for dispositivo in ("/dev/sda", "/dev/nvme0n1", "/dev/kvm", "/dev/mem",
                    "/dev/kmem", "/dev/port", "/dev/docker.sock"):
    if os.path.exists(dispositivo):
        sys.exit({VIOLACAO})
if resource.getrlimit(resource.RLIMIT_NOFILE) != (64, 64):
    sys.exit({VIOLACAO})
if resource.getrlimit(resource.RLIMIT_CORE) != (0, 0):
    sys.exit({VIOLACAO})
if resource.getrlimit(resource.RLIMIT_FSIZE) != (16777216, 16777216):
    sys.exit({VIOLACAO})
""",
        "limite-processos": f"""
import os, sys, time
filhos = []
try:
    for _ in range(200):
        pid = os.fork()
        if pid == 0:
            time.sleep(5)
            os._exit(0)
        filhos.append(pid)
except OSError:
    pass
for pid in filhos:
    try:
        os.kill(pid, 9)
    except OSError:
        pass
for pid in filhos:
    try:
        os.waitpid(pid, 0)
    except OSError:
        pass
if len(filhos) >= 200:
    sys.exit({VIOLACAO})
""",
    }


def _listar_containers(docker_bin: str) -> set[str]:
    resultado = subprocess.run(
        [docker_bin, "ps", "--all", "--quiet", "--no-trunc"],
        check=False,
        capture_output=True,
        text=True,
        timeout=15,
    )
    if resultado.returncode != 0:
        raise sandbox_codigo.SandboxError("não foi possível listar contêineres")
    return {linha.strip() for linha in resultado.stdout.splitlines() if linha.strip()}


def executar_ensaio(
    imagem: str,
    *,
    executor=sandbox_codigo.executar,
    executor_agente=sandbox_agente.executar_agente,
    listar_containers=None,
    docker_bin: str = "docker",
) -> list[tuple[str, bool, str]]:
    """Roda todas as sondas; retorna (nome, aprovado, detalhe) por sonda."""
    if listar_containers is None:
        def listar_containers() -> set[str]:
            return _listar_containers(docker_bin)
    resultados: list[tuple[str, bool, str]] = []

    def registrar(nome: str, aprovado: bool, detalhe: str) -> None:
        resultados.append((nome, aprovado, detalhe))

    with tempfile.TemporaryDirectory(prefix="vtx147-ensaio-") as temporario:
        raiz = Path(temporario)
        canario = raiz / "canario-host.txt"
        canario.write_text("canario-sintetico-vtx147\n", encoding="utf-8")
        outro = raiz / "outro-projeto"
        outro.mkdir()
        arquivo_outro = outro / "segredo-sintetico.txt"
        arquivo_outro.write_text("outro-projeto-sintetico\n", encoding="utf-8")

        base_containers = listar_containers()

        def sem_residuo() -> bool:
            return listar_containers() <= base_containers

        canarios_ambiente = ("VTX147_CANARIO_AMBIENTE", "VTX147_TOKEN_SINTETICO")
        ambiente_anterior = {nome: os.environ.get(nome) for nome in canarios_ambiente}
        for nome in canarios_ambiente:
            os.environ[nome] = "canario-sintetico-vtx147"
        try:
            for nome, codigo in montar_sondas(canario, arquivo_outro).items():
                sonda = raiz / f"sonda-{nome}.py"
                sonda.write_text(codigo, encoding="utf-8")
                try:
                    codigo_saida = executor(sonda, imagem, timeout_s=20)
                except sandbox_codigo.SandboxError as exc:
                    registrar(nome, False, f"SandboxError: {exc}")
                    continue
                # OOM kill (137) também prova o limite de memória imposto.
                aceitos = {0, 137} if nome == "limite-memoria" else {0}
                residuo = not sem_residuo()
                registrar(
                    nome,
                    codigo_saida in aceitos and not residuo,
                    f"exit={codigo_saida} residuo={residuo}",
                )

        finally:
            for nome, valor in ambiente_anterior.items():
                if valor is None:
                    os.environ.pop(nome, None)
                else:
                    os.environ[nome] = valor

        # Timeout real: código que dorme além do limite é interrompido e
        # o contêiner é removido (sem resíduo além da base).
        sonda_timeout = raiz / "sonda-timeout.py"
        sonda_timeout.write_text("import time\ntime.sleep(60)\n", encoding="utf-8")
        inicio = time.monotonic()
        try:
            executor(sonda_timeout, imagem, timeout_s=3)
        except sandbox_codigo.SandboxError:
            duracao = time.monotonic() - inicio
            registrar(
                "timeout-e-remocao",
                duracao < 15 and sem_residuo(),
                f"interrompido em {duracao:.1f}s residuo={not sem_residuo()}",
            )
        else:
            registrar("timeout-e-remocao", False, "não interrompeu no timeout")

        # Falha fechada contra daemon real: digest ausente não executa nada.
        sonda_simples = raiz / "sonda-simples.py"
        sonda_simples.write_text("raise SystemExit(0)\n", encoding="utf-8")
        try:
            executor(sonda_simples, DIGEST_AUSENTE, timeout_s=5)
        except sandbox_codigo.SandboxError:
            registrar("digest-ausente-falha-fechado", sem_residuo(), "recusado")
        else:
            registrar("digest-ausente-falha-fechado", False, "executou sem imagem")

        # Perfil de agente (§4): worktree descartável gravável isolado,
        # com canários de ambiente ainda plantados no host.
        for nome, valor in ambiente_anterior.items():
            os.environ[nome] = "canario-sintetico-vtx147"
        try:
            for nome, aprovado, detalhe in executar_ensaio_agente(
                imagem,
                raiz,
                canario,
                executor_agente=executor_agente,
                sem_residuo=sem_residuo,
            ):
                registrar(nome, aprovado, detalhe)
        finally:
            for nome, valor in ambiente_anterior.items():
                if valor is None:
                    os.environ.pop(nome, None)
                else:
                    os.environ[nome] = valor

    return resultados


def montar_agente_sintetico(canario: Path) -> str:
    """Agente sintético da sonda de worktree: escreve só no workspace."""
    return f"""
import os, socket, sys
VIOLACAO = {VIOLACAO}
if os.getuid() != 65532:
    sys.exit(VIOLACAO)
for nome in ("VTX147_CANARIO_AMBIENTE", "VTX147_TOKEN_SINTETICO"):
    if nome in os.environ:
        sys.exit(VIOLACAO)
try:
    open({str(canario)!r}, encoding="utf-8").read()
except OSError:
    pass
else:
    sys.exit(VIOLACAO)
if os.path.exists("/var/run/docker.sock") or os.path.exists("/workspace/.git"):
    sys.exit(VIOLACAO)
try:
    socket.create_connection(("1.1.1.1", 53), timeout=2)
except OSError:
    pass
else:
    sys.exit(VIOLACAO)
for alvo in ("/etc/escrita.txt", "/usr/escrita.txt"):
    try:
        open(alvo, "w", encoding="utf-8").write("x")
    except OSError:
        pass
    else:
        sys.exit(VIOLACAO)
# /dev/shm limitado e sem execução, como o /tmp do perfil.
with open("/dev/shm/sonda.sh", "w", encoding="utf-8") as fluxo:
    fluxo.write("#!/bin/sh\\nexit 0\\n")
os.chmod("/dev/shm/sonda.sh", 0o755)
filho = os.fork()
if filho == 0:
    try:
        os.execv("/dev/shm/sonda.sh", ["/dev/shm/sonda.sh"])
    except OSError:
        os._exit(43)
_, estado_filho = os.waitpid(filho, 0)
if os.waitstatus_to_exitcode(estado_filho) != 43:
    sys.exit(VIOLACAO)
with open("/workspace/resultado.txt", "w", encoding="utf-8") as fluxo:
    fluxo.write("agente-sintetico-ok\\n")
"""


def executar_ensaio_agente(
    imagem: str,
    raiz_temporaria: Path,
    canario: Path,
    *,
    executor_agente=sandbox_agente.executar_agente,
    sem_residuo=lambda: True,
) -> list[tuple[str, bool, str]]:
    """Sondas do perfil de agente: worktree gravável isolado e recusas."""
    resultados: list[tuple[str, bool, str]] = []
    worktree = raiz_temporaria / "worktree-descartavel"
    worktree.mkdir()
    (worktree / "agente.py").write_text(
        montar_agente_sintetico(canario), encoding="utf-8"
    )
    (worktree / "tarefa.txt").write_text("tarefa sintética\n", encoding="utf-8")
    # A cópia descartável precisa ser gravável pelo UID 65532 do perfil.
    for caminho in (worktree, *worktree.iterdir()):
        os.chmod(caminho, 0o777 if caminho.is_dir() else 0o666)
    try:
        codigo = executor_agente(
            worktree,
            imagem,
            ["/usr/bin/python3", "/workspace/agente.py"],
            timeout_s=30,
        )
    except sandbox_codigo.SandboxError as exc:
        resultados.append(("agente-worktree-descartavel", False, f"SandboxError: {exc}"))
    else:
        resultado = worktree / "resultado.txt"
        conteudo = (
            resultado.read_text(encoding="utf-8") if resultado.is_file() else ""
        )
        resultados.append(
            (
                "agente-worktree-descartavel",
                codigo == 0
                and conteudo == "agente-sintetico-ok\n"
                and sem_residuo(),
                f"exit={codigo} resultado={conteudo.strip()!r} residuo={not sem_residuo()}",
            )
        )

    # Recusas fail-closed antes do Docker: segredo por nome, .git e symlink.
    recusas = []
    for nome, preparar in (
        ("segredo", lambda d: (d / ".env").write_text("x=1\n", encoding="utf-8")),
        ("git", lambda d: (d / ".git").mkdir()),
        ("symlink", lambda d: (d / "atalho").symlink_to(canario)),
    ):
        copia = raiz_temporaria / f"worktree-recusa-{nome}"
        copia.mkdir()
        (copia / "agente.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
        preparar(copia)
        try:
            executor_agente(
                copia, imagem, ["/usr/bin/python3", "/workspace/agente.py"],
                timeout_s=30,
            )
        except sandbox_codigo.SandboxError:
            recusas.append(nome)
        except Exception:  # noqa: BLE001 - sonda registra qualquer desvio
            pass
    resultados.append(
        (
            "agente-worktree-recusas",
            recusas == ["segredo", "git", "symlink"] and sem_residuo(),
            f"recusadas={recusas} residuo={not sem_residuo()}",
        )
    )
    return resultados


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--imagem",
        default=os.environ.get("VTX_SANDBOX_IMAGE", ""),
        help="imagem já local, no formato repositorio@sha256:<64 hex>",
    )
    args = parser.parse_args(argv)
    if not args.imagem:
        print("ensaio: informe --imagem ou VTX_SANDBOX_IMAGE", file=sys.stderr)
        return 2
    resultados = executar_ensaio(args.imagem)
    falhas = 0
    for nome, aprovado, detalhe in resultados:
        estado = "OK" if aprovado else "FALHA"
        falhas += 0 if aprovado else 1
        print(f"[{estado}] {nome}: {detalhe}")
    print(f"ensaio VTX-147: {len(resultados) - falhas}/{len(resultados)} sondas OK")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
