#!/usr/bin/env python3
"""Valida o backlog (schema, entregável das concluídas) e o INDEX da base de conhecimento.

Uso: python scripts/validar_backlog.py [dir_backlog]
Sai com código 1 e uma linha por erro se houver problema.
"""
from __future__ import annotations

import datetime
import glob
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backlog_lib import CHAVES_APROVACAO, STATUS_VALIDOS, carregar, ler_yaml

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RE_ID = re.compile(r"^VTX-\d{3}$")
CHAVES_MESTRE = {"id", "titulo", "fase", "area", "prioridade", "status"}
CHAVES_DIA = {"id", "titulo", "area", "status"}
# Evidência A2: link, PR (#n com n ≥ 1) ou caminho que exista em raiz; nunca "sim/ok".
RE_EVIDENCIA_LINK = re.compile(r"^https?://\S+$")
RE_EVIDENCIA_PR = re.compile(r"^#[1-9]\d*$")
RE_EVIDENCIA_CAMINHO = re.compile(r"^[\w.-]+(/[\w.#-]+)+$")
# Credencial embutida em link (usuario:senha@host) nunca é evidência publicável.
RE_EVIDENCIA_CREDENCIAL = re.compile(r"^https?://[^/\s@]+@")
EXTENSOES_CAMINHO = {".md", ".mdc", ".py", ".yml", ".yaml", ".sh", ".json", ".html", ".css"}


def _caminhos_entregavel(texto: str) -> list[str]:
    if not texto or not str(texto).strip():
        return []
    partes = [p.strip() for p in str(texto).replace(" e ", " + ").split("+")]
    caminhos = []
    for parte in partes:
        if not parte:
            continue
        token = parte.split()[0].rstrip(",")
        if token.startswith("`") and token.endswith("`"):
            token = token[1:-1]
        if "/" in token or os.path.splitext(token)[1] in EXTENSOES_CAMINHO:
            caminhos.append(token)
    return caminhos


def _docs_knowledge(raiz: str) -> list[str]:
    base = os.path.join(raiz, "knowledge")
    docs = []
    for caminho in glob.glob(os.path.join(base, "**", "*.md"), recursive=True):
        rel = os.path.relpath(caminho, base).replace("\\", "/")
        if rel in {"INDEX.md", "ROADMAP.md"}:
            continue
        # Modelos internos já cobertos pelo README da pasta no INDEX.
        if rel.startswith("templates/memoria-projeto/") and not rel.endswith("README.md"):
            continue
        docs.append(rel)
    return sorted(docs)


def _data(valor) -> datetime.date | None:
    if isinstance(valor, datetime.datetime):
        return valor.date()
    if isinstance(valor, datetime.date):
        return valor
    try:
        return datetime.date.fromisoformat(str(valor))
    except ValueError:
        return None


def _evidencia_valida(evidencia: str, raiz: str) -> bool:
    """Aceita só link http(s), PR #n (n ≥ 1) ou caminho relativo de arquivo que exista em raiz."""
    if RE_EVIDENCIA_LINK.fullmatch(evidencia) or RE_EVIDENCIA_PR.fullmatch(evidencia):
        return True
    if not RE_EVIDENCIA_CAMINHO.fullmatch(evidencia):
        return False
    if any(parte in {".", ".."} for parte in evidencia.split("/")):
        return False
    candidato = os.path.realpath(os.path.join(raiz, evidencia))
    raiz_abs = os.path.realpath(raiz)
    if candidato != raiz_abs and not candidato.startswith(raiz_abs + os.sep):
        return False
    return os.path.isfile(candidato)


