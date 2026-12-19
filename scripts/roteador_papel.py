"""Roteia pedidos em linguagem natural para papel, prompt e contexto.

Uso: python scripts/roteador_papel.py "pedido" --editor cursor
     python scripts/roteador_papel.py "pedido" --editor vscode --tarefa VTX-278

Somente leitura: não inicia agentes, editores, PRs ou ações externas.
"""
import argparse
import json
import re
import sys
import unicodedata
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
LIMITE_PEDIDO = 2000
PADRAO_TAREFA = re.compile(r"^VTX-\d{3}$")
# Sem glifo próprio, mas fora das categorias de controle/formato:
# preenchedores Hangul, braille em branco, substituto de objeto e o
# combinante invisível CGJ. Seletor de variação de emoji e marca
# combinante comum seguem aceitos.
INVISIVEIS = frozenset("\u034f\u115f\u1160\u2800\u3164\uffa0\ufffc")


def _validar_pedido(query):
    """Pedido curto de uma linha, sem controle nem invisível; sem eco."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("pedido deve ser texto não vazio")
    if len(query) > LIMITE_PEDIDO:
        raise ValueError(
            f"pedido passa do limite de {LIMITE_PEDIDO} caracteres"
        )
    for caractere in query:
        # Cn: não atribuído/não-caractere; Co: uso privado, sem
        # glifo padronizado. Ambos invisíveis na prática.
        if caractere in INVISIVEIS or unicodedata.category(
            caractere
        ) in {"Cc", "Cf", "Cn", "Co", "Cs", "Zl", "Zp"}:
            raise ValueError(
                "pedido contém caractere de controle ou invisível"
            )
    return query.strip()


def _validar_tarefa(tarefa_id):
    if tarefa_id is None:
        return None
    if not isinstance(tarefa_id, str) or not PADRAO_TAREFA.fullmatch(
        tarefa_id
    ):
        raise ValueError("tarefa deve usar o formato VTX-NNN")
    return tarefa_id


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
    query = _validar_pedido(query)
    tarefa_id = _validar_tarefa(tarefa_id)
    if editor is not None and (
        not isinstance(editor, str) or editor not in {"cursor", "vscode"}
    ):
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
        # O pedido não é ecoado: pode conter segredo colado por engano
        # e a saída costuma ir para log/transcrição. Só o tamanho sai.
        "pedido_caracteres": len(query),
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
        try:
            result["pacote_da_tarefa"] = pacote(
                tarefa_id, projeto["tarefas"], responsavel=role
            )
        except SystemExit:
            # pacote() sinaliza recusa com SystemExit; aqui vira erro
            # estruturado, sem ecoar entrada além do ID já validado.
            raise ValueError(
                f"pacote da tarefa {tarefa_id} recusado"
            ) from None
    else:
        result["comando_pacote_da_tarefa"] = (
            "python scripts/pacote_contexto.py <ID-da-tarefa>"
        )
    return result


class _ParserSemEco(argparse.ArgumentParser):
    """Erro de uso sem ecoar o argumento recusado (pode ser segredo)."""

    def error(self, message):
        self.print_usage(sys.stderr)
        print("erro: argumentos inválidos", file=sys.stderr)
        raise SystemExit(2)


def main(argv=None):
    parser = _ParserSemEco(description=__doc__)
    parser.add_argument("pedido", help="pedido em linguagem natural")
    parser.add_argument("--editor", choices=("cursor", "vscode"))
    parser.add_argument("--tarefa", help="ID opcional do backlog para montar o pacote")
    args = parser.parse_args(argv)
    try:
        resultado = rotear(
            args.pedido, editor=args.editor, tarefa_id=args.tarefa
        )
    except ValueError as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
