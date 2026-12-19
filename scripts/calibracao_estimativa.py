#!/usr/bin/env python3
"""VTX-030: confere a calibração da estimativa do incremento 1 do med-hub.

A estimativa registrada em knowledge/gestao/estimativas.md §3 é de 16 dias
corridos (P85) após o A2 da VTX-197, com aceite de calibração
erro = |real - estimado| ÷ real ≤ 30%. Este script não reestima: a estimativa
fica congelada para a conferência ser honesta, e nenhum parâmetro a altera —
`--estimado` diferente de 16 é recusado, porque ajustar o estimado ao prazo
real transformaria qualquer aceite em "calibrada". Ele lê o `respondido_em`
do A2 da VTX-197 e o status das histórias do incremento (VTX-245, VTX-246,
VTX-247) do backlog e diz, para uma data de referência, se a calibração está
pendente, calibrada, fora da faixa ou vencida sem aceite.

Uso:
    python scripts/calibracao_estimativa.py [--backlog backlog] [--hoje AAAA-MM-DD]
                                            [--aceite AAAA-MM-DD]

Sem `--aceite`, nenhum aceite é inferido do status das histórias: o aceite do
incremento é o registro da retrospectiva, não a conclusão da última história.
Com `--aceite`, as três histórias precisam estar `concluído` no backlog:
aceite registrado antes disso não calibra nada e é recusado. Datas só no
formato canônico AAAA-MM-DD; entrada inválida falha fechado sem ecoar o valor.
O início também é congelado (2026-12-11): diário posterior não move o
`respondido_em` para ajustar o relógio ao aceite, e aceite anterior à
conclusão registrada das histórias (ou com história reaberta na data do
aceite) é recusado, mesmo que o status final seja `concluído`. A data do
diário precisa ser a do nome do arquivo e id variante (caixa, invisível,
separador, homóglifo de outro alfabeto ou forma de compatibilidade
Unicode) de tarefa relevante é recusado: nenhum dos dois esconde uma
reabertura nem retrodata uma conclusão registrada.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import sys
import unicodedata
from datetime import date, timedelta
from fractions import Fraction

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backlog_lib import PADRAO_DIA, carregar, ler_yaml

ESTIMADO_DIAS = 16
INICIO_A2_CONGELADO = date(2026, 12, 11)  # respondido_em do A2 da VTX-197
TOLERANCIA = 0.30
TAREFA_A2 = "VTX-197"
HISTORIAS_INCREMENTO = ("VTX-245", "VTX-246", "VTX-247")
_PADRAO_DATA = re.compile(r"\d{4}-\d{2}-\d{2}")


def _tolerancia_exata(tolerancia: float) -> Fraction:
    """Tolerância como fração exata; recusa bool, texto e fora de (0, 1)."""
    if isinstance(tolerancia, bool) or not isinstance(tolerancia, (int, float)) or not math.isfinite(tolerancia):
        raise ValueError("tolerância deve ser número entre 0 e 1, sem incluir os extremos")
    if not 0 < tolerancia < 1:
        raise ValueError("tolerância deve estar entre 0 e 1, sem incluir os extremos")
    exata = Fraction(tolerancia).limit_denominator(1_000_000)
    if exata in (0, 1):
        # Tolerância extrema mas válida (ex.: 1e-9): a aproximação decimal
        # colapsava para o extremo e recusava entrada dentro de (0, 1).
        exata = Fraction(tolerancia)
    return exata


def _validar_estimado(estimado: int) -> int:
    if type(estimado) is not int or estimado <= 0:
        raise ValueError("estimado deve ser inteiro positivo de dias")
    return estimado


def _validar_data(valor: object, nome: str) -> date:
    """Só `date` puro: `datetime` e texto não entram na conta de dias."""
    if type(valor) is not date:
        raise ValueError(f"{nome} deve ser uma data AAAA-MM-DD")
    return valor


def _parse_data_canonica(valor: object, nome: str) -> date:
    """Data canônica AAAA-MM-DD (ou `date` do YAML); sem ecoar o valor.

    `date.fromisoformat` sozinho aceita formato básico (20261211) e semana
    ISO (2026-W50-5); o registro do backlog é canônico e o resto é recusado.
    """
    if type(valor) is date:
        return valor
    if isinstance(valor, str) and _PADRAO_DATA.fullmatch(valor):
        try:
            parsed = date.fromisoformat(valor)
        except ValueError:
            parsed = None
        if parsed is not None and parsed.isoformat() == valor:
            return parsed
    raise ValueError(f"{nome} deve ser uma data canônica AAAA-MM-DD")


def faixa_calibrada(estimado: int, tolerancia: float = TOLERANCIA) -> tuple[int, int]:
    """Intervalo fechado de dias reais com |real - estimado| ÷ real ≤ tolerância."""
    estimado = _validar_estimado(estimado)
    exata = _tolerancia_exata(tolerancia)
    minimo = Fraction(estimado) / (1 + exata)
    maximo = Fraction(estimado) / (1 - exata)
    # Teto/piso exatos em fração, sem depender de arredondamento binário.
    return -(-minimo.numerator // minimo.denominator), maximo.numerator // maximo.denominator


def avaliar(
    estimado: int,
    inicio: date,
    hoje: date,
    aceite: date | None = None,
    tolerancia: float = TOLERANCIA,
) -> dict:
    """Estado da calibração na data de referência; falha fechado em entrada inválida."""
    estimado = _validar_estimado(estimado)
    exata = _tolerancia_exata(tolerancia)
    minimo, maximo = faixa_calibrada(estimado, tolerancia)
    inicio = _validar_data(inicio, "início (A2)")
    hoje = _validar_data(hoje, "data de referência")
    if aceite is not None:
        aceite = _validar_data(aceite, "aceite")
    if hoje < inicio:
        raise ValueError("data de referência anterior ao início (A2)")
    if aceite is not None and aceite < inicio:
        raise ValueError("aceite anterior ao início (A2)")
    if aceite is not None and aceite > hoje:
        raise ValueError("aceite posterior à data de referência")
    try:
        data_prevista = inicio + timedelta(days=estimado)
        janela_entre = [inicio + timedelta(days=minimo), inicio + timedelta(days=maximo)]
    except OverflowError:
        # Estimado/início extremos estouravam com traceback: recusa limpa.
        raise ValueError("estimado ou datas fora do intervalo representável") from None
    resultado = {
        "estimado_dias": estimado,
        "inicio_a2": inicio.isoformat(),
        "data_prevista": data_prevista.isoformat(),
        "janela_calibrada": {
            "dias_reais": [minimo, maximo],
            "aceite_entre": [d.isoformat() for d in janela_entre],
        },
        "dias_decorridos": (hoje - inicio).days,
        "aceite": aceite.isoformat() if aceite else None,
        "dias_reais": None,
        "erro": None,
        "status": None,
    }
    if aceite is not None:
        real = (aceite - inicio).days
        resultado["dias_reais"] = real
        if real <= 0:
            resultado["status"] = "fora_da_faixa"
            return resultado
        erro = Fraction(abs(real - estimado), real)
        resultado["erro"] = round(float(erro), 4)
        resultado["status"] = "calibrada" if erro <= exata else "fora_da_faixa"
        return resultado
    if resultado["dias_decorridos"] > maximo:
        # Mesmo aceitando hoje, o erro já passaria da tolerância: não é mais
        # pendência de medição, é calibração reprovada aguardando registro.
        resultado["status"] = "vencida_sem_aceite"
    else:
        resultado["status"] = "pendente"
    return resultado


# Homóglifos e substitutos visuais dos caracteres dos ids relevantes
# (VTX-197/245/246/247), por codepoint para não plantar glifo ambíguo no
# código-fonte: grego e cirílico que imitam v/t/x, dígitos de outro
# alfabeto que imitam 4/6/3, símbolos que imitam v/x e leet de dígito.
# Só o esqueleto comparado aos ids relevantes usa o mapa; id exato e id
# de outra tarefa não são afetados.
_CONFUSIVEIS_ID = str.maketrans(
    {
        "\u03bd": "v",  # nu grego
        "\u03c5": "v",  # upsilon grego
        "\u03c4": "t",  # tau grego
        "\u03c7": "x",  # chi grego
        "\u0442": "t",  # te cirílico
        "\u0445": "x",  # ha cirílico
        "\u0443": "v",  # u cirílico
        "\u03b9": "1",  # iota grego
        "\u0456": "1",  # i ucraniano
        "\u0447": "4",  # che cirílico
        "\u0431": "6",  # be cirílico
        "\u0437": "3",  # ze cirílico
        "\u1d20": "v",  # v capital pequeno
        "\u1d1b": "t",  # t capital pequeno
        "\u028b": "v",  # v labiodental
        "\u2228": "v",  # ou lógico
        "\u00d7": "x",  # sinal de multiplicação
        "\u2715": "x",  # x de multiplicação
        "l": "1",
        "i": "1",
        "o": "0",
        "s": "5",
        "z": "2",
        "g": "9",
        "q": "9",
        "a": "4",
    }
)


def _id_normalizado(valor: object) -> str:
    """Esqueleto do id para reconhecer variante de tarefa relevante.

    Sem caixa, separadores nem invisíveis e com compatibilidade Unicode
    desfeita (largura cheia, circulado, negrito matemático, sobrescrito,
    modificador e romano viram a forma comum pelo NFKC), acento removido
    e homóglifo/substituto visual mapeado. Antes, variante homóglifa ou
    de compatibilidade com a história reaberta era ignorada pela
    cronologia e o aceite durante a reabertura devolvia calibrada.
    """
    if not isinstance(valor, str):
        return ""
    texto = unicodedata.normalize("NFKC", valor).casefold()
    texto = texto.translate(_CONFUSIVEIS_ID)
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if c.isalnum() and not unicodedata.combining(c))


def _conferir_registro_bruto(dir_backlog: str) -> None:
    """Mestre e diários crus, antes da mescla do `carregar`.

    A mescla escondia três variantes do mesmo mecanismo: id variante
    (``vtx-245``, invisível, outro separador) com a história reaberta era
    ignorado pela cronologia; diário com ``data`` divergente do nome do
    arquivo retrodatava a conclusão registrada; e ``respondido_em``
    divergente no mestre era mascarado por diário posterior correto.
    """
    relevantes = {TAREFA_A2, *HISTORIAS_INCREMENTO}
    normalizados = {_id_normalizado(tid) for tid in relevantes}

    def conferir_entradas(entradas: object, onde: str) -> None:
        if not isinstance(entradas, list):
            return
        for entrada in entradas:
            if not isinstance(entrada, dict):
                continue
            tid = entrada.get("id")
            if _id_normalizado(tid) in normalizados and tid not in relevantes:
                raise ValueError(f"id variante de tarefa relevante no {onde} do backlog")
            if onde == "mestre" and tid == TAREFA_A2 and "aprovacao" in entrada:
                bloco = entrada["aprovacao"]
                if isinstance(bloco, dict) and "respondido_em" in bloco:
                    respondido = _parse_data_canonica(
                        bloco["respondido_em"], f"{TAREFA_A2} aprovacao.respondido_em"
                    )
                    if respondido != INICIO_A2_CONGELADO:
                        raise ValueError(
                            f"início (A2) congelado em {INICIO_A2_CONGELADO.isoformat()}: "
                            "divergência no mestre não é mascarada por diário posterior"
                        )

    mestre = os.path.join(dir_backlog, "projeto.yaml")
    if os.path.exists(mestre):
        with open(mestre, encoding="utf-8") as f:
            doc = ler_yaml(f) or {}
        if isinstance(doc, dict):
            conferir_entradas(doc.get("tarefas"), "mestre")
    for caminho in sorted(glob.glob(os.path.join(dir_backlog, PADRAO_DIA))):
        with open(caminho, encoding="utf-8") as f:
            doc = ler_yaml(f) or {}
        if not isinstance(doc, dict):
            continue
        if "data" in doc and doc["data"] is not None:
            if str(doc["data"]) != os.path.basename(caminho)[:10]:
                raise ValueError("data do diário divergente do nome do arquivo do backlog")
        conferir_entradas(doc.get("tarefas"), "diário")


def estado_do_backlog(dir_backlog: str, hoje: date, aceite: date | None, estimado: int) -> dict:
    """Conferência sobre o backlog real, com a estimativa congelada imposta."""
    if type(estimado) is not int or estimado != ESTIMADO_DIAS:
        raise ValueError(
            f"estimativa congelada em {ESTIMADO_DIAS} dias corridos: "
            "reestimar destruiria a conferência da VTX-030"
        )
    hoje = _validar_data(hoje, "data de referência")
    if aceite is not None:
        aceite = _validar_data(aceite, "aceite")
    if not isinstance(dir_backlog, str) or not dir_backlog.strip():
        raise ValueError("diretório do backlog vazio")
    try:
        _conferir_registro_bruto(dir_backlog)
    except (OSError, KeyError, TypeError, AttributeError, UnicodeDecodeError, yaml.YAMLError):
        raise ValueError("backlog ilegível ou inválido") from None
    try:
        projeto, dias = carregar(dir_backlog)
    except (OSError, KeyError, TypeError, AttributeError, UnicodeDecodeError, ValueError, yaml.YAMLError):
        # YAML malformado ou estrutura inesperada: recusa sem ecoar conteúdo.
        raise ValueError("backlog ilegível ou inválido") from None
    tarefas = projeto.get("tarefas") if isinstance(projeto, dict) else None
    if not isinstance(tarefas, list):
        raise ValueError("backlog sem lista de tarefas")
    por_id: dict[str, dict] = {}
    for tarefa in tarefas:
        if not isinstance(tarefa, dict) or not isinstance(tarefa.get("id"), str):
            raise ValueError("tarefa do backlog sem id textual")
        if tarefa["id"] in por_id:
            # Duplicado sobrescreveria início/status em silêncio (o último
            # vencia): o relógio da calibração não pode depender da ordem.
            raise ValueError("id de tarefa duplicado no backlog")
        por_id[tarefa["id"]] = tarefa
    # Duplicado no mesmo diário também sobrescrevia em silêncio: o
    # `carregar` aplica as entradas do dia em ordem e a última vencia,
    # inclusive movendo o `respondido_em` da VTX-197. Uma entrada por
    # tarefa relevante por dia, como no mestre.
    relevantes = {TAREFA_A2, *HISTORIAS_INCREMENTO}
    # Cronologia registrada das histórias e do A2: o `carregar` mescla os
    # diários em ordem e o mais recente prevalece, então um diário posterior
    # movia o `respondido_em` (relógio ajustado ao aceite) e um aceite
    # anterior à conclusão só aparecia como `concluído` no status final.
    historico: dict[str, list[tuple[date, str]]] = {tid: [] for tid in HISTORIAS_INCREMENTO}
    for dia in dias:
        vistos: set[str] = set()
        for entrada in dia.get("tarefas") or []:
            if isinstance(entrada, dict) and entrada.get("id") in relevantes:
                if entrada["id"] in vistos:
                    raise ValueError("id de tarefa duplicado no diário do backlog")
                vistos.add(entrada["id"])
                data_dia = _parse_data_canonica(dia.get("data"), "data do diário do backlog")
                if entrada["id"] == TAREFA_A2 and "aprovacao" in entrada:
                    bloco = entrada["aprovacao"]
                    if not isinstance(bloco, dict):
                        raise ValueError(f"{TAREFA_A2} com aprovacao inválida no diário")
                    if "respondido_em" in bloco:
                        respondido = _parse_data_canonica(
                            bloco["respondido_em"], f"{TAREFA_A2} aprovacao.respondido_em"
                        )
                        if respondido != INICIO_A2_CONGELADO:
                            raise ValueError(
                                "início (A2) congelado em "
                                f"{INICIO_A2_CONGELADO.isoformat()}: diário não move o relógio "
                                "da conferência da VTX-030"
                            )
                if entrada["id"] in historico:
                    status = entrada.get("status")
                    historico[entrada["id"]].append(
                        (data_dia, status.strip().lower() if isinstance(status, str) else "")
                    )
    tarefa_a2 = por_id.get(TAREFA_A2)
    if tarefa_a2 is None:
        raise ValueError(f"{TAREFA_A2} não encontrada no backlog")
    aprovacao = tarefa_a2.get("aprovacao")
    if not isinstance(aprovacao, dict) or not aprovacao.get("respondido_em"):
        raise ValueError(f"{TAREFA_A2} sem aprovacao.respondido_em: o relógio da estimativa não começou")
    inicio = _parse_data_canonica(aprovacao["respondido_em"], f"{TAREFA_A2} aprovacao.respondido_em")
    if inicio != INICIO_A2_CONGELADO:
        raise ValueError(
            f"início (A2) congelado em {INICIO_A2_CONGELADO.isoformat()}: "
            "mover o relógio destruiria a conferência da VTX-030"
        )
    historias = {}
    for tid in HISTORIAS_INCREMENTO:
        if tid not in por_id:
            raise ValueError(f"{tid} não encontrada no backlog")
        historias[tid] = por_id[tid].get("status")
    if aceite is not None:
        abertas = [tid for tid, status in historias.items() if status != "concluído"]
        if abertas:
            # Sem ecoar o status registrado: só os ids das histórias abertas.
            raise ValueError(
                "aceite sem histórias do incremento concluídas: " + ", ".join(abertas)
            )
        # Aceite não antecede a conclusão registrada nem cai em reabertura:
        # o status final `concluído` não prova que estava concluída no aceite.
        for tid, registros in historico.items():
            if not registros:
                continue
            por_data: dict[date, set[str]] = {}
            for data_dia, status in registros:
                por_data.setdefault(data_dia, set()).add(status)
            if any(len(statuses) > 1 for statuses in por_data.values()):
                raise ValueError(
                    "cronologia ambígua das histórias do incremento: "
                    f"status conflitantes no mesmo dia para {tid}"
                )
            na_data = [status for data_dia, status in registros if data_dia <= aceite]
            primeira_conclusao = next(
                (data_dia for data_dia, status in registros if status == "concluído"), None
            )
            if (na_data and na_data[-1] != "concluído") or (
                primeira_conclusao is not None and primeira_conclusao > aceite
            ):
                raise ValueError(
                    "aceite anterior à conclusão registrada das histórias "
                    f"do incremento: {tid}"
                )
    resultado = avaliar(estimado, inicio, hoje, aceite)
    resultado["historias_incremento"] = historias
    resultado["incremento_aceito"] = aceite is not None
    return resultado


class _ParserSemEco(argparse.ArgumentParser):
    """Erro de argumento sem ecoar o valor recebido (ex.: --estimado texto)."""

    def error(self, message: str) -> None:
        print("erro: argumentos inválidos (use --help)", file=sys.stderr)
        raise SystemExit(2)


def main(argv: list[str] | None = None) -> int:
    parser = _ParserSemEco(description=__doc__)
    parser.add_argument("--backlog", default="backlog", help="diretório do backlog (padrão: backlog)")
    parser.add_argument("--hoje", help="data de referência AAAA-MM-DD (padrão: hoje)")
    parser.add_argument("--aceite", help="data do aceite do incremento registrada na retrospectiva")
    parser.add_argument(
        "--estimado",
        type=int,
        default=ESTIMADO_DIAS,
        help="estimativa congelada em dias corridos (só 16; outro valor é recusado)",
    )
    args = parser.parse_args(argv)
    try:
        # Valor vazio explícito é entrada inválida, não ausência do parâmetro:
        # `--aceite ""` era ignorado e devolvia pendente com código 0.
        hoje = _parse_data_canonica(args.hoje, "--hoje") if args.hoje is not None else date.today()
        aceite = _parse_data_canonica(args.aceite, "--aceite") if args.aceite is not None else None
        resultado = estado_do_backlog(args.backlog, hoje, aceite, args.estimado)
    except ValueError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
