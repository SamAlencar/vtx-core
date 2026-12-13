#!/usr/bin/env python3
"""Verifica o painel-central público contra o backlog do vtx-core (VTX-249). Somente leitura.

Uso:
  python3 scripts/verificar_painel.py [--painel URL|ARQ] [--backlog DIR] [--max-horas 2]
                                      [--commit-em ISO|--commits URL|ARQ] [--extra URL|ARQ ...] [--json]

Checagens:
  (a) frescor: o painel diverge do backlog e a mudança mais antiga do backlog posterior ao
      último commit de dados tem mais de --max-horas -> parada. O gerador do painel só comita quando algo muda, então
      commit antigo sem divergência não é alerta.
  (b) reflexo: total de tarefas, concluídas e data do último diário do backlog contra
      `projetos[vtx-core].progresso` e `rotinas[0].ultima_execucao`. Divergência com commit
      de dados posterior à mudança do backlog também alerta (gerador inconsistente).
  (c) vazamento: chave fora da allowlist do schema público, chave privada do backlog,
      padrão sensível (e-mail, CPF, CNPJ, token, chave privada, telefone) ou texto
      literal de `notas`/`entregavel` do backlog no JSON público.

Saída 0 = ok, 1 = alerta, 2 = erro de uso/leitura. Nunca imprime o trecho sensível
encontrado (só o caminho no JSON e o nome do padrão) nem lê token.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import UTC, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backlog_lib import PADRAO_DIA, carregar

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PAINEL_PADRAO = "https://raw.githubusercontent.com/SamAlencar/painel-central/main/modulos/vtx.json"
COMMITS_PADRAO = "https://api.github.com/repos/SamAlencar/painel-central/commits?path=modulos/vtx.json&per_page=1"
# Cron de 30 min no painel + atraso típico do agendador do GitHub: 4 ciclos perdidos já é parada.
MAX_HORAS_PADRAO = 2.0

# Allowlist = união das propriedades de painel-central/schema/modulo.schema.json
# (todos os objetos têm additionalProperties: false). Mudou o schema, atualize aqui.
CHAVES_PUBLICAS = frozenset({
    "$schema", "agente", "aguardando_samuel", "atividade", "atualizado_em", "avisos", "exemplo",
    "fonte", "id", "links", "nome", "prazos", "projetos", "resumo", "rotinas", "saude", "status",
    "papel", "detalhe", "tipo", "motivo",
    "descricao", "destaques", "frentes", "nota", "progresso", "repo", "saude_motivo",
    "ultima_atividade", "url", "feitos", "total", "percentual", "texto",
    "data", "projeto_id", "titulo", "frequencia", "ultima_execucao",
    "desde", "link", "urgencia", "quando", "rotulo",
})
# Campos privados do backlog (backlog/SCHEMA.md e VTX-174) e nomes óbvios de dado sensível.
CHAVES_PRIVADAS = frozenset({
    "notas", "responsavel", "entregavel", "depende_de", "aprovacao", "pedido_em", "respondido_em",
    "evidencia", "prioridade", "email", "e-mail", "cpf", "cnpj", "telefone", "token", "senha",
    "password", "secret", "segredo",
})
PADROES = [
    ("chave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("token", re.compile(r"\b(?:ghp_|gho_|ghu_|ghs_|ghr_|github_pat_|xox[baprs]-|sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16})")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("atribuição de segredo", re.compile(r"(?i)\b(?:api[_-]?key|secret|senha|password|token|bearer)\b\s*[:=]\s*\S+")),
    ("e-mail", re.compile(r"(?i)[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}")),
    ("CPF", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")),
    ("CNPJ", re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b")),
    ("telefone", re.compile(r"(?:\+?55\s?)?\(\d{2}\)\s?\d{4,5}-\d{4}")),
]
MIN_TEXTO_PRIVADO = 25  # notas/entregáveis curtos demais geram falso positivo


def instante(valor):
    """ISO 8601 (com Z ou offset) -> datetime com fuso; None se inválido."""
    if not valor:
        return None
    try:
        dt = datetime.fromisoformat(str(valor))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=UTC)


def ler_json(origem, timeout=20):
    if re.match(r"https?://", origem):
        req = urllib.request.Request(origem, headers={"Accept": "application/json", "User-Agent": "vtx-verificar-painel"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    with open(origem, encoding="utf-8") as f:
        return json.load(f)


def instante_commit(origem):
    """Data do último commit de dados (lista da API de commits do GitHub)."""
    dados = ler_json(origem)
    if isinstance(dados, list) and dados:
        return instante(((dados[0].get("commit") or {}).get("committer") or {}).get("date"))
    return None


def backlog_mudancas(dir_backlog):
    """Instantes dos commits que tocaram o backlog; sem git, o maior mtime dos YAML."""
    try:
        r = subprocess.run(["git", "-C", dir_backlog, "log", "--format=%cI", "--", "."],
                           capture_output=True, text=True, timeout=20, check=False)
        datas = [d for d in (instante(x) for x in r.stdout.split()) if d] if r.returncode == 0 else []
        if datas:
            return datas
    except OSError:
        pass
    arquivos = glob.glob(os.path.join(dir_backlog, "*.yaml"))
    return [datetime.fromtimestamp(max(os.path.getmtime(a) for a in arquivos), UTC)] if arquivos else []


def esperado_do_backlog(dir_backlog):
    """Reproduz o que o gerador do painel deriva do backlog (gerar.py: _tarefas_vtx e mapear_vtx)."""
    projeto, dias = carregar(dir_backlog)
    tarefas = [t for t in projeto.get("tarefas", []) if str(t.get("titulo") or "").strip()]
    return {
        "total": len(tarefas),
        "feitos": sum(t["status"] == "concluído" for t in tarefas),
        "ultimo_diario": max((d["data"] for d in dias), default=None),
    }


def textos_privados(dir_backlog):
    """Notas e entregáveis do backlog (mestre e diários), para procurar cópia literal no JSON."""
    projeto, dias = carregar(dir_backlog)
    tarefas = list(projeto.get("tarefas", [])) + [t for d in dias for t in d["tarefas"] if isinstance(t, dict)]
    textos = set()
    for t in tarefas:
        for chave in ("notas", "entregavel"):
            v = re.sub(r"\s+", " ", str(t.get(chave) or "")).strip()
            if len(v) >= MIN_TEXTO_PRIVADO:
                textos.add(v)
    return textos


def lido_do_painel(painel):
    projeto = next((p for p in painel.get("projetos") or [] if isinstance(p, dict) and p.get("id") == "vtx-core"), {})
    progresso = projeto.get("progresso") or {}
    rotina = next(iter(painel.get("rotinas") or []), {}) or {}
    ultima = rotina.get("ultima_execucao") or projeto.get("ultima_atividade") or painel.get("atualizado_em")
    return {
        "total": progresso.get("total"),
        "feitos": progresso.get("feitos"),
        "ultimo_diario": str(ultima)[:10] if ultima else None,
    }


def _horas(agora, dt):
    return round((agora - dt).total_seconds() / 3600, 1) if dt else None


def checar_frescor(painel, esperado, mudancas, commit_em, agora, max_horas):
    """Checagens (a) e (b). `mudancas` = instantes de mudança do backlog. Retorna (alertas, avisos, detalhe).

    O relógio da parada é a mudança mais antiga do backlog posterior ao último commit de dados
    (a primeira que o painel deixou de refletir); sem data de commit, a mais recente.
    """
    lido = lido_do_painel(painel)
    divergencias = [f"{k}: painel {lido[k]} x backlog {esperado[k]}"
                    for k in ("total", "feitos", "ultimo_diario") if lido[k] != esperado[k]]
    posteriores = [m for m in mudancas if commit_em is None or m > commit_em]
    pendente = (min(posteriores) if commit_em else max(posteriores)) if posteriores else None
    detalhe = {"painel": lido, "backlog": esperado, "divergencias": divergencias,
               "horas_desde_commit_painel": _horas(agora, commit_em),
               "horas_desde_mudanca_pendente": _horas(agora, pendente), "max_horas": max_horas}
    alertas, avisos = [], []
    if not divergencias:
        return alertas, avisos, detalhe
    resumo = "; ".join(divergencias)
    if not mudancas:
        alertas.append(f"painel diverge do backlog e não há data de mudança do backlog ({resumo})")
    elif pendente is None:
        alertas.append(f"painel comitou depois da última mudança do backlog e ainda diverge ({resumo})")
    elif _horas(agora, pendente) > max_horas:
        alertas.append(f"painel parado: mudança do backlog sem reflexo há {_horas(agora, pendente)} h "
                       f"(limite {max_horas:g} h); último commit de dados há "
                       f"{_horas(agora, commit_em) if commit_em else '?'} h ({resumo})")
    else:
        avisos.append(f"mudança do backlog sem reflexo há {_horas(agora, pendente)} h, dentro do limite de "
                      f"{max_horas:g} h; aguardando o próximo ciclo ({resumo})")
    return alertas, avisos, detalhe


def checar_vazamento(dado, privados=(), rotulo="painel"):
    """Checagem (c). Achados citam caminho e motivo, nunca o valor."""
    achados = []

    def andar(no, caminho):
        if isinstance(no, dict):
            for k, v in no.items():
                c = f"{caminho}.{k}"
                if k in CHAVES_PRIVADAS:
                    achados.append(f"{rotulo}: chave privada '{k}' em {c}")
                elif k not in CHAVES_PUBLICAS:
                    achados.append(f"{rotulo}: chave fora da allowlist do schema '{k}' em {c}")
                andar(v, c)
        elif isinstance(no, list):
            for i, v in enumerate(no):
                andar(v, f"{caminho}[{i}]")
        elif isinstance(no, str):
            texto = re.sub(r"\s+", " ", no)
            for nome, padrao in PADROES:
                if padrao.search(texto):
                    achados.append(f"{rotulo}: padrão {nome} em {caminho}")
            if any(p in texto for p in privados):
                achados.append(f"{rotulo}: texto literal de notas/entregável do backlog em {caminho}")

    andar(dado, "$")
    return achados


def verificar(painel, dir_backlog, agora, max_horas=MAX_HORAS_PADRAO, commit_em=None, mudancas=(), extras=None):
    """Monta o resultado completo; `extras` = {rótulo: json} só para a checagem de vazamento."""
    alertas, avisos, detalhe = checar_frescor(painel, esperado_do_backlog(dir_backlog), list(mudancas), commit_em, agora, max_horas)
    privados = textos_privados(dir_backlog)
    vazamentos = checar_vazamento(painel, privados, "vtx.json")
    for rotulo, dado in (extras or {}).items():
        vazamentos += checar_vazamento(dado, privados, rotulo)
    return {"ok": not alertas and not vazamentos, "alertas": alertas + vazamentos, "avisos": avisos, "frescor": detalhe}


def resumo_texto(res):
    f = res["frescor"]
    linhas = [("OK" if res["ok"] else "ALERTA") + ": verificação do painel-central (VTX-249)",
              f"  painel: {f['painel']['feitos']}/{f['painel']['total']} concluídas, último diário {f['painel']['ultimo_diario']}; "
              f"backlog: {f['backlog']['feitos']}/{f['backlog']['total']}, último diário {f['backlog']['ultimo_diario']}",
              f"  horas desde o commit de dados: {f['horas_desde_commit_painel']}; mudança do backlog sem reflexo há: "
              f"{f['horas_desde_mudanca_pendente']}; limite: {f['max_horas']:g} h"]
    linhas += [f"  - alerta: {a}" for a in res["alertas"]]
    linhas += [f"  - aviso: {a}" for a in res["avisos"]]
    return "\n".join(linhas)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Verifica frescor e vazamento do painel-central (somente leitura).")
    ap.add_argument("--painel", default=PAINEL_PADRAO, help="URL ou arquivo do modulos/vtx.json")
    ap.add_argument("--backlog", default=os.path.join(RAIZ, "backlog"), help="pasta backlog/ do vtx-core")
    ap.add_argument("--max-horas", type=float, default=MAX_HORAS_PADRAO)
    ap.add_argument("--commits", default=COMMITS_PADRAO, help="URL ou arquivo da lista de commits do vtx.json")
    ap.add_argument("--commit-em", help="ISO do commit de dados (dispensa --commits)")
    ap.add_argument("--backlog-alterado-em", action="append", default=[],
                    help="ISO de uma mudança do backlog, repetível (padrão: git log do backlog)")
    ap.add_argument("--agora", help="ISO do instante de referência (testes)")
    ap.add_argument("--extra", action="append", default=[], help="outro JSON público só para a checagem de vazamento")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    a = ap.parse_args(argv)
    if not glob.glob(os.path.join(a.backlog, PADRAO_DIA)) and not os.path.exists(os.path.join(a.backlog, "projeto.yaml")):
        print(f"ERRO: backlog não encontrado em {a.backlog}", file=sys.stderr)
        return 2
    try:
        painel = ler_json(a.painel)
        extras = {os.path.basename(x.split("?")[0]): ler_json(x) for x in a.extra}
    except (OSError, ValueError) as e:
        print(f"ERRO: não consegui ler o painel ({type(e).__name__})", file=sys.stderr)
        return 2
    avisos_leitura = []
    commit_em = instante(a.commit_em)
    if commit_em is None:
        try:
            commit_em = instante_commit(a.commits)
        except (OSError, ValueError) as e:
            avisos_leitura.append(f"data do commit de dados indisponível ({type(e).__name__}); usando atualizado_em")
        commit_em = commit_em or instante(painel.get("atualizado_em"))
    mudancas = [d for d in map(instante, a.backlog_alterado_em) if d] or backlog_mudancas(a.backlog)
    agora = instante(a.agora) or datetime.now(UTC)
    res = verificar(painel, a.backlog, agora, a.max_horas, commit_em, mudancas, extras)
    res["avisos"] = avisos_leitura + res["avisos"]
    print(json.dumps(res, ensure_ascii=False, indent=2) if a.json else resumo_texto(res))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
