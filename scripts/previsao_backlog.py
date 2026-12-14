#!/usr/bin/env python3
"""VTX-248: previsão de conclusão por fase (otimista e realista) a partir do throughput medido nos diários.

Método de knowledge/gestao/estimativas.md (VTX-030): throughput por dia ativo, fração de dias ativos e faixa
otimista a P85, sem story points. As contagens distinguem tarefas distintas de unidades estimadas de esforço: P/M valem 1 unidade e G vale 2 (será quebrada antes de executar). O throughput histórico conta tarefas concluídas; a previsão aproxima G como duas tarefas equivalentes até sua decomposição.
A data-base é a do diário mais recente, não o relógio, para o ROADMAP gerado ser reproduzível.
Uso: python scripts/previsao_backlog.py [dir_backlog]
"""
from __future__ import annotations

import math
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backlog_lib import carregar

PESO = {"P": 1, "M": 1, "G": 2}  # unidades de esforço equivalentes; G será decomposta antes de executar
PESO_SEM_TAMANHO = 1
JANELA_DIAS = 28
EXECUTAVEIS = {"a fazer", "em andamento"}


def _quantil(valores: list[float], q: float) -> float:
    """Quantil com interpolação linear (q em [0, 1])."""
    v = sorted(valores)
    if not v:
        return 0.0
    pos = (len(v) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def throughput(dias: list[dict], janela: int = JANELA_DIAS) -> dict:
    """Tarefas concluídas pela primeira vez por dia com diário, na janela que termina no diário mais recente."""
    vistos: set[str] = set()
    por_dia: dict[str, int] = {}
    for d in sorted(dias, key=lambda x: x["data"]):
        n = 0
        for t in d["tarefas"]:
            if str(t.get("status", "")).strip().lower() == "concluído" and t.get("id") not in vistos:
                vistos.add(t.get("id"))
                n += 1
        por_dia[d["data"]] = n
    if not por_dia:
        raise ValueError("sem diários: não há histórico para prever")
    base = date.fromisoformat(max(por_dia))
    inicio = base - timedelta(days=janela - 1)
    ativos = [n for k, n in por_dia.items() if date.fromisoformat(k) >= inicio and n > 0]
    if not ativos:
        raise ValueError("nenhum dia ativo na janela")
    return {
        "base": base,
        "dias_ativos": len(ativos),
        "fracao": len(ativos) / janela,
        "p50": _quantil(ativos, 0.5),
        "p15": max(_quantil(ativos, 0.15), 1.0),
    }


def peso(t: dict) -> int:
    return PESO.get(str(t.get("tamanho", "")).upper(), PESO_SEM_TAMANHO)


def _ondas(t: dict, por_id: dict, memo: dict) -> int:
    """Profundidade da cadeia de dependências ainda abertas (cada onda espera a revisão da anterior)."""
    if t["id"] in memo:
        return memo[t["id"]]
    memo[t["id"]] = 1  # corta ciclo
    deps = [por_id[d] for d in t.get("depende_de") or [] if d in por_id and por_id[d]["status"] not in ("concluído", "cancelado")]
    memo[t["id"]] = 1 + max((_ondas(d, por_id, memo) for d in deps), default=0)
    return memo[t["id"]]


def _corridos(itens: float, por_dia: float, ondas: int, fracao: float) -> int:
    """Dias corridos = max(itens ÷ throughput, ondas em sequência) dias ativos ÷ fração de dias ativos."""
    if itens <= 0:
        return 0
    return math.ceil(max(itens / por_dia, ondas) / fracao)


def prever(projeto: dict, dias: list[dict]) -> dict:
    """Previsão por fase e geral. Executáveis andam em ordem de prioridade (acumulado); aguardando ficam sem
    data absoluta e recebem só a duração depois da liberação."""
    tp = throughput(dias)
    ts = sorted(
        [t for t in projeto.get("tarefas", []) if t.get("fase") != "F0" and t["status"] not in ("concluído", "cancelado")],
        key=lambda t: int(t["prioridade"]),
    )
    por_id = {t["id"]: t for t in projeto.get("tarefas", [])}
    memo: dict = {}
    fases: dict[str, dict] = {}
    acum, ondas_max = 0, 0
    for t in ts:
        f = fases.setdefault(t["fase"], {"exec": 0, "itens": 0, "aguardando": 0, "itens_ag": 0, "ondas_ag": 0, "g": 0})
        f["g"] += str(t.get("tamanho", "")).upper() == "G"  # coluna "G a refinar"
        if t["status"] in EXECUTAVEIS:
            acum += peso(t)
            ondas_max = max(ondas_max, _ondas(t, por_id, memo))
            f["exec"] += 1
            f["itens"] += peso(t)
            f["otimista"] = _corridos(acum, tp["p50"], 1, tp["fracao"])
            f["realista"] = _corridos(acum, tp["p15"], ondas_max, tp["fracao"])
        else:
            f["aguardando"] += 1
            f["itens_ag"] += peso(t)
            f["ondas_ag"] = max(f["ondas_ag"], _ondas(t, por_id, memo))
    for f in fases.values():
        if f["aguardando"]:
            f["apos_otimista"] = _corridos(f["itens_ag"], tp["p50"], 1, tp["fracao"])
            f["apos_realista"] = _corridos(f["itens_ag"], tp["p15"], f["ondas_ag"], tp["fracao"])
    itens_ag = sum(f["itens_ag"] for f in fases.values())
    tarefas_exec = sum(f["exec"] for f in fases.values())
    tarefas_ag = sum(f["aguardando"] for f in fases.values())
    ondas_ag = max((f["ondas_ag"] for f in fases.values()), default=0)
    geral = {
        "tarefas": tarefas_exec,
        "tarefas_ag": tarefas_ag,
        "itens": acum,
        "otimista": _corridos(acum, tp["p50"], 1, tp["fracao"]),
        "realista": _corridos(acum, tp["p15"], ondas_max, tp["fracao"]),
        "itens_ag": itens_ag,
        "tudo_otimista": _corridos(acum + itens_ag, tp["p50"], 1, tp["fracao"]),
        "tudo_realista": _corridos(acum + itens_ag, tp["p15"], max(ondas_max, ondas_ag), tp["fracao"]),
    }
    return {"throughput": tp, "fases": fases, "geral": geral}


def _data(base: date, dias: int) -> str:
    return (base + timedelta(days=dias)).strftime("%d/%m/%Y")


def _quantidade(n: int, singular: str, plural: str) -> str:
    return f"{n} {singular if n == 1 else plural}"


def _num(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def _faixa(a: int, b: int) -> str:
    return f"{a} dias" if a == b else f"{a} a {b} dias"


def secao_markdown(prev: dict, nomes: dict) -> list[str]:
    """Linhas Markdown da seção de previsão para o ROADMAP."""
    tp, g = prev["throughput"], prev["geral"]
    b = tp["base"]
    out = [
        "",
        f"## Previsão de conclusão (base {b.strftime('%d/%m/%Y')})",
        "",
        f"Método: [estimativas](gestao/estimativas.md) (VTX-030), calculado por `scripts/previsao_backlog.py`. "
        f"Janela de {JANELA_DIAS} dias: {tp['dias_ativos']} dias ativos ({round(100 * tp['fracao'])}%), "
        f"throughput por dia ativo P50 {_num(tp['p50'])} e P15 {_num(tp['p15'])} tarefas. "
        "As contagens distinguem tarefas distintas de unidades estimadas de esforço: P/M valem 1 unidade e G vale 2 (será quebrada antes de executar). "
        "O throughput histórico conta tarefas concluídas; a previsão aproxima G como duas tarefas equivalentes até sua decomposição. "
        "Otimista usa o P50; realista usa o P15 e a cadeia de dependências (uma onda de revisão por dia ativo). "
        "Tarefas aguardando (A2, Samuel, dependência externa ou condição de demanda real) não têm data: "
        "a coluna mostra a duração depois da liberação.",
        "",
        "| Fase | Executáveis (tarefas; unidades) | Otimista | Realista | Aguardando (tarefas; unidades) | Após liberação | G a refinar |",
        "|---|---|---|---|---|---|---|",
    ]
    ordem = [k for k in nomes if k in prev["fases"]] + [k for k in prev["fases"] if k not in nomes]
    for fid in ordem:
        f = prev["fases"][fid]
        ot = _data(b, f["otimista"]) if f["exec"] else "—"
        re_ = _data(b, f["realista"]) if f["exec"] else "—"
        ag = f"{f['aguardando']} ({f['itens_ag']})" if f["aguardando"] else "—"
        apos = _faixa(f["apos_otimista"], f["apos_realista"]) if f["aguardando"] else "—"
        out.append(f"| {fid} — {nomes.get(fid, fid)} | {f['exec']} ({f['itens']}) | {ot} | {re_} | {ag} | {apos} | {f['g'] or '—'} |")
    out += [
        "",
        f"- **Geral, só executáveis ({_quantidade(g['tarefas'], 'tarefa', 'tarefas')}; {_quantidade(g['itens'], 'unidade de esforço', 'unidades de esforço')}):** otimista {_data(b, g['otimista'])}, realista {_data(b, g['realista'])}.",
        f"- **Backlog inteiro ({_quantidade(g['tarefas'] + g['tarefas_ag'], 'tarefa', 'tarefas')}; {_quantidade(g['itens'] + g['itens_ag'], 'unidade de esforço', 'unidades de esforço')}), se todas as liberações viessem na data-base:** "
        f"otimista {_data(b, g['tudo_otimista'])}, realista {_data(b, g['tudo_realista'])}. "
        "Cada semana de espera por liberação empurra essas datas.",
        "- Re-prever toda semana (escopo novo muda a data mesmo com throughput estável; estimativas §2.2).",
    ]
    return out


if __name__ == "__main__":
    proj, ds = carregar(sys.argv[1] if len(sys.argv) > 1 else "backlog")
    print("\n".join(secao_markdown(prever(proj, ds), {f["id"]: f["nome"] for f in proj.get("fases", [])})))