def _erros_aprovacao(tid: str, status: str, bloco, raiz: str) -> list[str]:
    """VTX-174: confere o bloco `aprovacao` consolidado e recusa concluída A2 sem evidência."""
    if not isinstance(bloco, dict):
        return [f"{tid}: aprovacao precisa ser um mapa ({', '.join(CHAVES_APROVACAO)})"]
    erros = [f"{tid}: aprovacao com chave desconhecida {k!r}" for k in sorted(set(bloco) - set(CHAVES_APROVACAO))]
    datas = {}
    for chave in ("pedido_em", "respondido_em"):
        if bloco.get(chave) in (None, ""):
            continue
        datas[chave] = _data(bloco[chave])
        if datas[chave] is None:
            erros.append(f"{tid}: aprovacao.{chave} {bloco[chave]!r} fora do formato AAAA-MM-DD")
    if "pedido_em" not in datas:
        erros.append(f"{tid}: aprovacao sem pedido_em (data do pedido ao Samuel)")
    pedido, resposta = datas.get("pedido_em"), datas.get("respondido_em")
    if pedido and resposta and resposta < pedido:
        erros.append(f"{tid}: aprovacao.respondido_em antes de pedido_em")
    evidencia = str(bloco.get("evidencia") or "").strip()
    if evidencia and not _evidencia_valida(evidencia, raiz):
        erros.append(f"{tid}: aprovacao.evidencia precisa ser link, PR (#n) ou caminho no repositório")
    # Mesmos padrões sensíveis do registro central (VTX-257): a evidência aponta
    # o registro, nunca carrega token, e-mail, documento ou credencial embutida.
    # O valor não é ecoado no erro para não republicar o dado recusado.
    if evidencia and (RE_EVIDENCIA_CREDENCIAL.search(evidencia)
                      or any(padrao.search(evidencia) for padrao in PADROES_SENSIVEIS_EVIDENCIA)):
        erros.append(f"{tid}: aprovacao.evidencia contém padrão de dado sensível ou credencial embutida; registre apenas link, PR ou caminho publicável")
    if status == "concluído" and ("respondido_em" not in datas or not evidencia):
        erros.append(f"{tid}: concluída A2 sem evidência (aprovacao.respondido_em e aprovacao.evidencia)")
    return erros


DIARIO_SEM_REPETIDOS_DESDE = "2026-12-12.yaml"


def ids_repetidos(tarefas) -> list[str]:
    """Ids que aparecem mais de uma vez na mesma lista (diário ou mestre), na ordem da 1ª repetição."""
    vistos, repetidos = set(), []
    for t in tarefas or []:
        tid = str((t or {}).get("id") or "")
        if tid in vistos and tid not in repetidos:
            repetidos.append(tid)
        vistos.add(tid)
    return repetidos


RE_ID_DECISAO_A2 = re.compile(r"^A2-\d{4}-\d{3}$")
ID_LEGADOS_A2 = {"A2-2026-12-12-segredos"}
CHAVES_DECISAO_A2 = {
    "id", "data_pedido", "pedido", "respondido_em", "resposta",
    "resultado", "evidencia", "tarefa_id", "pedido_em", "decisao",
}
RESULTADOS_DECISAO_A2 = {"aprovada", "reprovada"}
PADROES_SENSIVEIS_DECISAO = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(?:ghp_|gho_|ghu_|ghs_|ghr_|github_pat_|xox[baprs]-|sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16})"),
    re.compile(r"(?i)[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}"),
    re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"),
    re.compile(r"(?<!\d)(?:\+?55\s?)?(?:\(?\d{2}\)?\s?)?(?:9?\d{4})[-\s]?\d{4}(?!\d)"),
)
PADROES_SENSIVEIS_EVIDENCIA = PADROES_SENSIVEIS_DECISAO[:-1]


