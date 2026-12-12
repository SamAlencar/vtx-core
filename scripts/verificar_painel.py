"""Verifica frescor do painel-central a partir do commit de dados.

Somente leitura. Uso: python scripts/verificar_painel.py <horas-desde-ultimo-commit>
"""
import sys

LIMITE_HORAS = 6


def avaliar(horas):
    if horas > LIMITE_HORAS:
        return f"ALERTA: painel sem atualizar há {horas}h (limite {LIMITE_HORAS}h)"
    return "painel atualizado"


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    print(avaliar(float(argv[1])))


if __name__ == "__main__":
    main(sys.argv)
