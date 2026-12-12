"""Monta o pacote de contexto de uma tarefa do backlog.

Uso: python scripts/pacote_contexto.py VTX-263
Imprime tarefa, aceite, dependências, papel, regras, verificação, riscos A2
e documentos sugeridos, com limite de tamanho. Somente leitura.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

DOCS_POR_AREA = {
    "Processo": ["knowledge/processos/fluxo-entre-agentes.md",
                 "knowledge/processos/capacidade-e-escalacao.md"],
    "Automação": ["knowledge/processos/capacidade-e-escalacao.md"],
    "Base de Conhecimento": ["knowledge/INDEX.md"],
    "Segurança": ["knowledge/seguranca/desenvolvimento-seguro.md"],
    "Templates": ["knowledge/templates/projeto.md"],
}
BASE = ["AGENTS.md", "knowledge/processos/cartao-de-partida.md", "backlog/SCHEMA.md"]
LIMITE_CHARS = 6000


def _aceite(t):
    notas = t.get("notas", "") or ""
    m = re.search(r"Aceite:\s*(.+)", notas, re.DOTALL)
    if not m:
        raise SystemExit(f"{t['id']}: sem aceite nas notas; pacote recusado")
    return m.group(1).strip()


def pacote(tarefa_id, tarefas, responsavel=None):
    por_id = {t["id"]: t for t in tarefas}
    if tarefa_id not in por_id:
        raise SystemExit(f"tarefa não encontrada: {tarefa_id}")
    t = por_id[tarefa_id]
    papel = responsavel or t.get("responsavel")
    if not papel:
        raise SystemExit(f"{tarefa_id}: sem papel no diário; pacote recusado")
    papel = papel.removeprefix("agente-")
    if not (RAIZ / "agents" / f"{papel}.md").exists():
        raise SystemExit(f"{tarefa_id}: papel sem arquivo agents/{papel}.md; pacote recusado")
    docs = [*BASE, f"agents/{papel}.md", *DOCS_POR_AREA.get(t.get("area", ""), [])]
    linhas = [f"# Pacote de contexto: {t['id']} {t.get('titulo','')}",
              f"Status no mestre: {t.get('status','?')} | Prioridade: {t.get('prioridade','?')}",
              f"Papel: {papel} (leia agents/{papel}.md)",
              f"Entregável: {t.get('entregavel','-')}",
              f"Aceite: {_aceite(t)}"]
    deps = t.get("depende_de", [])
    linhas.append("Dependências: " + (", ".join(
        f"{d} ({por_id[d].get('status','?')})" if d in por_id else d for d in deps) or "nenhuma"))
    linhas.append("Regras aplicáveis: AGENTS.md, cartão de partida, governança A0-A3; "
                  "capacidade e escalação em knowledge/processos/capacidade-e-escalacao.md")
    entregavel = t.get("entregavel") or ""
    if not entregavel:
        raise SystemExit(f"{tarefa_id}: sem entregável; verificação indefinida, pacote recusado")
    if entregavel.endswith(".py"):
        verificacao = "python -m unittest discover tests"
    elif entregavel.endswith(".md"):
        verificacao = "python scripts/verificar_links.py e leitura do documento"
    else:
        verificacao = "critério verificável registrado no plano da tarefa"
    linhas.append(f"Verificação: {verificacao}; CI verde e veredito na HEAD exata antes do merge")
    linhas.append("Riscos A2: produção, gasto, comunicação externa, dado pessoal, credencial ou permissão nova param e pedem o Samuel")
    linhas.append("Leia nesta ordem (só isto para começar):")
    linhas += [f"- {d}" for d in docs]
    linhas.append(f"Limite: pacote até {LIMITE_CHARS} caracteres; abra o resto sob demanda com rg e trechos.")
    saida = "\n".join(linhas)
    if len(saida) > LIMITE_CHARS:
        raise SystemExit(f"{tarefa_id}: pacote passa do limite de {LIMITE_CHARS} caracteres")
    return saida


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    from backlog_lib import carregar
    projeto, dias = carregar(RAIZ / "backlog")
    responsavel = None
    for dia in dias:
        for entrada in dia.get("tarefas", []):
            if entrada.get("id") == argv[1] and entrada.get("responsavel"):
                responsavel = entrada["responsavel"]
    print(pacote(argv[1], projeto["tarefas"], responsavel))


if __name__ == "__main__":
    main(sys.argv)
