#!/usr/bin/env python3
"""Gera knowledge/ROADMAP.md a partir do backlog e da previsão VTX-248.

Usa o status efetivo (diário mais recente, senão o mestre). Uso: python scripts/gerar_roadmap.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backlog_lib import carregar
from previsao_backlog import prever, secao_markdown

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def gerar_conteudo() -> str:
    """Retorna o ROADMAP completo sem gravar; permite testar paridade com o arquivo versionado."""
    projeto, dias = carregar(os.path.join(RAIZ, "backlog"))
    nomes = {f["id"]: f["nome"] for f in projeto.get("fases", [])}
    excluidos = {"concluído", "cancelado"}
    tarefas = sorted(
        [t for t in projeto.get("tarefas", []) if t.get("fase") != "F0" and t.get("status") not in excluidos],
        key=lambda t: int(t["prioridade"]),
    )
    out = [
        "# Roadmap da Base de Conhecimento",
        "",
        "Gerado por `scripts/gerar_roadmap.py` a partir do status efetivo do backlog (mestre + diários).",
        "Só entram tarefas ainda não concluídas nem canceladas, em ordem de prioridade. Próxima: `python scripts/proxima_tarefa.py`.",
        "Ao concluir um documento, adicioná-lo ao `INDEX.md`. Tamanho entre parênteses (P, M ou G; VTX-248).",
    ]
    out += secao_markdown(prever(projeto, dias), nomes)
    fase_atual = None
    for i, tarefa in enumerate(tarefas, 1):
        if tarefa["fase"] != fase_atual:
            fase_atual = tarefa["fase"]
            out += ["", f"## {fase_atual} — {nomes.get(fase_atual, fase_atual)}", ""]
        tamanho = f" ({tarefa['tamanho']})" if tarefa.get("tamanho") else ""
        out.append(f"{i}. **{tarefa['id']}**{tamanho} {tarefa['titulo']} → `{tarefa.get('entregavel', '')}`")
    return "\n".join(out) + "\n"


def main() -> None:
    conteudo = gerar_conteudo()
    caminho = os.path.join(RAIZ, "knowledge/ROADMAP.md")
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(conteudo)
    total = sum(1 for linha in conteudo.splitlines() if linha[:1].isdigit() and ". **" in linha)
    print(f"ROADMAP com {total} tarefas pendentes")


if __name__ == "__main__":
    main()
