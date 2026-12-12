"""Valida o roteiro por intenção do knowledge/INDEX.md.

Cada linha do roteiro precisa apontar para documento existente.
Uso: python scripts/validar_roteamento.py
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def validar(texto, base):
    erros = []
    secao = texto.split("## Roteiro por intenção", 1)
    if len(secao) < 2:
        return ["INDEX sem seção de roteiro por intenção"]
    for alvo in re.findall(r"\]\(([^)]+\.md)\)", secao[1].split("| # |", 1)[0]):
        if not (base / alvo).exists():
            erros.append(f"roteiro aponta para documento inexistente: {alvo}")
    return erros


def main():
    texto = (RAIZ / "knowledge/INDEX.md").read_text()
    erros = validar(texto, RAIZ / "knowledge")
    if erros:
        raise SystemExit("\n".join(erros))
    print("roteiro ok")


if __name__ == "__main__":
    main()
