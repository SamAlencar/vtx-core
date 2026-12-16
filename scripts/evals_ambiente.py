"""VTX-275: evals de ambiente com agente e contexto limitados.

Mede, por ablação determinística, o contexto inicial com e sem os artefatos
de ambiente (cartão de partida, pacote de contexto, INDEX roteável e golden
paths): bytes UTF-8 (teto conservador de tokens em tokenizadores
byte-level), arquivos abertos e cobertura de sinais obrigatórios.

Não mede sucesso real de agente, tokens reais, retrabalho nem violações
ocorridas: esses campos são "não medido" até haver registro por PR
(VTX-254) e golden paths completos (VTX-268). Somente leitura.

Uso: python scripts/evals_ambiente.py [--json]
"""
import contextlib
import io
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "knowledge" / "processos" / "evals-ambiente-registro.json"
ORCAMENTO_BYTES = 8000

SINAIS = {
    "aceite": r"aceite",
    "papel": r"papel",
    "verificacao": r"verifica[çc][ãa]o",
    "a2": r"\bA2\b",
    "revisao_independente": r"revis[ãa]o independente|revisor independente|veredito",
}


def medir(textos):
    """Métricas de um contexto inicial formado por textos nomeados."""
    junto = "\n".join(textos.values())
    sinais = {
        nome: bool(re.search(padrao, junto, re.IGNORECASE))
        for nome, padrao in SINAIS.items()
    }
    bytes_total = sum(len(t.encode("utf-8")) for t in textos.values())
    return {
        "bytes": bytes_total,
        "arquivos_abertos": len(textos),
        "sinais": sinais,
        "cobertura": sum(sinais.values()),
        "sucesso_proxy": sum(sinais.values()) == len(SINAIS)
        and bytes_total <= ORCAMENTO_BYTES,
    }


def _ler(raiz, caminho):
    return (raiz / caminho).read_text(encoding="utf-8")


def _pacote(raiz, tarefa_id):
    sys.path.insert(0, str(raiz / "scripts"))
    from pacote_contexto import main

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        main(["pacote_contexto.py", tarefa_id])
    return buf.getvalue()


def condicoes(raiz, tarefa_id):
    """Quatro condições de ablação para uma tarefa real do backlog."""
    cartao = _ler(raiz, "knowledge/processos/cartao-de-partida.md")
    base = {"cartao-de-partida.md": cartao, "pacote": _pacote(raiz, tarefa_id)}
    return {
        "sem_artefatos": medir({
            "AGENTS.md": _ler(raiz, "AGENTS.md"),
            "backlog/projeto.yaml": _ler(raiz, "backlog/projeto.yaml"),
        }),
        "cartao_pacote": medir(base),
        "cartao_pacote_index": medir(
            {**base, "knowledge/INDEX.md": _ler(raiz, "knowledge/INDEX.md")}
        ),
        "cartao_pacote_golden": medir({
            **base,
            "knowledge/engenharia/golden-paths.md": _ler(
                raiz, "knowledge/engenharia/golden-paths.md"
            ),
        }),
    }


def decidir(resultados):
    """Regra de decisão registrada: artefato sem sinal exclusivo em nenhum
    cenário e com custo de bytes sai do contexto inicial padrão e fica sob
    demanda. Sinal exclusivo em um único cenário já basta para manter."""
    decisoes = []
    for nome, rotulo in (
        ("cartao_pacote_index", "INDEX inteiro"),
        ("cartao_pacote_golden", "golden paths inteiro"),
    ):
        exclusivos = set()
        custos = set()
        for cenario in resultados.values():
            base = cenario["cartao_pacote"]
            extra = cenario[nome]
            exclusivos.update(
                s for s, presente in extra["sinais"].items()
                if presente and not base["sinais"][s]
            )
            custos.add(extra["bytes"] - base["bytes"])
        if resultados and not exclusivos and min(custos) > 0:
            decisoes.append(
                f"{rotulo}: fora do contexto inicial padrão "
                f"(+{max(custos)} bytes, "
                "0 sinais exclusivos); abrir só trecho roteado sob demanda"
            )
    return sorted(decisoes)


def avaliar(raiz=RAIZ):
    registro = json.loads(
        (raiz / "knowledge/processos/evals-ambiente-registro.json").read_text(
            encoding="utf-8"
        )
    )
    resultados = {
        cenario["tarefa"]: condicoes(raiz, cenario["tarefa"])
        for cenario in registro["cenarios"]
    }
    return {
        "base": registro["base"],
        "orcamento_bytes": ORCAMENTO_BYTES,
        "resultados": resultados,
        "decisoes": decidir(resultados),
        "nao_medidos": registro["nao_medidos"],
    }


def main(argv):
    relatorio = avaliar()
    if "--json" in argv:
        print(json.dumps(relatorio, ensure_ascii=False, indent=2))
        return 0
    for tarefa, cenario in relatorio["resultados"].items():
        for nome, metrica in cenario.items():
            print(
                f"{tarefa} {nome}: {metrica['bytes']} bytes, "
                f"{metrica['arquivos_abertos']} arquivos, "
                f"cobertura {metrica['cobertura']}/5, "
                f"sucesso_proxy={metrica['sucesso_proxy']}"
            )
    for decisao in relatorio["decisoes"]:
        print(f"decisão: {decisao}")
    for campo in relatorio["nao_medidos"]:
        print(f"não medido: {campo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
