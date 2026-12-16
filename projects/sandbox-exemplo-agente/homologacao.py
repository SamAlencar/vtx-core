"""VTX-183: homologação local gratuita do exemplo, em um comando.

Roda, sem rede e sem custo: a eval completa, uma execução de exemplo com
log JSONL em arquivo temporário e a validação dos campos de custo do log.
Mede o tempo total — a métrica de onboarding é o tempo do agente novo, da
leitura do README até este comando verde; aqui fica registrado o tempo de
execução da homologação em si. Publicar em hospedagem externa é decisão
A2 do Samuel e não faz parte deste exemplo.
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agente_exemplo import DADOS_PADRAO, carregar_tarefas, executar, gravar_log  # noqa: E402
from avaliacao import rodar_eval  # noqa: E402


def homologar() -> tuple[bool, list[str]]:
    """Devolve (ok, linhas do relatório)."""
    linhas: list[str] = []
    tarefas = carregar_tarefas(DADOS_PADRAO)
    aprovados, total, falhas = rodar_eval(tarefas)
    linhas.append(f"eval: {aprovados}/{total} casos aprovados")
    linhas.extend(f"eval falhou: {falha}" for falha in falhas)
    resultado = executar("quais tarefas estão em andamento?", tarefas)
    linhas.append(f"execução de exemplo: {resultado['resposta'].splitlines()[0]}")
    with tempfile.TemporaryDirectory() as pasta:
        caminho_log = Path(pasta) / "log.jsonl"
        gravar_log(resultado["log"], caminho_log)
        registros = [
            json.loads(linha)
            for linha in caminho_log.read_text(encoding="utf-8").splitlines()
        ]
    eventos = [r["evento"] for r in registros]
    fim = registros[-1]
    log_ok = (
        eventos == ["inicio", "ferramenta", "fim"]
        and fim["custo_usd"] == 0.0
        and fim["ferramenta_chamada"] is True
    )
    linhas.append(f"log JSONL: eventos={eventos} custo_usd={fim['custo_usd']}")
    ok = aprovados == total and log_ok and bool(resultado["encontrados"])
    return ok, linhas


def main() -> int:
    inicio = time.perf_counter()
    ok, linhas = homologar()
    duracao_ms = round((time.perf_counter() - inicio) * 1000, 3)
    for linha in linhas:
        print(linha)
    print(f"homologação local: {'OK' if ok else 'FALHOU'} em {duracao_ms} ms")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
