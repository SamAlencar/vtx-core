"""Harness de integração ponta a ponta da operação reproduzível (VTX-295).

Compõe, sem duplicar testes unitários nem os artefatos dos golden paths:

1. bootstrap de projeto Python limpo (``scripts/bootstrap_projeto.sh``);
2. carregamento de instruções/contexto (AGENTS.md do projeto gerado,
   ``scripts/pacote_contexto.py`` da VTX-295 e referência aos golden paths);
3. execução de uma tarefa sintética no projeto gerado, com o ciclo de vida
   entre agentes (``scripts/ciclo_vida_agentes.py``);
4. verificações no projeto gerado (unittest e ruff, quando disponível);
5. revisão independente por handoff validado
   (``scripts/validar_handoff.py``), com revisor diferente do produtor;
6. preparação de merge: CI verde e veredito aprovado na HEAD exata, no
   formato reconhecido por ``scripts/mesclar_pr.sh``. Nenhum merge real é
   executado e o produtor nunca aprova o próprio trabalho.

Cada etapa devolve evidência própria. Falhas injetadas (``falha=...``)
levantam :class:`FalhaEtapa` com a etapa, o diagnóstico esperado e as
evidências das etapas anteriores preservadas.

Limites nomeados: o cenário é sintético e roda em CI; ele não comprova o
carregamento real no Cursor/VS Code do Samuel (VTX-279), não fecha a
partida plug and play (VTX-277) nem o exemplo nos dois editores (VTX-285).
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))

from ciclo_vida_agentes import CicloVidaTarefa, Estado
from validar_handoff import validar_documento

ETAPAS = (
    "bootstrap",
    "contexto",
    "execucao",
    "verificacoes",
    "revisao",
    "preparacao_merge",
)
FALHAS_INJETAVEIS = ("bootstrap", "contexto", "verificacao", "revisao", "merge")
PRODUTOR = "agente-produtor-sintetico"
REVISOR = "agente-revisor-sintetico"
_RE_VEREDITO = re.compile(
    r"^\*\*Veredito:\s*(?P<veredito>[^*]+)\*\*[^\n]*HEAD[ `]*`(?P<head>[0-9a-f]{7,40})`"
)


@dataclass
class Etapa:
    """Evidência de uma etapa do cenário ponta a ponta."""

    nome: str
    status: str  # "passou" ou "parcial" (não medido, nunca aprovação)
    evidencia: str
    comando: str = ""


@dataclass
class FalhaEtapa(Exception):
    """Falha localizada numa etapa, com diagnóstico e evidências anteriores."""

    etapa: str
    diagnostico: str
    evidencias: list[Etapa] = field(default_factory=list)

    def __str__(self) -> str:
        return f"etapa {self.etapa}: {self.diagnostico}"


def _rodar(
    comando: list[str],
    cwd: Path,
    etapa: str,
    evidencias: list[Etapa],
    timeout: int = 180,
) -> str:
    try:
        resultado = subprocess.run(
            comando, cwd=cwd, capture_output=True, text=True,
            check=False, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as erro:
        raise FalhaEtapa(
            etapa, f"comando não executou ({' '.join(comando)}): {erro}",
            list(evidencias),
        ) from erro
    saida = (resultado.stdout or "") + (resultado.stderr or "")
    if resultado.returncode != 0:
        cauda = "\n".join(saida.strip().splitlines()[-12:])
        raise FalhaEtapa(
            etapa,
            f"comando {' '.join(comando)} terminou com código "
            f"{resultado.returncode}:\n{cauda}",
            list(evidencias),
        )
    return saida


def preparar_merge(head: str, veredito: str, ci_verde: bool) -> str:
    """Valida o portão de merge sem mesclar: CI verde + veredito na HEAD exata."""
    if not ci_verde:
        raise FalhaEtapa(
            "preparacao_merge", "CI não está verde na HEAD; merge recusado"
        )
    encontrado = _RE_VEREDITO.search(veredito.strip())
    if encontrado is None:
        raise FalhaEtapa(
            "preparacao_merge",
            "veredito fora do formato reconhecido "
            "(**Veredito: ...** (HEAD `<sha>`)); merge recusado",
        )
    if encontrado.group("veredito").strip() != "Aprovado":
        raise FalhaEtapa(
            "preparacao_merge",
            f"veredito não aprovado ({encontrado.group('veredito').strip()}); "
            "merge recusado",
        )
    if encontrado.group("head") != head:
        raise FalhaEtapa(
            "preparacao_merge",
            f"veredito cobre a HEAD {encontrado.group('head')}, não a HEAD "
            f"exata {head}; merge recusado",
        )
    return head


def _handoff(head_sintetica: str, evidencias: list[Etapa]) -> dict:
    return {
        "schema_version": 1,
        "origem": PRODUTOR,
        "destino": REVISOR,
        "dono": REVISOR,
        "tarefa": "VTX-295",
        "artefato": "tests/integration/harness.py",
        "criterio_saida": "cenário limpo verde com evidência por etapa",
        "estado": "pronto",
        "evidencias": [
            {"tipo": "commit", "referencia": head_sintetica},
            *(
                {"tipo": "arquivo", "referencia": f"etapa:{etapa.nome}"}
                for etapa in evidencias
            ),
        ],
        "pendencias": [],
        "duvidas": [],
        "decisoes": {"A1": [], "A2": []},
        "proximo_passo": "revisor independente confere e prepara o merge",
    }


def _localizar_ruff() -> str | None:
    """Binário do ruff no PATH ou ao lado do interpretador, se existir."""
    encontrado = shutil.which("ruff")
    if encontrado:
        return encontrado
    vizinho = Path(sys.executable).parent / "ruff"
    return str(vizinho) if vizinho.is_file() else None


def executar_cenario(
    destino: Path,
    raiz: Path = RAIZ,
    falha: str | None = None,
    exigir_ruff: bool | None = None,
) -> list[Etapa]:
    """Executa o cenário limpo inteiro ou injeta uma falha nomeada."""
    if falha is not None and falha not in FALHAS_INJETAVEIS:
        raise ValueError(
            f"falha desconhecida: {falha!r} (use {', '.join(FALHAS_INJETAVEIS)})"
        )
    evidencias: list[Etapa] = []

    # 1. Bootstrap de projeto limpo pelo script existente.
    if falha == "bootstrap":
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "ocupado.txt").write_text("não vazio\n", encoding="utf-8")
    comando_bootstrap = [
        "bash", str(raiz / "scripts" / "bootstrap_projeto.sh"),
        "--tipo", "python", "demo-e2e", str(destino),
    ]
    _rodar(comando_bootstrap, raiz, "bootstrap", evidencias)
    for esperado in ("AGENTS.md", "src/hello.py", "tests/test_hello.py"):
        if not (destino / esperado).is_file():
            raise FalhaEtapa(
                "bootstrap", f"projeto gerado sem {esperado}", list(evidencias)
            )
    evidencias.append(Etapa(
        "bootstrap", "passou",
        "projeto Python gerado em destino limpo com AGENTS.md, "
        "src/hello.py e tests/test_hello.py",
        " ".join(comando_bootstrap),
    ))

    # 2. Carregamento de instruções/contexto sem copiar os golden paths.
    instrucoes = (destino / "AGENTS.md").read_text(encoding="utf-8")
    if "demo-e2e" not in instrucoes or "Governança A0" not in instrucoes:
        raise FalhaEtapa(
            "contexto",
            "AGENTS.md do projeto gerado sem nome do projeto ou governança",
            list(evidencias),
        )
    golden = raiz / "knowledge" / "engenharia" / "golden-paths.md"
    if "Exemplo ponta a ponta" not in golden.read_text(encoding="utf-8"):
        raise FalhaEtapa(
            "contexto", "golden paths sem o exemplo ponta a ponta de referência",
            list(evidencias),
        )
    tarefa_pacote = "VTX-999" if falha == "contexto" else "VTX-295"
    comando_contexto = [
        sys.executable, str(raiz / "scripts" / "pacote_contexto.py"),
        tarefa_pacote,
    ]
    pacote = _rodar(comando_contexto, raiz, "contexto", evidencias, timeout=60)
    for trecho in ("Aceite:", "Papel:", "Dependências:", "Verificação:"):
        if trecho not in pacote:
            raise FalhaEtapa(
                "contexto", f"pacote de contexto sem {trecho!r}",
                list(evidencias),
            )
    evidencias.append(Etapa(
        "contexto", "passou",
        "instruções do projeto gerado lidas, golden paths referenciados e "
        "pacote de contexto da VTX-295 com aceite, papel, dependências e "
        "verificação",
        " ".join(comando_contexto),
    ))

    # 3. Execução de tarefa sintética + ciclo de vida entre agentes.
    ciclo = CicloVidaTarefa()
    ciclo.aplicar("iniciar", event_id="e2e-1", ator="executor")
    (destino / "src" / "saudacao.py").write_text(
        '"""Saudação da tarefa sintética do cenário ponta a ponta."""\n\n\n'
        'def saudar(nome: str) -> str:\n'
        '    return f"Olá, {nome}!"\n',
        encoding="utf-8",
    )
    (destino / "tests" / "test_saudacao.py").write_text(
        "import sys\n"
        "import unittest\n"
        "from pathlib import Path\n\n"
        'sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))\n'
        "from saudacao import saudar\n\n\n"
        "class TestSaudacao(unittest.TestCase):\n"
        "    def test_saudar(self):\n"
        '        self.assertEqual(saudar("VTX"), "Olá, VTX!")\n\n\n'
        'if __name__ == "__main__":\n'
        "    unittest.main()\n",
        encoding="utf-8",
    )
    if falha == "verificacao":
        (destino / "tests" / "test_falha_injetada.py").write_text(
            "import unittest\n\n\n"
            "class TestFalhaInjetada(unittest.TestCase):\n"
            "    def test_falha_injetada(self):\n"
            '        self.fail("falha injetada do cenário VTX-295")\n',
            encoding="utf-8",
        )
    estado = ciclo.aplicar("transferir", event_id="e2e-2", ator="emissor")
    if estado != Estado.AGUARDANDO_ACEITE:
        raise FalhaEtapa(
            "execucao", f"ciclo de vida em {estado}, esperado aguardando_aceite",
            list(evidencias),
        )
    evidencias.append(Etapa(
        "execucao", "passou",
        "tarefa sintética implementada no projeto gerado "
        "(src/saudacao.py + tests/test_saudacao.py) e transferida para "
        "aceite pelo ciclo de vida",
    ))

    # 4. Verificações no projeto gerado: unittest e ruff quando disponível.
    comando_testes = [
        sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v",
    ]
    saida_testes = _rodar(
        comando_testes, destino, "verificacoes", evidencias, timeout=120
    )
    if "OK" not in saida_testes:
        raise FalhaEtapa(
            "verificacoes", "unittest do projeto gerado sem OK final",
            list(evidencias),
        )
    # Em CI o ruff é instalado pelo uv sync e exigido: sem o binário a
    # etapa falha em vez de ficar parcial, para o cenário limpo não passar
    # verde sem a verificação que o documento promete.
    if exigir_ruff is None:
        exigir_ruff = bool(os.environ.get("CI"))
    ruff = _localizar_ruff()
    if ruff is not None:
        _rodar([ruff, "check", "src", "tests"], destino,
               "verificacoes", evidencias, timeout=120)
        evidencias.append(Etapa(
            "verificacoes", "passou",
            "unittest do projeto gerado verde e ruff sem achados em src/tests",
            " ".join(comando_testes),
        ))
    elif exigir_ruff:
        raise FalhaEtapa(
            "verificacoes",
            "ruff exigido neste ambiente (CI) mas o binário não foi "
            "encontrado; verificação não medida não aprova o cenário",
            list(evidencias),
        )
    else:
        evidencias.append(Etapa(
            "verificacoes", "parcial",
            "unittest do projeto gerado verde; ruff não medido "
            "(binário ausente neste ambiente, o que não é aprovação)",
            " ".join(comando_testes),
        ))

    # 5. Revisão independente: handoff validado e aceite pelo receptor.
    if PRODUTOR == REVISOR:
        raise FalhaEtapa(
            "revisao", "produtor e revisor são o mesmo agente",
            list(evidencias),
        )
    head_sintetica = hashlib.sha256(
        "\n".join(f"{e.nome}:{e.status}:{e.evidencia}" for e in evidencias)
        .encode("utf-8")
    ).hexdigest()[:40]
    handoff = _handoff(head_sintetica, evidencias)
    if falha == "revisao":
        del handoff["dono"]
    erros = validar_documento(handoff)
    if erros:
        raise FalhaEtapa(
            "revisao",
            "handoff recusado pelo schema: " + "; ".join(erros),
            list(evidencias),
        )
    ciclo.aplicar("aceitar", event_id="e2e-3", ator="receptor")
    estado = ciclo.aplicar("concluir", event_id="e2e-4", ator="executor")
    if estado != Estado.CONCLUIDA:
        raise FalhaEtapa(
            "revisao", f"ciclo de vida em {estado}, esperado concluida",
            list(evidencias),
        )
    evidencias.append(Etapa(
        "revisao", "passou",
        f"handoff válido de {PRODUTOR} para {REVISOR} (revisor diferente do "
        "produtor), aceite do receptor e conclusão no ciclo de vida",
    ))

    # 6. Preparação de merge: portão conferido, merge nunca executado aqui.
    head_veredito = "0" * 40 if falha == "merge" else head_sintetica
    veredito = f"**Veredito: Aprovado** (HEAD `{head_veredito}`)"
    try:
        preparar_merge(head_sintetica, veredito, ci_verde=True)
    except FalhaEtapa as erro:
        erro.evidencias = list(evidencias)
        raise
    evidencias.append(Etapa(
        "preparacao_merge", "passou",
        f"CI verde sintético e veredito aprovado na HEAD exata "
        f"{head_sintetica}; merge não executado pelo harness e produtor "
        "não mescla o próprio PR",
    ))
    return evidencias
