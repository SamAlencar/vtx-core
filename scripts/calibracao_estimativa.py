#!/usr/bin/env python3
"""VTX-030: confere a calibração da estimativa do incremento 1 do med-hub.

A estimativa registrada em knowledge/gestao/estimativas.md §3 é de 16 dias
corridos (P85) após o A2 da VTX-197, com aceite de calibração
erro = |real - estimado| ÷ real ≤ 30%. Este script não reestima: a estimativa
fica congelada para a conferência ser honesta. Ele lê o `respondido_em` do A2
da VTX-197 e o status das histórias do incremento (VTX-245, VTX-246, VTX-247)
do backlog e diz, para uma data de referência, se a calibração está pendente,
calibrada, fora da faixa ou vencida sem aceite.

Uso:
    python scripts/calibracao_estimativa.py [--backlog backlog] [--hoje AAAA-MM-DD]
                                            [--aceite AAAA-MM-DD] [--estimado 16]

Sem `--aceite`, nenhum aceite é inferido do status das histórias: o aceite do
incremento é o registro da retrospectiva, não a conclusão da última história.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backlog_lib import carregar

ESTIMADO_DIAS = 16
TOLERANCIA = 0.30
TAREFA_A2 = "VTX-197"
HISTORIAS_INCREMENTO = ("VTX-245", "VTX-246", "VTX-247")


def faixa_calibrada(estimado: int, tolerancia: float = TOLERANCIA) -> tuple[int, int]:
    """Intervalo fechado de dias reais com |real - estimado| ÷ real ≤ tolerância."""
    if estimado <= 0:
        raise ValueError("estimado deve ser positivo")
    if not 0 < tolerancia < 1:
        raise ValueError("tolerância deve estar entre 0 e 1, sem incluir os extremos")
    return math.ceil(estimado / (1 + tolerancia)), math.floor(estimado / (1 - tolerancia))


def avaliar(
    estimado: int,
    inicio: date,
    hoje: date,
    aceite: date | None = None,
    tolerancia: float = TOLERANCIA,
) -> dict:
    """Estado da calibração na data de referência; falha fechado em entrada inválida."""
    minimo, maximo = faixa_calibrada(estimado, tolerancia)
    if hoje < inicio:
        raise ValueError("data de referência anterior ao início (A2)")
    if aceite is not None and aceite < inicio:
        raise ValueError("aceite anterior ao início (A2)")
    if aceite is not None and aceite > hoje:
        raise ValueError("aceite posterior à data de referência")
    resultado = {
        "estimado_dias": estimado,
        "inicio_a2": inicio.isoformat(),
        "data_prevista": (inicio + timedelta(days=estimado)).isoformat(),
        "janela_calibrada": {
            "dias_reais": [minimo, maximo],
            "aceite_entre": [
                (inicio + timedelta(days=minimo)).isoformat(),
                (inicio + timedelta(days=maximo)).isoformat(),
            ],
        },
        "dias_decorridos": (hoje - inicio).days,
        "aceite": aceite.isoformat() if aceite else None,
        "dias_reais": None,
        "erro": None,
        "status": None,
    }
    if aceite is not None:
        real = (aceite - inicio).days
        resultado["dias_reais"] = real
        if real <= 0:
            resultado["status"] = "fora_da_faixa"
            return resultado
        erro = abs(real - estimado) / real
        resultado["erro"] = round(erro, 4)
        resultado["status"] = "calibrada" if erro <= tolerancia else "fora_da_faixa"
        return resultado
    if resultado["dias_decorridos"] > maximo:
        # Mesmo aceitando hoje, o erro já passaria da tolerância: não é mais
        # pendência de medição, é calibração reprovada aguardando registro.
        resultado["status"] = "vencida_sem_aceite"
    else:
        resultado["status"] = "pendente"
    return resultado


def estado_do_backlog(dir_backlog: str, hoje: date, aceite: date | None, estimado: int) -> dict:
    projeto, _dias = carregar(dir_backlog)
    por_id = {t["id"]: t for t in projeto.get("tarefas", [])}
    tarefa_a2 = por_id.get(TAREFA_A2)
    if tarefa_a2 is None:
        raise ValueError(f"{TAREFA_A2} não encontrada no backlog")
    respondido_em = (tarefa_a2.get("aprovacao") or {}).get("respondido_em")
    if not respondido_em:
        raise ValueError(f"{TAREFA_A2} sem aprovacao.respondido_em: o relógio da estimativa não começou")
    inicio = date.fromisoformat(str(respondido_em))
    historias = {}
    for tid in HISTORIAS_INCREMENTO:
        if tid not in por_id:
            raise ValueError(f"{tid} não encontrada no backlog")
        historias[tid] = por_id[tid].get("status")
    resultado = avaliar(estimado, inicio, hoje, aceite)
    resultado["historias_incremento"] = historias
    resultado["incremento_aceito"] = aceite is not None
    return resultado


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backlog", default="backlog", help="diretório do backlog (padrão: backlog)")
    parser.add_argument("--hoje", help="data de referência AAAA-MM-DD (padrão: hoje)")
    parser.add_argument("--aceite", help="data do aceite do incremento registrada na retrospectiva")
    parser.add_argument("--estimado", type=int, default=ESTIMADO_DIAS, help="estimativa congelada em dias corridos")
    args = parser.parse_args(argv)
    try:
        hoje = date.fromisoformat(args.hoje) if args.hoje else date.today()
        aceite = date.fromisoformat(args.aceite) if args.aceite else None
        resultado = estado_do_backlog(args.backlog, hoje, aceite, args.estimado)
    except ValueError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
