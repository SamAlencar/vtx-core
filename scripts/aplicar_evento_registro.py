#!/usr/bin/env python3
"""Aplica um evento JSON de atualização de registro (decisão de Samuel, 2026-12-19).

Produtor entrega um evento JSON pequeno e NÃO edita arquivo compartilhado
(backlog, diário, decisões, frequência, ROADMAP) direto. O orquestrador é o
único escritor: roda este script, que valida fail-closed contra o schema
versionado em ``registro/eventos/esquema.json`` e aplica de forma atômica e
idempotente, regenerando o ROADMAP pelo gerador existente.

Uso: python scripts/aplicar_evento_registro.py evento.json [--raiz .] [--dry-run]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import yaml

STATUS_VALIDOS = {"a fazer", "em andamento", "concluído", "aguardando", "cancelado"}
PAPEIS = {"produtor", "revisor", "orquestrador"}
CHAVES = {"versao", "idempotencia", "data", "tarefa", "autor", "status",
          "notas", "evidencia", "decisao", "aprovacao", "frequencia", "etapa", "plano"}
CHAVES_DECISAO = {"id", "data_pedido", "pedido", "respondido_em", "resposta", "resultado"}
CHAVES_APROVACAO = {"pedido_em", "respondido_em", "evidencia"}
PADRAO_IDEMPOTENCIA = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*\Z")
PADRAO_TAREFA = re.compile(r"^[A-Z]+-[0-9]+\Z")
PADRAO_DECISAO = re.compile(r"^A2-\d{4}-\d{3}\Z")
PADRAO_SENSIVEL = re.compile(
    r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"
    r"|\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"
    r"|(?i:\b(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]{12,})"
    r"|(?i:\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|token|secret|"
    r"segredo|password|passwd|senha|credencial)\s*[:=]\s*\S+)"
    r"|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    r"|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"
    r"|\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"
    r"|https?://[^/\s:@]+:[^/\s@]+@)"
)
CHAVES_FREQUENCIA = {"versao", "id", "data", "tarefa", "projeto", "papel",
                     "origem", "pr", "resultado", "fonte", "arquivos",
                     "lacunas", "sucesso_fluxo"}
QUERY_SENSIVEL = {"token", "access_token", "api_key", "apikey", "secret",
                  "password", "passwd", "auth", "authorization", "key"}
TETO_EVENTO_BYTES = 256 * 1024


class EventoInvalido(Exception):
    pass


def _data(valor, campo):
    if not isinstance(valor, str) or not re.match(
            r"^[0-9]{4}-[0-9]{2}-[0-9]{2}\Z", valor):
        raise EventoInvalido(f"{campo}: data AAAA-MM-DD obrigatória")
    try:
        return dt.date.fromisoformat(valor)
    except ValueError:
        raise EventoInvalido(f"{campo}: data fora do calendário") from None


def _texto(valor, campo, minimo=1, maximo=4000):
    if not isinstance(valor, str) or len(valor.strip()) < minimo:
        raise EventoInvalido(f"{campo}: texto obrigatório")
    if len(valor) > maximo:
        raise EventoInvalido(f"{campo}: texto acima do teto de {maximo}")
    for caractere in valor:
        if caractere == "\n":
            continue
        if unicodedata.category(caractere) in {
                "Cc", "Cf", "Co", "Cn", "Cs", "Zl", "Zp"}:
            raise EventoInvalido(f"{campo}: controle/invisível recusado")
    if PADRAO_SENSIVEL.search(valor):
        raise EventoInvalido(f"{campo}: padrão sensível recusado")
    return valor.strip()


def _varrer_sensivel(valor, campo):
    """Recusa padrão sensível em qualquer texto aninhado (frequência)."""
    if isinstance(valor, str):
        _texto(valor, campo, minimo=0)
    elif isinstance(valor, dict):
        for chave, item in valor.items():
            _varrer_sensivel(chave, campo)
            _varrer_sensivel(item, campo)
    elif isinstance(valor, list):
        for item in valor:
            _varrer_sensivel(item, campo)


def _validar_evidencia(evidencia, raiz):
    if re.match(r"^#[0-9]+\Z", evidencia):
        return
    if evidencia.startswith(("http://", "https://")):
        partes = urlsplit(evidencia)
        if (not partes.netloc or partes.username or partes.password
                or any(c.isspace() for c in evidencia)):
            raise EventoInvalido("evidencia: URL sem credencial embutida")
        chaves = {k.lower() for k, _ in parse_qsl(partes.query)}
        if chaves & QUERY_SENSIVEL:
            raise EventoInvalido("evidencia: URL com parâmetro sensível")
        return
    caminho = Path(evidencia)
    if (caminho.is_absolute() or evidencia.startswith("~")
            or "\\" in evidencia or "//" in evidencia
            or any(parte in {"", ".", ".."} for parte in evidencia.split("/"))):
        raise EventoInvalido("evidencia: caminho relativo canônico na raiz")
    atual = raiz
    for parte in caminho.parts:
        atual = atual / parte
        if atual.is_symlink():
            raise EventoInvalido("evidencia: caminho por link simbólico")
    if not atual.is_file() or raiz.resolve() not in atual.resolve().parents:
        raise EventoInvalido("evidencia deve ser link http(s), PR #n ou caminho existente")


def validar(evento, raiz: Path) -> dict:
    """Validação fail-closed; qualquer desvio recusa sem escrever nada."""
    if not isinstance(evento, dict):
        raise EventoInvalido("evento deve ser um objeto JSON")
    desconhecidas = set(evento) - CHAVES
    if desconhecidas:
        raise EventoInvalido(f"chaves desconhecidas: {sorted(desconhecidas)}")
    if type(evento.get("versao")) is not int or evento.get("versao") != 1:
        raise EventoInvalido("versao deve ser o inteiro 1")
    chave = evento.get("idempotencia", "")
    if not isinstance(chave, str) or not PADRAO_IDEMPOTENCIA.match(chave) or len(chave) > 128:
        raise EventoInvalido("idempotencia: slug obrigatório (até 128)")
    data = _data(evento.get("data"), "data")
    if data > dt.date.today() + dt.timedelta(days=1):
        raise EventoInvalido("data no futuro")
    tarefa = evento.get("tarefa", "")
    if not isinstance(tarefa, str) or not PADRAO_TAREFA.match(tarefa):
        raise EventoInvalido("tarefa: id no formato PREFIXO-NNN obrigatório")
    autor = evento.get("autor")
    if not isinstance(autor, dict) or set(autor) - {"papel", "nome"}:
        raise EventoInvalido("autor: objeto com papel e nome")
    if not isinstance(autor.get("papel"), str) or autor.get("papel") not in PAPEIS:
        raise EventoInvalido(f"autor.papel deve ser um de {sorted(PAPEIS)}")
    _texto(autor.get("nome"), "autor.nome", maximo=80)

    status = evento.get("status")
    if status is not None and (not isinstance(status, str)
                               or status not in STATUS_VALIDOS):
        raise EventoInvalido("status inválido")
    notas = evento.get("notas")
    if notas is not None:
        _texto(notas, "notas")
    if status in {"aguardando", "cancelado"} and not notas:
        raise EventoInvalido(f"status {status} exige notas com o motivo")
    evidencia = evento.get("evidencia")
    if status == "concluído":
        _texto(evidencia, "evidencia (conclusão sem evidência recusada)")
    if evidencia is not None:
        _validar_evidencia(_texto(evidencia, "evidencia", maximo=512), raiz)

    decisao = evento.get("decisao")
    if decisao is not None:
        if not isinstance(decisao, dict) or set(decisao) != CHAVES_DECISAO:
            raise EventoInvalido(f"decisao: chaves exatas {sorted(CHAVES_DECISAO)}")
        if not isinstance(decisao["id"], str) or not PADRAO_DECISAO.match(decisao["id"]):
            raise EventoInvalido("decisao.id no formato A2-AAAA-NNN")
        pedido = _data(decisao["data_pedido"], "decisao.data_pedido")
        resposta = _data(decisao["respondido_em"], "decisao.respondido_em")
        if resposta < pedido or resposta > data + dt.timedelta(days=1):
            raise EventoInvalido("decisao.respondido_em fora da janela do evento")
        _texto(decisao["pedido"], "decisao.pedido")
        _texto(decisao["resposta"], "decisao.resposta")
        if decisao["resultado"] not in {"aprovada", "reprovada"}:
            raise EventoInvalido("decisao.resultado: aprovada ou reprovada")
        if not evidencia:
            raise EventoInvalido("decisao exige evidencia no evento")

    aprovacao = evento.get("aprovacao")
    if aprovacao is not None:
        if not isinstance(aprovacao, dict) or set(aprovacao) - CHAVES_APROVACAO:
            raise EventoInvalido(f"aprovacao: chaves até {sorted(CHAVES_APROVACAO)}")
        pedido_ap = _data(aprovacao.get("pedido_em"), "aprovacao.pedido_em")
        if "respondido_em" in aprovacao:
            resposta_ap = _data(aprovacao["respondido_em"],
                                 "aprovacao.respondido_em")
            if resposta_ap < pedido_ap:
                raise EventoInvalido("aprovacao.respondido_em antes do pedido")
        if aprovacao.get("evidencia") is not None:
            _texto(aprovacao["evidencia"], "aprovacao.evidencia", maximo=512)
        if status == "concluído" and not (
                aprovacao.get("respondido_em") and aprovacao.get("evidencia")):
            raise EventoInvalido("conclusão A2 exige aprovacao.respondido_em e evidencia")

    frequencia = evento.get("frequencia")
    if frequencia is not None:
        if (not isinstance(frequencia, dict)
                or type(frequencia.get("versao")) is not int
                or frequencia.get("versao") != 1):
            raise EventoInvalido("frequencia: objeto do esquema de frequência, versao 1")
        if set(frequencia) - CHAVES_FREQUENCIA:
            raise EventoInvalido("frequencia: chave fora do esquema de frequência")
        if frequencia.get("tarefa") != tarefa:
            raise EventoInvalido("frequencia.tarefa diverge da tarefa do evento")
        if (not isinstance(frequencia.get("id"), str)
                or not PADRAO_IDEMPOTENCIA.match(frequencia["id"])
                or len(frequencia["id"]) > 128):
            raise EventoInvalido("frequencia.id: slug obrigatório (até 128)")
        _varrer_sensivel(frequencia, "frequencia")

    plano_ev = evento.get("plano")
    if plano_ev is not None:
        # Gantt adaptado: plano (previsto/alocação) é do orquestrador.
        if autor.get("papel") != "orquestrador":
            raise EventoInvalido("plano: só o orquestrador define previsto/alocação")
        if not isinstance(plano_ev, dict) or set(plano_ev) - {"previsto", "recurso", "gatilho"} or not plano_ev:
            raise EventoInvalido("plano: objeto com previsto/recurso/gatilho")
        if plano_ev.get("recurso") is not None and (
                not isinstance(plano_ev["recurso"], str) or not re.match(
                    r"^[a-z0-9]+(?:[-_][a-z0-9]+)*\Z", plano_ev["recurso"])):
            raise EventoInvalido("plano.recurso: slug da frente/recurso alocado")
        if plano_ev.get("gatilho") is not None:
            _texto(plano_ev["gatilho"], "plano.gatilho")
        prev = plano_ev.get("previsto")
        if prev is not None and plano_ev.get("gatilho") is not None:
            raise EventoInvalido("plano: previsto e gatilho são excludentes")
        if prev is not None:
            if status == "aguardando":
                raise EventoInvalido("aguardando gatilho não tem previsto inventado")
            if not isinstance(prev, dict) or set(prev) != {"inicio_min", "inicio_max", "fim_min", "fim_max"}:
                raise EventoInvalido("plano.previsto: faixa inicio_min/inicio_max/fim_min/fim_max")
            d = {k: _data(v, f"plano.previsto.{k}") for k, v in prev.items()}
            if not (d["inicio_min"] <= d["inicio_max"] <= d["fim_max"]
                    and d["inicio_min"] <= d["fim_min"] <= d["fim_max"]):
                raise EventoInvalido("plano.previsto: janela incoerente")
    etapa = evento.get("etapa")
    if etapa is not None and (not isinstance(etapa, str) or not re.match(
            r"^[a-z0-9]+(?:[-_][a-z0-9]+)*\Z", etapa)):
        raise EventoInvalido("etapa: id slug do fluxo planejado obrigatório")
    if status is None and decisao is None and frequencia is None and etapa is None and plano_ev is None:
        raise EventoInvalido("evento vazio: informe status, decisao, frequencia, etapa ou plano")
    return evento


def _hash(evento) -> str:
    bruto = json.dumps(evento, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(bruto).hexdigest()


def _ler_yaml(caminho: Path):
    with caminho.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def planejar(evento, raiz: Path) -> dict[Path, str]:
    """Calcula o novo conteúdo de cada arquivo, sem escrever (base do dry-run)."""
    mestre_path = raiz / "backlog" / "projeto.yaml"
    if not mestre_path.is_file():
        raise EventoInvalido("backlog/projeto.yaml não encontrado na raiz")
    mestre = _ler_yaml(mestre_path)
    tarefas = {t.get("id"): t for t in mestre.get("tarefas", [])}
    tarefa = tarefas.get(evento["tarefa"])
    if tarefa is None:
        raise EventoInvalido(f"tarefa inexistente no mestre: {evento['tarefa']}")

    ledger_path = raiz / "registro" / "eventos" / "aplicados.jsonl"
    hash_evento = _hash(evento)
    if ledger_path.is_file():
        for linha in ledger_path.read_text(encoding="utf-8").splitlines():
            if not linha.strip():
                continue
            registro = json.loads(linha)
            if registro.get("idempotencia") == evento["idempotencia"]:
                if registro.get("hash") == hash_evento:
                    return {}  # repetido idêntico: no-op idempotente
                raise EventoInvalido("idempotencia reutilizada com conteúdo diferente")

    plano: dict[Path, str] = {}
    if evento.get("plano") is not None:
        if evento["plano"].get("previsto") is not None and tarefa.get("status") == "aguardando":
            raise EventoInvalido("tarefa aguardando gatilho: previsto recusado, nomeie o gatilho")
        atual = dict(tarefa.get("plano") or {})
        atual.update(evento["plano"])
        tarefa["plano"] = atual
        plano[mestre_path] = yaml.safe_dump(mestre, allow_unicode=True, sort_keys=False, width=100)

    # Diário do dia: cria ou atualiza a entrada da tarefa (uma por diário).
    if evento.get("etapa") is not None:
        etapas = {e.get("id") for e in (mestre.get("fluxo") or {}).get("etapas", []) if isinstance(e, dict)}
        if evento["etapa"] not in etapas:
            raise EventoInvalido(f"etapa inexistente no fluxo planejado: {evento['etapa']}")
    if evento.get("status") is not None or evento.get("decisao") is not None or evento.get("etapa") is not None:
        diario_path = raiz / "backlog" / f"{evento['data']}.yaml"
        diario = _ler_yaml(diario_path) if diario_path.is_file() else {
            "data": evento["data"], "tarefas": []}
        entradas = diario.setdefault("tarefas", [])
        entrada = next((e for e in entradas if e.get("id") == evento["tarefa"]), None)
        if entrada is None:
            entrada = {"id": evento["tarefa"], "titulo": tarefa.get("titulo", ""),
                       "area": tarefa.get("area", "")}
            entradas.append(entrada)
        entrada.setdefault("status", tarefa.get("status", "a fazer"))
        if evento.get("status") is not None:
            entrada["status"] = evento["status"]
        if evento.get("etapa") is not None:
            entrada["etapa"] = evento["etapa"]
        entrada["responsavel"] = evento["autor"]["nome"]
        if evento.get("notas"):
            entrada["notas"] = evento["notas"]
        if evento.get("evidencia"):
            entrada["evidencia"] = evento["evidencia"]
        if evento.get("aprovacao"):
            entrada["aprovacao"] = evento["aprovacao"]
        if evento.get("decisao"):
            citadas = entrada.setdefault("decisoes_a2", [])
            if evento["decisao"]["id"] not in citadas:
                citadas.append(evento["decisao"]["id"])
        plano[diario_path] = yaml.safe_dump(
            diario, allow_unicode=True, sort_keys=False, width=100)

    # Decisão A2: anexa ao registro central se o id for novo.
    if evento.get("decisao"):
        decisoes_path = raiz / "backlog" / "decisoes.yaml"
        atuais = _ler_yaml(decisoes_path) if decisoes_path.is_file() else {
            "vigente_desde": evento["data"], "decisoes": []}
        lista = atuais.setdefault("decisoes", [])
        nova = {**evento["decisao"], "tarefa_id": evento["tarefa"],
                "evidencia": evento["evidencia"]}
        existente = next((d for d in lista if d.get("id") == nova["id"]), None)
        if existente is None:
            lista.append(nova)
            plano[decisoes_path] = yaml.safe_dump(
                atuais, allow_unicode=True, sort_keys=False, width=100)
        elif existente != nova:
            raise EventoInvalido(f"decisão {nova['id']} já existe com conteúdo diferente")

    # Frequência/reuso: uma linha JSONL no mês do evento, id único.
    if evento.get("frequencia"):
        freq = evento["frequencia"]
        freq_path = (raiz / "registro" / "frequencia-acesso"
                     / f"{evento['data'][:7]}.jsonl")
        conteudo = freq_path.read_text(encoding="utf-8") if freq_path.is_file() else ""
        ids = {json.loads(linha).get("id") for linha in conteudo.splitlines()
               if linha.strip()}
        if freq["id"] not in ids:
            linha = json.dumps(freq, ensure_ascii=False, sort_keys=True)
            plano[freq_path] = conteudo + linha + "\n"

    # Ledger de idempotência entra no mesmo plano atômico.
    conteudo_ledger = (ledger_path.read_text(encoding="utf-8")
                       if ledger_path.is_file() else "")
    registro = {"idempotencia": evento["idempotencia"], "hash": hash_evento,
                "data": evento["data"], "tarefa": evento["tarefa"]}
    plano[ledger_path] = conteudo_ledger + json.dumps(
        registro, ensure_ascii=False, sort_keys=True) + "\n"
    return plano


def aplicar(plano: dict[Path, str], raiz: Path) -> None:
    """Escreve tudo ou nada; regenera ROADMAP e valida, com rollback em falha."""
    originais = {p: (p.read_text(encoding="utf-8") if p.is_file() else None)
                 for p in plano}
    roadmap = raiz / "knowledge" / "ROADMAP.md"
    if roadmap.is_file():
        originais.setdefault(roadmap, roadmap.read_text(encoding="utf-8"))
    try:
        for caminho, conteudo in plano.items():
            caminho.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                    "w", encoding="utf-8", dir=caminho.parent, delete=False) as tmp:
                tmp.write(conteudo)
                temporario = tmp.name
            os.replace(temporario, caminho)
        for script in ("gerar_roadmap.py", "validar_backlog.py"):
            alvo = raiz / "scripts" / script
            if alvo.is_file() and script == "gerar_roadmap.py" and not roadmap.is_file():
                continue
            if alvo.is_file():
                resultado = subprocess.run(
                    [sys.executable, str(alvo)], cwd=raiz,
                    capture_output=True, text=True, check=False)
                if resultado.returncode != 0:
                    raise EventoInvalido(
                        f"{script} recusou o resultado: {resultado.stdout[-500:]}"
                        f"{resultado.stderr[-500:]}")
    except Exception:
        for caminho, conteudo in originais.items():
            if conteudo is None:
                caminho.unlink(missing_ok=True)
            else:
                caminho.write_text(conteudo, encoding="utf-8")
        raise


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evento", help="arquivo JSON do evento")
    parser.add_argument("--raiz", default=".", help="raiz do repositório")
    parser.add_argument("--dry-run", action="store_true",
                        help="valida e mostra o plano sem escrever")
    args = parser.parse_args(argv)
    raiz = Path(args.raiz).resolve()
    def _sem_duplicada(pares):
        objeto = {}
        for chave, valor in pares:
            if chave in objeto:
                raise EventoInvalido("evento: chave JSON duplicada")
            objeto[chave] = valor
        return objeto

    def _constante(_nome):
        raise EventoInvalido("evento: constante não JSON recusada")

    try:
        bruto = Path(args.evento).read_bytes()
        if len(bruto) > TETO_EVENTO_BYTES:
            raise EventoInvalido("evento: acima do teto de 256 KiB")
        evento = json.loads(bruto.decode("utf-8"),
                            object_pairs_hook=_sem_duplicada,
                            parse_constant=_constante)
        validar(evento, raiz)
        plano = planejar(evento, raiz)
    except (EventoInvalido, json.JSONDecodeError, OSError,
            UnicodeDecodeError, RecursionError) as erro:
        print(f"recusado: {erro}", file=sys.stderr)
        return 1
    if not plano:
        print("evento já aplicado (idempotente): nada a fazer")
        return 0
    if args.dry_run:
        for caminho in sorted(plano):
            print(f"escreveria: {caminho.relative_to(raiz)}")
        return 0
    try:
        aplicar(plano, raiz)
    except EventoInvalido as erro:
        print(f"recusado, rollback feito: {erro}", file=sys.stderr)
        return 1
    for caminho in sorted(plano):
        print(f"aplicado: {caminho.relative_to(raiz)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
