"""Doctor de ambiente: confere o mínimo para um agente trabalhar no vtx-core.

Somente leitura. Uso: python scripts/doctor.py
"""
import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARQUIVOS = ["AGENTS.md", "backlog/projeto.yaml", "knowledge/INDEX.md",
            "knowledge/processos/cartao-de-partida.md",
            "docs/instrucoes-de-uso.md", ".github/prompts", ".cursor/rules"]


def diagnosticar(raiz=RAIZ):
    problemas = []
    for nome in ARQUIVOS:
        if not (raiz / nome).exists():
            problemas.append(f"falta {nome}")
    if shutil.which("git") is None:
        problemas.append("git não encontrado no PATH")
    return problemas


def main():
    problemas = diagnosticar()
    if problemas:
        raise SystemExit("\n".join(problemas))
    print("ambiente ok")


if __name__ == "__main__":
    main()