def _validar_decisoes_a2(raiz: str, dir_backlog: str, projeto: dict, dias: list[dict]) -> list[str]:
    """VTX-257: valida o registro central e as referências dos diários a decisões A2."""
    caminho = os.path.join(dir_backlog, "decisoes.yaml")
    vigente_padrao = datetime.date(2026, 12, 14)
    if not os.path.isfile(caminho):
        existe_aprovacao_nova = any(
            isinstance(t.get("aprovacao"), dict)
            and (_data(t["aprovacao"].get("respondido_em")) or datetime.date.min) >= vigente_padrao
            for t in projeto.get("tarefas", [])
        )
        tem_referencia_nova = any(
            (_data(d.get("data")) or datetime.date.min) >= vigente_padrao
            and any("decisoes_a2" in t or "aprovacao" in t for t in d.get("tarefas", []))
            for d in dias
        )
        return ["decisoes.yaml ausente: registre a decisão A2 antes de considerar a aprovação válida"] if (
            existe_aprovacao_nova or tem_referencia_nova
        ) else []

    try:
        with open(caminho, encoding="utf-8") as fh:
            registro = ler_yaml(fh) or {}
    except (OSError, yaml.YAMLError) as exc:
        return [f"decisoes.yaml: não foi possível ler o registro ({type(exc).__name__})"]
    if not isinstance(registro, dict):
        return ["decisoes.yaml: raiz precisa ser um mapa"]
    erros = [
        f"decisoes.yaml: chave desconhecida {k!r}"
        for k in sorted(set(registro) - {"vigente_desde", "decisoes"})
    ]
    vigente = _data(registro.get("vigente_desde"))
    if vigente is None:
        erros.append("decisoes.yaml: vigente_desde precisa estar no formato AAAA-MM-DD")
        vigente = vigente_padrao
    elif vigente != vigente_padrao:
        erros.append("decisoes.yaml: vigente_desde é fixo em 2026-12-14; não retroceda nem adie a regra")
    decisoes = registro.get("decisoes")
    if not isinstance(decisoes, list):
        erros.append("decisoes.yaml: decisoes precisa ser uma lista")
        decisoes = []

    tarefas = {str(t.get("id")): t for t in projeto.get("tarefas", [])}
    ids, por_id = set(), {}
    for n, decisao in enumerate(decisoes, 1):
        rotulo = f"decisoes.yaml decisão[{n}]"
        if not isinstance(decisao, dict):
            erros.append(f"{rotulo}: cada decisão precisa ser um mapa")
            continue
        for chave in sorted(set(decisao) - CHAVES_DECISAO_A2):
            erros.append(f"{rotulo}: chave desconhecida {chave!r}")
        did = str(decisao.get("id") or "")
        if did in ids:
            erros.append(f"decisoes.yaml: id duplicado {did}")
        ids.add(did)
        por_id[did] = decisao

        data_legada = _data(decisao.get("pedido_em"))
        if did in ID_LEGADOS_A2:
            respondido_legado = _data(decisao.get("respondido_em"))
            if not data_legada or data_legada >= vigente or not respondido_legado or respondido_legado >= vigente:
                erros.append(f"{rotulo}: registro legado precisa ter pedido e resposta anteriores à vigência")
            if not str(decisao.get("decisao") or "").strip():
                erros.append(f"{rotulo}: decisão legada sem resumo")
            for chave in ("evidencia", "decisao"):
                valor = str(decisao.get(chave) or "").strip()
                padroes = PADROES_SENSIVEIS_EVIDENCIA if chave == "evidencia" else PADROES_SENSIVEIS_DECISAO
                if any(padrao.search(valor) for padrao in padroes):
                    erros.append(f"{rotulo}: {chave} contém padrão de dado sensível")
            continue
        if "pedido_em" in decisao or "decisao" in decisao:
            erros.append(f"{rotulo}: formato legado não permitido para decisões novas")
        if not RE_ID_DECISAO_A2.fullmatch(did):
            erros.append(f"{rotulo}: ID novo deve seguir A2-AAAA-NNN")
        for chave in ("data_pedido", "pedido", "respondido_em", "resposta", "resultado", "evidencia"):
            if decisao.get(chave) in (None, ""):
                erros.append(f"{rotulo}: campo obrigatório ausente: {chave}")
        datas = {}
        for chave in ("data_pedido", "respondido_em"):
            if decisao.get(chave) in (None, ""):
                continue
            datas[chave] = _data(decisao[chave])
            if datas[chave] is None:
                erros.append(f"{rotulo}: {chave} fora do formato AAAA-MM-DD")
        pedido, resposta = datas.get("data_pedido"), datas.get("respondido_em")
        if pedido and pedido < vigente:
            erros.append(f"{rotulo}: decisão nova não pode ser retrodatada para antes da vigência")
        if pedido and resposta and resposta < pedido:
            erros.append(f"{rotulo}: respondido_em anterior a data_pedido")
        resultado = str(decisao.get("resultado") or "")
        if resultado and resultado not in RESULTADOS_DECISAO_A2:
            erros.append(f"{rotulo}: resultado deve ser aprovada ou reprovada")
        for chave in ("pedido", "resposta", "evidencia", "decisao"):
            valor = str(decisao.get(chave) or "").strip()
            padroes = PADROES_SENSIVEIS_EVIDENCIA if chave == "evidencia" else PADROES_SENSIVEIS_DECISAO
            if valor:
                for padrao in padroes:
                    if padrao.search(valor):
                        erros.append(f"{rotulo}: {chave} contém padrão de dado sensível; registre apenas resumo sanitizado")
                        break
        evidencia = str(decisao.get("evidencia") or "").strip()
        if evidencia and not _evidencia_valida(evidencia, raiz):
            erros.append(f"{rotulo}: evidencia precisa ser link, PR (#n) ou caminho existente no repositório")
        tarefa_id = str(decisao.get("tarefa_id") or "").strip()
        if tarefa_id and tarefa_id not in tarefas:
            erros.append(f"{rotulo}: tarefa_id {tarefa_id} não existe no backlog")

    referencias = {}
    for dia in dias:
        data = _data(dia.get("data"))
        if data is None or data < vigente:
            continue
        for tarefa in dia.get("tarefas", []):
            tid = str(tarefa.get("id") or "")
            refs = tarefa.get("decisoes_a2", [])
            if refs is None:
                refs = []
            if not isinstance(refs, list):
                erros.append(f"{dia['data']} {tid}: decisoes_a2 precisa ser uma lista de IDs")
                refs = []
            if len(refs) != len(set(str(x) for x in refs)):
                erros.append(f"{dia['data']} {tid}: ID repetido em decisoes_a2")
            for valor_ref in refs:
                referencia = str(valor_ref)
                if referencia not in ids:
                    erros.append(f"{dia['data']} {tid}: decisão A2 {referencia} não existe em decisoes.yaml")
                else:
                    decisao = por_id[referencia]
                    if decisao.get("tarefa_id") and str(decisao["tarefa_id"]) != tid:
                        erros.append(f"{dia['data']} {tid}: decisão {referencia} pertence à tarefa {decisao['tarefa_id']}")
                    referencias.setdefault(referencia, []).append((data, tid))

            tarefa_mestre = tarefas.get(tid, {})
            aprovacao = tarefa.get("aprovacao") or tarefa_mestre.get("aprovacao")
            respondido_em = _data(aprovacao.get("respondido_em")) if isinstance(aprovacao, dict) else None
            pedido_em = _data(aprovacao.get("pedido_em")) if isinstance(aprovacao, dict) else None
            if pedido_em and pedido_em >= vigente and not respondido_em:
                erros.append(f"{dia['data']} {tid}: aprovação A2 nova precisa de respondido_em válido")
            if respondido_em and respondido_em >= vigente and not refs:
                erros.append(f"{dia['data']} {tid}: decisão A2 respondida deve citar decisoes_a2")

    for tid, tarefa in tarefas.items():
        aprovacao = tarefa.get("aprovacao")
        if not isinstance(aprovacao, dict):
            continue
        respondido_em = _data(aprovacao.get("respondido_em"))
        pedido_em = _data(aprovacao.get("pedido_em"))
        if pedido_em and pedido_em >= vigente and not respondido_em:
            erros.append(f"{tid}: aprovação A2 nova precisa de respondido_em válido")
        if respondido_em and respondido_em >= vigente:
            correspondentes = [
                d for d in decisoes
                if isinstance(d, dict)
                and str(d.get("tarefa_id") or "") == tid
                and _data(d.get("respondido_em")) == respondido_em
                and RE_ID_DECISAO_A2.fullmatch(str(d.get("id") or ""))
            ]
            if not correspondentes:
                erros.append(f"{tid}: aprovação A2 respondida em {respondido_em} não tem decisão correspondente em decisoes.yaml")

    for did, decisao in por_id.items():
        if not RE_ID_DECISAO_A2.fullmatch(did):
            continue
        respondido = _data(decisao.get("respondido_em"))
        referencias_decisao = referencias.get(did, [])
        if respondido and not any(data >= respondido for data, _ in referencias_decisao):
            erros.append(f"decisoes.yaml {did}: algum diário deve citar o ID na data da resposta ou depois")
    return erros


