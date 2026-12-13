"""Sinaliza observação de memória vencida, sem data ou com data inválida.

Formato real do repositório: blocos `## O-NNN` com linha `- Data: AAAA-MM-DD`
(ver knowledge/templates/memoria-projeto/observacoes.md). Também aceita a
linha simples `AAAA-MM-DD | tipo | resumo`.

Uso: python scripts/validar_memoria.py <arquivo>
"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

VALIDADE_DIAS = 180
CABECALHO = re.compile(r"^## (O-\d+)\s*$")
DATA_BLOCO = re.compile(r"^- Data: (\S+)\s*$")
LINHA_SIMPLES = re.compile(r"^(\d{4}-\d{2}-\d{2}) \|")


def _conferir(valor, rotulo, hoje, erros):
    try:
        data = date.fromisoformat(valor)
    except ValueError:
        erros.append(f"data inválida em {rotulo}: {valor}")
        return
    if data < hoje - timedelta(days=VALIDADE_DIAS):
        erros.append(f"vencida: {rotulo} ({valor})")


def validar(linhas, hoje=None):
    hoje = hoje or date.today()
    erros = []
    bloco = None
    bloco_tem_data = True
    for linha in linhas:
        cab = CABECALHO.match(linha)
        if cab:
            if bloco and not bloco_tem_data:
                erros.append(f"sem data: {bloco}")
            bloco, bloco_tem_data = cab.group(1), False
            continue
        m = DATA_BLOCO.match(linha.strip())
        if m and bloco:
            bloco_tem_data = True
            if m.group(1) != "AAAA-MM-DD":
                _conferir(m.group(1), bloco, hoje, erros)
            continue
        m = LINHA_SIMPLES.match(linha.strip())
        if m:
            _conferir(m.group(1), linha.strip()[:60], hoje, erros)
    if bloco and not bloco_tem_data:
        erros.append(f"sem data: {bloco}")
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
