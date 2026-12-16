"""VTX-183: agente simples de exemplo, com uma única ferramenta.

Exemplo de onboarding: um agente determinístico, sem rede, sem modelo
externo e sem custo, que responde perguntas sobre uma lista sintética de
tarefas chamando uma única ferramenta (`consultar_tarefas`). Serve para um
agente novo ver, de ponta a ponta, o ciclo pedido -> ferramenta -> resposta
com log estruturado de custo (VTX-179) e eval (VTX-178), seguindo o SOP
(`knowledge/processos/fluxo-entre-agentes.md`) sem tocar em dado real.

Limites do exemplo: não é um LLM, não acessa rede, não escreve fora do log
pedido na linha de comando e recusa (fail-closed) qualquer pedido fora do
escopo de consultar tarefas, sem chamar a ferramenta.
"""
from __future__ import annotations

import argparse
import json
import math
import time
import unicodedata
from pathlib import Path

STATUS_VALIDOS = ("a fazer", "em andamento", "concluído", "aguardando")
CAMPOS_OBRIGATORIOS = ("id", "titulo", "area", "status", "prioridade")
DADOS_PADRAO = Path(__file__).resolve().parent / "dados" / "tarefas-sinteticas.json"


def _normalizar(texto: str) -> str:
    """Minúsculas sem acento, para casar o pedido com status e áreas."""
    sem_acento = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sem_acento if not unicodedata.combining(c))


def tokens_aproximados(texto: str) -> int:
    """Estimativa simples de tokens (caracteres / 4), como no piloto VTX-135."""
    return math.ceil(len(texto) / 4)


def carregar_tarefas(caminho: Path) -> list[dict]:
    """Lê e valida a fixture; qualquer desvio é erro claro, sem chute."""
    bruto = json.loads(caminho.read_text(encoding="utf-8"))
    tarefas = bruto.get("tarefas") if isinstance(bruto, dict) else None
    if not isinstance(tarefas, list) or not tarefas:
        raise ValueError("fixture sem lista de tarefas não vazia")
    ids: set[str] = set()
    for tarefa in tarefas:
        if not isinstance(tarefa, dict):
            raise ValueError("tarefa da fixture não é um objeto")
        faltando = [c for c in CAMPOS_OBRIGATORIOS if c not in tarefa]
        if faltando:
            raise ValueError(f"tarefa sem campos obrigatórios: {faltando}")
        for campo in ("id", "titulo", "area", "status"):
            if not isinstance(tarefa[campo], str) or not tarefa[campo].strip():
                raise ValueError(f"campo {campo} deve ser texto não vazio")
        prioridade = tarefa["prioridade"]
        if isinstance(prioridade, bool) or not isinstance(prioridade, int):
            raise ValueError("prioridade deve ser inteiro")
        if tarefa["status"] not in STATUS_VALIDOS:
            raise ValueError(f"status fora do vocabulário: {tarefa['status']!r}")
        if tarefa["id"] in ids:
            raise ValueError(f"id repetido na fixture: {tarefa['id']}")
        ids.add(tarefa["id"])
    return tarefas


def consultar_tarefas(
    tarefas: list[dict],
    status: str | None = None,
    area: str | None = None,
) -> list[dict]:
    """A única ferramenta do agente: filtra tarefas, ordenadas por prioridade."""
    resultado = [
        t
        for t in tarefas
        if (status is None or t["status"] == status)
        and (area is None or t["area"] == area)
    ]
    return sorted(resultado, key=lambda t: (t["prioridade"], t["id"]))


def interpretar(pedido: str, tarefas: list[dict]) -> dict | None:
    """Traduz o pedido em argumentos da ferramenta; None = fora de escopo."""
    texto = _normalizar(pedido)
    if "tarefa" not in texto:
        return None
    status = next(
        (s for s in STATUS_VALIDOS if _normalizar(s) in texto),
        None,
    )
    if status is None and "conclu" in texto:
        status = "concluído"
    areas = sorted({t["area"] for t in tarefas})
    area = next((a for a in areas if _normalizar(a) in texto), None)
    return {"status": status, "area": area}


def executar(pedido: str, tarefas: list[dict]) -> dict:
    """Roda um ciclo completo e devolve resposta, uso da ferramenta e log."""
    inicio = time.perf_counter()
    log: list[dict] = [
        {"evento": "inicio", "pedido": pedido, "tokens_entrada": tokens_aproximados(pedido)}
    ]
    argumentos = interpretar(pedido, tarefas)
    if argumentos is None:
        resposta = (
            "Fora do escopo deste exemplo: só consulto tarefas da lista "
            "sintética. Nenhuma ferramenta foi chamada."
        )
        log.append({"evento": "recusa", "motivo": "pedido fora de escopo"})
        ferramenta_chamada = False
        encontrados: list[dict] = []
    else:
        encontrados = consultar_tarefas(tarefas, **argumentos)
        ferramenta_chamada = True
        log.append(
            {
                "evento": "ferramenta",
                "nome": "consultar_tarefas",
                "argumentos": argumentos,
                "resultados": len(encontrados),
            }
        )
        if encontrados:
            linhas = [
                f"- {t['id']} [{t['status']}] {t['titulo']} (área {t['area']})"
                for t in encontrados
            ]
            resposta = f"{len(encontrados)} tarefa(s) encontrada(s):\n" + "\n".join(linhas)
        else:
            resposta = "Nenhuma tarefa encontrada com esses filtros."
    duracao_ms = round((time.perf_counter() - inicio) * 1000, 3)
    log.append(
        {
            "evento": "fim",
            "ferramenta_chamada": ferramenta_chamada,
            "tokens_saida": tokens_aproximados(resposta),
            "custo_usd": 0.0,
            "custo_motivo": "execução local determinística, sem modelo externo",
            "duracao_ms": duracao_ms,
        }
    )
    return {
        "resposta": resposta,
        "ferramenta_chamada": ferramenta_chamada,
        "encontrados": encontrados,
        "log": log,
    }


def gravar_log(registros: list[dict], caminho: Path) -> None:
    """Acrescenta os registros em JSONL (um evento por linha)."""
    with caminho.open("a", encoding="utf-8") as arquivo:
        for registro in registros:
            arquivo.write(json.dumps(registro, ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Agente de exemplo VTX-183 (1 ferramenta).")
    parser.add_argument("pedido", help='ex.: "quais tarefas estão em andamento?"')
    parser.add_argument("--dados", type=Path, default=DADOS_PADRAO)
    parser.add_argument("--log", type=Path, default=None, help="arquivo JSONL de log")
    args = parser.parse_args(argv)
    resultado = executar(args.pedido, carregar_tarefas(args.dados))
    print(resultado["resposta"])
    fim = resultado["log"][-1]
    print(
        f"[log] ferramenta_chamada={resultado['ferramenta_chamada']} "
        f"tokens_saida={fim['tokens_saida']} custo_usd={fim['custo_usd']} "
        f"duracao_ms={fim['duracao_ms']}"
    )
    if args.log is not None:
        gravar_log(resultado["log"], args.log)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