def _erros_plano(rotulo, plano, status_efetivo=None):
    """Gantt adaptado (Samuel, 2026-12-19): previsto é faixa, nunca data seca.

    plano: {previsto: {inicio_min, inicio_max, fim_min, fim_max}, recurso,
    gatilho}. Tarefa aguardando gatilho não tem previsto inventado: só
    `gatilho` nomeado, sem janela. Recurso/frente é slug (alocação)."""
    if plano is None:
        return []
    if not isinstance(plano, dict) or set(plano) - {"previsto", "recurso", "gatilho"}:
        return [f"{rotulo}: plano precisa ser mapa com previsto/recurso/gatilho"]
    erros = []
    if plano.get("recurso") is not None and not re.fullmatch(
            r"[a-z0-9]+(?:[-_][a-z0-9]+)*", str(plano["recurso"])):
        erros.append(f"{rotulo}: plano.recurso slug obrigatório (frente/recurso alocado)")
    if plano.get("gatilho") is not None and not str(plano["gatilho"]).strip():
        erros.append(f"{rotulo}: plano.gatilho texto obrigatório")
    prev = plano.get("previsto")
    if prev is not None:
        if status_efetivo == "aguardando":
            erros.append(f"{rotulo}: aguardando gatilho não tem previsto; nomeie plano.gatilho sem janela")
        if not isinstance(prev, dict) or set(prev) != {"inicio_min", "inicio_max", "fim_min", "fim_max"}:
            erros.append(f"{rotulo}: plano.previsto exige inicio_min/inicio_max/fim_min/fim_max (faixa)")
        else:
            datas = {k: _data(v) for k, v in prev.items()}
            if any(v is None for v in datas.values()):
                erros.append(f"{rotulo}: plano.previsto com data inválida")
            elif not (datas["inicio_min"] <= datas["inicio_max"] <= datas["fim_max"]
                      and datas["inicio_min"] <= datas["fim_min"] <= datas["fim_max"]):
                erros.append(f"{rotulo}: plano.previsto janela incoerente (min<=max, início<=fim)")
    return erros


