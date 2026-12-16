"""Roteia pedidos em linguagem natural para papel, prompt e contexto.

Uso: python scripts/roteador_papel.py "pedido" --editor cursor
     python scripts/roteador_papel.py "pedido" --editor vscode --tarefa VTX-278

Somente leitura: não inicia agentes, editores, PRs ou ações externas.
"""
import argparse
import json
from pathlib import Path

from validar_index import buscar, score, tokens, validar

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "knowledge/roteamento.json"
BASE_CONTEXT = [
    "AGENTS.md",
    "knowledge/processos/roteador-de-papel.md",
    "knowledge/processos/pacote-de-contexto.md",
    "knowledge/processos/governanca-e-aprovacoes.md",
    "knowledge/processos/capacidade-e-escalacao.md",
]
EDITOR_CONTEXT = {
    "cursor": {
        "planejamento": [
            ".cursor/rules/papeis/planejamento.mdc",
            ".cursor/rules/stacks/comum.mdc",
            ".cursor/rules/economia-de-contexto.mdc",
        ],
        "execucao": [
            ".cursor/rules/papeis/execucao.mdc",
            ".cursor/rules/stacks/comum.mdc",
            ".cursor/rules/economia-de-contexto.mdc",
        ],
    },
    "vscode": {
        "planejamento": [
            ".github/instructions/papel-planejamento.instructions.md",
            ".github/instructions/stack-comum.instructions.md",
        ],
        "execucao": [
            ".github/instructions/papel-execucao.instructions.md",
            ".github/instructions/stack-comum.instructions.md",
        ],
    },
}
PLANNING_ROLES = {"produto", "arquiteto", "orquestrador"}


def _destino_canonico(query, intencoes, ranked):
    """Retorna o destino da intenção canônica mais específica e não ambígua."""
    termos = tokens(query)
    caminhos_disponiveis = {doc["caminho"] for doc in ranked}
    candidatos = []
    for intencao in intencoes:
        if not isinstance(intencao, dict):
            continue
        consulta = intencao.get("consulta")
        esperado = intencao.get("esperado")
        if not isinstance(consulta, str) or not isinstance(esperado, str):
            continue
        if esperado not in caminhos_disponiveis:
            continue
        sobreposicao = len(termos & tokens(consulta))
        if sobreposicao >= 2:
            candidatos.append((sobreposicao, esperado))

    if not candidatos:
        return None
    melhor = max(pontos for pontos, _ in candidatos)
    destinos = {destino for pontos, destino in candidatos if pontos == melhor}
    return next(iter(destinos)) if len(destinos) == 1 else None


def rotear(query, editor=None, tarefa_id=None):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("pedido deve ser texto não vazio")
    if editor not in {None, "cursor", "vscode"}:
        raise ValueError("editor deve ser cursor ou vscode")

    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    errors = validar(data)
    if errors:
        raise ValueError("registro de roteamento inválido: " + "; ".join(errors))

    docs = data["documentos"]
    matches = buscar(query, docs, limite=3)
    ranked = sorted(
        (doc for doc in docs if doc["caminho"] in matches),
        key=lambda doc: (-score(query, doc), doc["caminho"]),
    )

    fallback = not ranked
    if fallback:
        role = "orquestrador"
        prompt = "executar-tarefa"
        primary = "knowledge/processos/roteador-de-papel.md"
    else:
        destino = _destino_canonico(query, data.get("intencoes", []), ranked)
        selected = next(
            (doc for doc in ranked if doc["caminho"] == destino),
            ranked[0],
        )
        role = selected["papel"]
        prompt = selected["prompt"]
        primary = selected["caminho"]

    agent_file = f"agents/{role}.md"
    prompt_file = f".github/prompts/{prompt}.prompt.md"
    context = [
        "AGENTS.md",
        agent_file,
        prompt_file,
        *BASE_CONTEXT[1:],
        primary,
    ]
    context.extend(matches)
    if editor:
        profile = "planejamento" if role in PLANNING_ROLES else "execucao"
        context.extend(EDITOR_CONTEXT[editor][profile])

    context = list(dict.fromkeys(
        path for path in context if (ROOT / path).is_file()
    ))
    result = {
        "pedido": query,
        "editor": editor,
        "papel": role,
        "prompt": prompt,
        "arquivo_agente": agent_file,
        "arquivo_prompt": prompt_file,
        "documento_principal": primary,
        "correspondencias": [
            {
                "caminho": doc["caminho"],
                "pontuacao": score(query, doc),
                "papel": doc["papel"],
                "prompt": doc["prompt"],
            }
            for doc in ranked
        ],
        "contexto": context,
        "fallback": fallback,
        "observacao": (
            "Sem correspondência lexical; encaminhar ao orquestrador para triagem."
            if fallback else ""
        ),
    }

    if tarefa_id:
        from backlog_lib import carregar
        from pacote_contexto import pacote

        projeto, _ = carregar(ROOT / "backlog")
        result["pacote_da_tarefa"] = pacote(
            tarefa_id, projeto["tarefas"], responsavel=role
        )
    else:
        result["comando_pacote_da_tarefa"] = (
            "python scripts/pacote_contexto.py <ID-da-tarefa>"
        )
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pedido", help="pedido em linguagem natural")
    parser.add_argument("--editor", choices=("cursor", "vscode"))
    parser.add_argument("--tarefa", help="ID opcional do backlog para montar o pacote")
    args = parser.parse_args(argv)
    print(json.dumps(
        rotear(args.pedido, editor=args.editor, tarefa_id=args.tarefa),
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
