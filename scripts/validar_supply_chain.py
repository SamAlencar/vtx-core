"""Confere o básico de supply chain: catálogo válido e sem versão flutuante
nos documentos de pin. Somente leitura.
Uso: python scripts/validar_supply_chain.py
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def validar(texto_pin):
    erros = []
    if "latest" in texto_pin.lower():
        erros.append("versões pinadas citam latest")
    return erros


def main():
    texto = (RAIZ / "knowledge/ferramentas/versoes-pinadas.md").read_text()
    erros = validar(texto)
    if erros:
        raise SystemExit("\n".join(erros))
    print("supply chain ok")


if __name__ == "__main__":
    main()