def _erros_fluxo(mestre, tarefas, dias_tarefas=()):
    """Fluxo planejado opcional (kanban/gráfico da plataforma, 2026-12-19).

    Sem `fluxo`, nada muda (legado usa `fase`). Com `fluxo.etapas`, cada etapa
    tem id slug único, nome, ordem inteira única e `depende_de` só para etapas
    existentes, sem ciclo; `etapa` de tarefa/diário precisa existir no fluxo.
    """
    fluxo = mestre.get("fluxo")
    if fluxo is None:
        return []
    if not isinstance(fluxo, dict) or set(fluxo) - {"etapas", "descricao"}:
        return ["projeto.yaml: fluxo precisa ser mapa com etapas (e descricao opcional)"]
    etapas = fluxo.get("etapas")
    if not isinstance(etapas, list) or not etapas:
        return ["projeto.yaml: fluxo.etapas precisa ser lista não vazia"]
    erros, ids, ordens = [], [], []
    for i, e in enumerate(etapas):
        if not isinstance(e, dict) or set(e) - {"id", "nome", "ordem", "depende_de", "descricao", "plano"}:
            erros.append(f"projeto.yaml: fluxo.etapas[{i}] com chave desconhecida")
            continue
        if not re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", str(e.get("id") or "")):
            erros.append(f"projeto.yaml: fluxo.etapas[{i}] id slug obrigatório")
        if not e.get("nome"):
            erros.append(f"projeto.yaml: fluxo.etapas[{i}] precisa de nome")
        if not isinstance(e.get("ordem"), int):
            erros.append(f"projeto.yaml: fluxo.etapas[{i}] ordem inteira obrigatória")
        ids.append(e.get("id"))
        ordens.append(e.get("ordem"))
    if len(ids) != len(set(ids)):
        erros.append("projeto.yaml: fluxo.etapas com id repetido")
    if len(ordens) != len(set(ordens)):
        erros.append("projeto.yaml: fluxo.etapas com ordem repetida")
    deps = {e.get("id"): list(e.get("depende_de") or []) for e in etapas if isinstance(e, dict)}
    for eid, ds in deps.items():
        for d in ds:
            if d not in deps:
                erros.append(f"projeto.yaml: fluxo etapa {eid} depende_de {d} inexistente")
            if d == eid:
                erros.append(f"projeto.yaml: fluxo etapa {eid} depende de si mesma")
    # ciclo simples via DFS
    visitando, pronto = set(), set()
    def dfs(n):
        if n in pronto:
            return False
        if n in visitando:
            return True
        visitando.add(n)
        ciclo = any(dfs(d) for d in deps.get(n, []) if d in deps)
        visitando.discard(n)
        pronto.add(n)
        return ciclo
    if any(dfs(n) for n in deps):
        erros.append("projeto.yaml: fluxo.etapas com ciclo em depende_de")
    for e in etapas:
        if isinstance(e, dict):
            erros += _erros_plano(f"fluxo etapa {e.get('id')}", e.get("plano"))
    validas = set(ids)
    for t in list(tarefas) + list(dias_tarefas):
        if isinstance(t, dict) and t.get("etapa") is not None and t["etapa"] not in validas:
            erros.append(f"{t.get('id')}: etapa {t['etapa']!r} não está em fluxo.etapas")
    return erros


