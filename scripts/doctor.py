"""Doctor de ambiente: confere o mínimo para um agente trabalhar no vtx-core.

Somente leitura. Uso: python scripts/doctor.py
"""
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARQUIVOS = ["AGENTS.md", "backlog/projeto.yaml", "knowledge/INDEX.md",
            "knowledge/processos/cartao-de-partida.md"]


def diagnosticar(raiz=RAIZ):
    problemas = []
    if sys.version_info < (3, 10):
        problemas.append(f"Python {sys.version_info.major}.{sys.version_info.minor} abaixo de 3.10")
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
