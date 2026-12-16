#!/usr/bin/env python3
"""VTX-248: previsão de conclusão por fase (otimista e realista) a partir do throughput medido nos diários.

Método de knowledge/gestao/estimativas.md (VTX-030): throughput por dia com trabalho registrado, incluindo zeros, fração de dias ativos e faixa
otimista a P85, sem story points. O numerador conta cada tarefa concluída uma única vez; o denominador inclui todos os dias com trabalho registrado, mesmo sem conclusão. As contagens distinguem tarefas distintas de unidades estimadas de esforço: P/M valem 1 unidade e G vale 2 (será quebrada antes de executar). A previsão aproxima G como duas tarefas equivalentes até sua decomposição.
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
FASES_PILOTO = {"F11", "F13"}  # pilotos: acompanhamento (F11) e plataforma-projetos (F13); subtotal fora deles no resumo


def _quantil(valores: list[float], q: float) -> float:
    """Quantil com interpolação linear (q em [0, 1])."""
    v = sorted(valores)
    if not v:
        return 0.0
    pos = (len(v) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def throughput(dias: list[dict], janela: int = JANELA_DIAS) -> dict:
    """Mede conclusões por dia com trabalho registrado, incluindo dias ativos sem conclusão."""
    vistos: set[str] = set()
    por_dia: dict[str, int] = {}
    dias_com_trabalho: set[str] = set()
    for d in sorted(dias, key=lambda x: x["data"]):
        data = d["data"]
        n = 0
        por_dia[data] = 0
        for t in d["tarefas"]:
            status = str(t.get("status", "")).strip().lower()
            if status in {"em andamento", "concluído"}:
                dias_com_trabalho.add(data)
            tid = t.get("id")
            if status == "concluído" and tid and tid not in vistos:
                vistos.add(tid)
                n += 1
        por_dia[data] = n
    if not por_dia:
        raise ValueError("sem diários: não há histórico para prever")
    base = date.fromisoformat(max(por_dia))
    inicio = base - timedelta(days=janela - 1)
    ativos = [
        por_dia[data]
        for data in sorted(dias_com_trabalho)
        if date.fromisoformat(data) >= inicio
    ]
    if not ativos:
        raise ValueError("nenhum dia com trabalho registrado na janela")
    p50 = _quantil(ativos, 0.5)
    if p50 <= 0:
        raise ValueError("throughput P50 zero: não há conclusões suficientes em dias ativos para prever")
    return {
        "base": base,
        "dias_ativos": len(ativos),
        "fracao": len(ativos) / janela,
        "p50": p50,
        "p15": _quantil(ativos, 0.15),
    }


def peso(t: dict) -> int:
    return PESO.get(str(t.get("tamanho", "")).upper(), PESO_SEM_TAMANHO)


def _ondas(t: dict, por_id: dict, memo: dict, pilha: list[str] | None = None) -> int:
    """Profundidade da cadeia aberta; ciclos são erro explícito com a sequência de tarefas."""
    if pilha is None:
        pilha = []
    tid = t["id"]
    if tid in pilha:
        inicio = pilha.index(tid)
        ciclo = [*pilha[inicio:], tid]
        raise ValueError(f"ciclo em depende_de: {' -> '.join(ciclo)}")
    if tid in memo:
        return memo[tid]
    pilha.append(tid)
    try:
        deps = [
            por_id[d]
            for d in t.get("depende_de") or []
            if d in por_id and por_id[d]["status"] not in ("concluído", "cancelado")
        ]
        profundidade = 1 + max((_ondas(dep, por_id, memo, pilha) for dep in deps), default=0)
    finally:
        pilha.pop()
    memo[tid] = profundidade
    return profundidade


def _corridos(itens: float, por_dia: float, ondas: int, fracao: float) -> int:
    """Dias corridos = max(itens ÷ throughput, ondas em sequência) dias ativos ÷ fração de dias ativos."""
    if itens <= 0:
        return 0
    if por_dia <= 0:
        raise ValueError("throughput zero: previsão indisponível sem conclusões em dias ativos")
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
    fora_tarefas, fora_itens, fora_ondas = 0, 0, 0
    for t in ts:
        f = fases.setdefault(t["fase"], {"exec": 0, "itens": 0, "aguardando": 0, "itens_ag": 0, "ondas_ag": 0, "g": 0})
        f["g"] += str(t.get("tamanho", "")).upper() == "G"  # coluna "G a refinar"
        if t["status"] in EXECUTAVEIS:
            acum += peso(t)
            ondas_max = max(ondas_max, _ondas(t, por_id, memo))
            if t["fase"] not in FASES_PILOTO:
                fora_tarefas += 1
                fora_itens += peso(t)
                fora_ondas = max(fora_ondas, _ondas(t, por_id, memo))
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
        "tarefas_fora_pilotos": fora_tarefas,
        "itens_fora_pilotos": fora_itens,
        "otimista_fora_pilotos": _corridos(fora_itens, tp["p50"], 1, tp["fracao"]),
        "realista_fora_pilotos": _corridos(fora_itens, tp["p15"], fora_ondas, tp["fracao"]),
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
        "Dia ativo é o diário com ao menos uma tarefa em andamento ou concluída; dias ativos sem nova conclusão entram com throughput zero. "
        "Cada tarefa concluída conta uma única vez, na primeira data; a previsão aproxima G como duas tarefas equivalentes até sua decomposição. "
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
        f"- **Fora dos pilotos (F11/F13), só executáveis ({_quantidade(g['tarefas_fora_pilotos'], 'tarefa', 'tarefas')}; {_quantidade(g['itens_fora_pilotos'], 'unidade de esforço', 'unidades de esforço')}):** otimista {_data(b, g['otimista_fora_pilotos'])}, realista {_data(b, g['realista_fora_pilotos'])}. Os pilotos seguem nas linhas por fase e no geral acima.",
        f"- **Backlog inteiro ({_quantidade(g['tarefas'] + g['tarefas_ag'], 'tarefa', 'tarefas')}; {_quantidade(g['itens'] + g['itens_ag'], 'unidade de esforço', 'unidades de esforço')}), se todas as liberações viessem na data-base:** "
        f"otimista {_data(b, g['tudo_otimista'])}, realista {_data(b, g['tudo_realista'])}. "
        "Cada semana de espera por liberação empurra essas datas.",
        "- Re-prever toda semana (escopo novo muda a data mesmo com throughput estável; estimativas §2.2).",
    ]
    return out


if __name__ == "__main__":
    proj, ds = carregar(sys.argv[1] if len(sys.argv) > 1 else "backlog")
    print("\n".join(secao_markdown(prever(proj, ds), {f["id"]: f["nome"] for f in proj.get("fases", [])})))
