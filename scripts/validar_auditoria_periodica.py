"""Valida um relatório de auditoria periódica (VTX-260), fail-closed.

Contrato (knowledge/processos/auditoria-periodica.md): o relatório registra
data, commit-base e relatório anterior, e cada achado aparece na tabela sob
"## Achados" com ID estável único, severidade, estado, evidência,
responsável, critério de aceite e disposição. Disposição válida é uma tarefa
VTX existente no backlog mestre ou "descarte: <justificativa>". Achado sem
disposição, ID duplicado, severidade/estado fora do vocabulário ou célula
vazia reprova a validação.

Uso: python scripts/validar_auditoria_periodica.py <relatorio.md>
     [--backlog backlog/projeto.yaml]
"""

import argparse
import re
import sys
from pathlib import Path

SEVERIDADES = {"Crítico (P0)", "Alto (P1)", "Médio (P2)", "Baixo (P3)", "Validar"}
ESTADOS = {"confirmado", "hipótese", "validar"}
COLUNAS = ("ID", "Severidade", "Estado", "Evidência", "Responsável", "Critério de aceite", "Disposição")
CAMPOS_CABECALHO = ("Data:", "Commit-base:", "Relatório anterior:")


def _celulas(linha: str) -> list[str]:
    return [celula.strip() for celula in linha.strip().strip("|").split("|")]


def validar(relatorio: str, ids_backlog: set[str]) -> list[str]:
    """Retorna a lista de erros; vazia significa relatório válido."""
    erros: list[str] = []
    for campo in CAMPOS_CABECALHO:
        if not re.search(rf"^[-*]?[ \t]*{re.escape(campo)}[ \t]*\S", relatorio, re.MULTILINE):
            erros.append(f"campo de cabeçalho ausente ou vazio: {campo}")
    secao = re.search(r"^## Achados\s*$(.*?)(?=^## |\Z)", relatorio, re.MULTILINE | re.DOTALL)
    if secao is None:
        return [*erros, "seção '## Achados' ausente"]
    linhas = [linha for linha in secao.group(1).splitlines() if linha.strip().startswith("|")]
    if len(linhas) < 3:
        return [*erros, "tabela de achados ausente ou sem achados"]
    if tuple(_celulas(linhas[0])) != COLUNAS:
        erros.append(f"cabeçalho da tabela deve ser: {' | '.join(COLUNAS)}")
    separador = _celulas(linhas[1])
    if len(separador) != len(COLUNAS) or not all(
        re.fullmatch(r":?-{3,}:?", celula) for celula in separador
    ):
        erros.append("linha separadora da tabela de achados inválida")
    vistos: set[str] = set()
    for linha in linhas[2:]:
        celulas = _celulas(linha)
        if len(celulas) != len(COLUNAS):
            erros.append(f"linha com {len(celulas)} células (esperado {len(COLUNAS)}): {linha.strip()}")
            continue
        id_achado, severidade, estado, evidencia, responsavel, aceite, disposicao = celulas
        if not re.fullmatch(r"A-\d+", id_achado):
            erros.append(f"ID de achado inválido: {id_achado!r}")
        elif id_achado in vistos:
            erros.append(f"ID de achado duplicado: {id_achado}")
        vistos.add(id_achado)
        if severidade not in SEVERIDADES:
            erros.append(f"{id_achado}: severidade fora do vocabulário: {severidade!r}")
        if estado not in ESTADOS:
            erros.append(f"{id_achado}: estado fora do vocabulário: {estado!r}")
        for nome, valor in (("evidência", evidencia), ("responsável", responsavel), ("critério de aceite", aceite)):
            if not valor:
                erros.append(f"{id_achado}: {nome} vazia")
        tarefa = re.match(r"VTX-\d+", disposicao)
        if disposicao.lower().startswith("descarte:"):
            if len(disposicao.split(":", 1)[1].strip()) < 20:
                erros.append(f"{id_achado}: descarte sem justificativa suficiente")
        elif tarefa is None:
            erros.append(
                f"{id_achado}: disposição deve começar com tarefa VTX ou descarte justificado"
            )
        elif tarefa.group(0) not in ids_backlog:
            erros.append(f"{id_achado}: disposição cita tarefa inexistente no backlog: {tarefa.group(0)}")
    return erros


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("relatorio", type=Path)
    parser.add_argument("--backlog", type=Path, default=Path("backlog/projeto.yaml"))
    args = parser.parse_args()
    try:
        relatorio = args.relatorio.read_text(encoding="utf-8")
        backlog = args.backlog.read_text(encoding="utf-8")
    except OSError as erro:
        print(f"ERRO: leitura falhou: {erro}", file=sys.stderr)
        return 1
    ids = set(re.findall(r"^- id: (VTX-\d+)", backlog, re.MULTILINE))
    if not ids:
        print("ERRO: nenhum ID VTX encontrado no backlog", file=sys.stderr)
        return 1
    erros = validar(relatorio, ids)
    if erros:
        for erro in erros:
            print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    print(f"Relatório de auditoria válido: {args.relatorio}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
