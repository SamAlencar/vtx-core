"""Sinaliza observação de memória vencida ou sem data.

Formato esperado por linha: AAAA-MM-DD | tipo | resumo.
Uso: python scripts/validar_memoria.py <arquivo>
"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

VALIDADE_DIAS = 180


def validar(linhas, hoje=None):
    hoje = hoje or date.today()
    erros = []
    for linha in linhas:
        if not linha.strip() or linha.startswith("#") or linha.strip().startswith("- Tipo:") or "|" not in linha and "Data:" not in linha:
            continue
        m = re.match(r"(?:- Data: )?(\d{4}-\d{2}-\d{2})", linha.strip())
        if not m:
            erros.append(f"sem data: {linha[:60]}")
            continue
        data = date.fromisoformat(m.group(1))
        if data < hoje - timedelta(days=VALIDADE_DIAS):
            erros.append(f"vencida: {linha[:60]}")
    return erros


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    erros = validar(Path(argv[1]).read_text().splitlines())
    if erros:
        raise SystemExit("\n".join(erros))
    print("memória ok")


if __name__ == "__main__":
    main(sys.argv)
