"""Confere que o documento de versões pinadas não usa versão flutuante.
Somente leitura; validação do catálogo fica em validar_catalogo.py.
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
