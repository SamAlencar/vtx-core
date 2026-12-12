#!/usr/bin/env python3
"""Monta o pacote de contexto de uma tarefa do backlog.

Uso: python scripts/pacote_contexto.py VTX-263
Imprime a tarefa, dependências, documentos sugeridos e orçamento de leitura.
Somente leitura; não altera o repositório.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

DOCS_POR_AREA = {
    "Integração VS Code": ["knowledge/templates/vscode/README.md"],
    "Plataforma interna": ["knowledge/processos/cartao-de-partida.md"],
    "Segurança": ["knowledge/seguranca/desenvolvimento-seguro.md"],
    "Templates": ["knowledge/templates/projeto.md"],
}
BASE = ["AGENTS.md", "knowledge/processos/cartao-de-partida.md", "backlog/SCHEMA.md"]


def pacote(tarefa_id, tarefas):
    por_id = {t["id"]: t for t in tarefas}
    if tarefa_id not in por_id:
        raise SystemExit(f"tarefa não encontrada: {tarefa_id}")
    t = por_id[tarefa_id]
    linhas = [f"# Pacote de contexto: {t['id']} {t.get('titulo','')}",
              f"Status no mestre: {t.get('status','?')} | Prioridade: {t.get('prioridade','?')}",
              f"Entregável: {t.get('entregavel','-')}",
              f"Aceite: {t.get('aceite','-')}"]
    deps = t.get("depende_de", [])
    linhas.append("Dependências: " + (", ".join(
        f"{d} ({por_id[d].get('status','?')})" if d in por_id else d for d in deps) or "nenhuma"))
    docs = BASE + DOCS_POR_AREA.get(t.get("area", ""), [])
    linhas.append("Leia nesta ordem (só isto para começar):")
    linhas += [f"- {d}" for d in docs]
    linhas.append("Orçamento: cartão de partida + tarefa + documentos acima; "
                  "abra o resto sob demanda com rg e trechos.")
    return "\n".join(linhas)


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    from backlog_lib import carregar
    dados = carregar(RAIZ / "backlog" / "projeto.yaml")
    print(pacote(argv[1], dados["tarefas"]))


if __name__ == "__main__":
    main(sys.argv)
