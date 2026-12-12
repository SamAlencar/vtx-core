"""Partida plug and play: diagnostica e diz o próximo passo.

Somente leitura por padrão. Uso: python scripts/partida.py
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CHECAGENS = {
    "AGENTS.md": "leia o cartão de partida",
    "docs/instrucoes-de-uso.md": "instruções para humano e agentes",
    ".cursor/rules": "regras do Cursor",
    ".github/prompts": "prompts do Copilot",
    "backlog/projeto.yaml": "fila de tarefas",
}


def diagnosticar(raiz=RAIZ):
    problemas = []
    for caminho, descricao in CHECAGENS.items():
        if not (raiz / caminho).exists():
            problemas.append(f"falta {caminho} ({descricao})")
    return problemas


def main():
    problemas = diagnosticar()
    if problemas:
        raise SystemExit("\n".join(problemas))
    print("pronto: peça a tarefa ou aponte um ID do backlog")


if __name__ == "__main__":
    main()