def validar(raiz: str, dir_backlog: str) -> list[str]:
    erros = []
    mestre_path = os.path.join(dir_backlog, "projeto.yaml")
    with open(mestre_path, encoding="utf-8") as fh:
        try:
            mestre = ler_yaml(fh) or {}
        except yaml.YAMLError as exc:
            return [f"projeto.yaml: YAML inválido ou chave duplicada: {exc}"]
    if not mestre.get("projeto"):
        erros.append("projeto.yaml: falta a chave 'projeto'")
    fases = mestre.get("fases") or []
    ids_fase = {f.get("id") for f in fases}
    for i, fase in enumerate(fases):
        if not fase.get("id") or not fase.get("nome"):
            erros.append(f"projeto.yaml: fase[{i}] precisa de id e nome")

    tarefas = mestre.get("tarefas") or []
    ids = []
    for t in tarefas:
        tid = str(t.get("id") or "")
        ids.append(tid)
        falta = CHAVES_MESTRE - set(t)
        if falta:
            erros.append(f"{tid or '?'}: faltam campos {sorted(falta)}")
            continue
        if not RE_ID.match(tid):
            erros.append(f"{tid}: id fora do padrão VTX-000")
        if t.get("fase") not in ids_fase:
            erros.append(f"{tid}: fase {t.get('fase')!r} não está em fases")
        if "tamanho" in t and t["tamanho"] not in ("P", "M", "G"):
            erros.append(f"{tid}: tamanho {t['tamanho']!r} fora de P, M ou G (VTX-248)")
        try:
            int(t["prioridade"])
        except (TypeError, ValueError):
            erros.append(f"{tid}: prioridade não é inteiro")
        if t.get("status") not in STATUS_VALIDOS:
            erros.append(f"{tid}: status {t.get('status')!r} inválido")
        erros += _erros_plano(tid, t.get("plano"), t.get("status"))
        for dep in t.get("depende_de") or []:
            if dep not in {x.get("id") for x in tarefas}:
                erros.append(f"{tid}: depende_de {dep} não existe")
    for tid in ids_repetidos(tarefas):
        erros.append(f"projeto.yaml: {tid} repetida no mestre")

    erros += _erros_fluxo(mestre, tarefas)
    _etapas_validas = {e.get("id") for e in (mestre.get("fluxo") or {}).get("etapas", []) if isinstance(e, dict)} if isinstance(mestre.get("fluxo"), dict) else set()
    for caminho in sorted(glob.glob(os.path.join(dir_backlog, "[0-9]" * 4 + "-" + "[0-9]" * 2 + "-" + "[0-9]" * 2 + ".yaml"))):
        with open(caminho, encoding="utf-8") as fh:
            try:
                doc = ler_yaml(fh) or {}
            except yaml.YAMLError as exc:
                erros.append(f"{os.path.basename(caminho)}: YAML inválido ou chave duplicada: {exc}")
                continue
        if not doc.get("data"):
            erros.append(f"{os.path.basename(caminho)}: falta 'data'")
        for t in doc.get("tarefas") or []:
            tid = str(t.get("id") or os.path.basename(caminho))
            falta = CHAVES_DIA - set(t)
            if falta:
                erros.append(f"{os.path.basename(caminho)} {tid}: faltam campos públicos {sorted(falta)}")
            if t.get("status") not in STATUS_VALIDOS:
                erros.append(f"{os.path.basename(caminho)} {tid}: status {t.get('status')!r} inválido")
            if t.get("etapa") is not None and t["etapa"] not in _etapas_validas:
                erros.append(f"{os.path.basename(caminho)} {tid}: etapa {t['etapa']!r} não está em fluxo.etapas")
        # Regra vale a partir de 12/12/2026; diários anteriores registravam mudança de status como entrada nova.
        repetidos = ids_repetidos(doc.get("tarefas")) if os.path.basename(caminho) >= DIARIO_SEM_REPETIDOS_DESDE else []
        for tid in repetidos:
            erros.append(f"{os.path.basename(caminho)}: {tid} repetida no mesmo diário; atualize a entrada existente")

    try:
        projeto, dias = carregar(dir_backlog)
    except yaml.YAMLError as exc:
        erros.append(f"backlog: YAML inválido ou chave duplicada: {exc}")
        return erros
    for t in projeto.get("tarefas", []):
        if "aprovacao" in t:
            erros += _erros_aprovacao(str(t.get("id")), t.get("status"), t["aprovacao"], raiz)
    erros += _validar_decisoes_a2(raiz, dir_backlog, projeto, dias)
    for t in projeto.get("tarefas", []):
        if t.get("status") != "concluído":
            continue
        if t.get("fase") == "F0":
            continue
        caminhos = _caminhos_entregavel(t.get("entregavel") or "")
        if not caminhos:
            erros.append(f"{t['id']}: concluída sem entregável verificável")
            continue
        for rel in caminhos:
            if not os.path.exists(os.path.join(raiz, rel)):
                erros.append(f"{t['id']}: entregável ausente: {rel}")

    index = os.path.join(raiz, "knowledge", "INDEX.md")
    texto_index = ""
    if os.path.exists(index):
        with open(index, encoding="utf-8") as fh:
            texto_index = fh.read()
    for rel in _docs_knowledge(raiz):
        if rel not in texto_index:
            erros.append(f"knowledge/{rel} não aparece no INDEX.md")
    return erros


def main(argv=None) -> int:
    argv = list(argv or sys.argv[1:])
    dir_backlog = os.path.abspath(argv[0] if argv else os.path.join(RAIZ, "backlog"))
    erros = validar(RAIZ, dir_backlog)
    if erros:
        print("\n".join(erros))
        return 1
    print("Backlog e INDEX válidos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
