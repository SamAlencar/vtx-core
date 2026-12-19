#!/usr/bin/env python3
"""VTX-186: medição A/B determinística do mapa Trail-code (graft).

Protocolo (mesmo ponto de chegada nos dois braços: localizar a definição
do símbolo-alvo e obter contexto suficiente para usá-la):

- Sem mapa: 1 busca textual pelo símbolo no corpus (saída conta como
  tokens devolvidos ao agente) + leitura integral dos arquivos cuja
  linha de definição aparece na busca. A seleção do alvo entre
  candidatos usa o gabarito nos dois braços (sem mapa: lê integral
  só o arquivo esperado entre os candidatos com definição; com
  mapa: skeleton só do esperado entre os citados), para o custo
  medido ser o de chegar ao alvo certo, sem penalizar um braço
  pela ambiguidade do símbolo. Se o esperado não está entre os
  candidatos, o braço lê todos eles e falha.
- Com mapa: 1 ``graft ask`` com a pergunta em linguagem natural; se o
  arquivo esperado aparece citado na saída, 1 ``graft skeleton`` dele.
  Se não aparece, o braço paga o fallback completo do protocolo sem
  mapa (somado às chamadas/tokens) e a pergunta é marcada ``fallback``.
- O ``graft build`` inicial é 1 chamada amortizada, reportada à parte
  (não entra no total por pergunta).
- Tokens aproximados = caracteres / 4, arredondado, como no piloto
  VTX-135. Conta tudo o que volta ao contexto do agente em cada chamada.

Limites: não é um agente de LLM real; é o custo de contexto de um
protocolo fixo e reproduzível. Não roda ``init`` nem ``build --deep``,
não usa rede nem modelo; o graft roda com ``DO_NOT_TRACK=1``.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# (pergunta em linguagem natural, símbolo-alvo, arquivo esperado)
PERGUNTAS = [
    (
        "onde o backlog mestre e os diários são carregados e mesclados",
        "carregar",
        "scripts/backlog_lib.py",
    ),
    (
        "onde o backlog é validado contra o schema",
        "validar",
        "scripts/validar_backlog.py",
    ),
    (
        "onde o conteúdo do roadmap é gerado",
        "gerar_conteudo",
        "scripts/gerar_roadmap.py",
    ),
    (
        "onde o painel público é verificado contra o backlog",
        "verificar",
        "scripts/verificar_painel.py",
    ),
    (
        "onde código é executado na sandbox com limites",
        "executar",
        "scripts/sandbox_codigo.py",
    ),
    # Pergunta do antigo gerador de previsão substituída em 2026-12-19
    # (Samuel mandou excluir o gerador); a medição histórica da VTX-186
    # fica no exemplo versionado e não é comparável linha a linha.
    (
        "onde o evento de frequência de acesso é montado",
        "montar_evento",
        "scripts/registrar_uso_acesso.py",
    ),
    (
        "onde os documentos do catálogo de recursos são validados",
        "validar_documentos",
        "scripts/validar_catalogo.py",
    ),
    (
        "onde as dependências de uma tarefa são conferidas para "
        "escolher a próxima",
        "_deps_ok",
        "scripts/proxima_tarefa.py",
    ),
]


def tokens(texto: str) -> int:
    """Tokens aproximados: 1 token ≈ 4 caracteres (convenção do piloto)."""
    return round(len(texto) / 4)


def arquivos_corpus(corpus: Path) -> list[Path]:
    return sorted(
        p for p in corpus.rglob("*.py") if "node_modules" not in p.parts
    )


def _rel(corpus: Path, caminho: Path) -> str:
    return caminho.relative_to(corpus).as_posix()


def sem_mapa(corpus: Path, simbolo: str, esperado: str) -> dict:
    """Braço sem mapa: busca textual + leituras integrais até a definição."""
    padrao = re.compile(rf"\b{re.escape(simbolo)}\b")
    definicao = re.compile(
        rf"^\s*(?:async\s+def|def|class)\s+{re.escape(simbolo)}\b",
        re.MULTILINE,
    )
    linhas_busca: list[str] = []
    ocorrencias: dict[str, int] = {}
    textos: dict[str, str] = {}
    for caminho in arquivos_corpus(corpus):
        texto = caminho.read_text(encoding="utf-8", errors="replace")
        rel = _rel(corpus, caminho)
        textos[rel] = texto
        for numero, linha in enumerate(texto.splitlines(), start=1):
            achados = len(padrao.findall(linha))
            if achados:
                ocorrencias[rel] = ocorrencias.get(rel, 0) + achados
                linhas_busca.append(f"{rel}:{numero}:{linha}")
    saida_busca = "\n".join(linhas_busca)
    chamadas = 1  # a busca textual
    total_tokens = tokens(saida_busca)
    # A saída da busca já mostra a linha da definição: o agente lê só
    # os arquivos candidatos com definição, até o esperado.
    candidatos = sorted(
        (rel for rel in ocorrencias if definicao.search(textos[rel])),
        key=lambda rel: (-ocorrencias[rel], rel),
    )
    # Seleção pelo gabarito, simétrica ao braço com mapa: lê integral
    # só o esperado se ele está entre os candidatos com definição.
    lidos = [esperado] if esperado in candidatos else candidatos
    achou = esperado if esperado in candidatos else None
    for rel in lidos:
        chamadas += 1
        total_tokens += tokens(textos[rel])
    return {
        "chamadas": chamadas,
        "tokens": total_tokens,
        "tokens_busca": tokens(saida_busca),
        "arquivos_lidos": lidos,
        "candidatos_definicao": candidatos,
        "arquivo_definicao": achou,
        "sucesso": achou == esperado,
    }


def _rodar_graft(graft: str, args: list[str]) -> str:
    env = dict(os.environ, DO_NOT_TRACK="1")
    resultado = subprocess.run(
        [graft, *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=300,
        check=False,
    )
    # Só stdout entra no contexto medido (como no piloto VTX-135);
    # avisos em stderr (ex.: nova versão) ficam fora da conta.
    return resultado.stdout


def com_mapa(
    graft: str, corpus: Path, pergunta: str, simbolo: str, esperado: str
) -> dict:
    """Braço com mapa: ask + skeleton; fallback sem mapa se o ask erra."""
    saida_ask = _rodar_graft(graft, ["ask", pergunta, str(corpus)])
    citados = sorted(
        {
            m.group(0)
            for m in re.finditer(r"[\w./-]+\.py\b", saida_ask)
        }
    )
    chamadas = 1
    total_tokens = tokens(saida_ask)
    if esperado in citados:
        skeleton = _rodar_graft(
            graft, ["skeleton", esperado, str(corpus)]
        )
        chamadas += 1
        total_tokens += tokens(skeleton)
        return {
            "chamadas": chamadas,
            "tokens": total_tokens,
            "tokens_ask": tokens(saida_ask),
            "arquivos_citados": citados,
            "fallback": False,
            "sucesso": True,
        }
    reserva = sem_mapa(corpus, simbolo, esperado)
    return {
        "chamadas": chamadas + reserva["chamadas"],
        "tokens": total_tokens + reserva["tokens"],
        "tokens_ask": tokens(saida_ask),
        "arquivos_citados": citados,
        "fallback": True,
        "sucesso": reserva["sucesso"],
    }


def agregado_skeleton(graft: str, corpus: Path) -> dict:
    """Skeleton vs arquivo completo em todo o corpus (1 chamada/arquivo)."""
    linhas = []
    for caminho in arquivos_corpus(corpus):
        rel = _rel(corpus, caminho)
        completo = caminho.read_text(encoding="utf-8", errors="replace")
        skeleton = _rodar_graft(graft, ["skeleton", rel, str(corpus)])
        linhas.append(
            {
                "arquivo": rel,
                "tokens_completo": tokens(completo),
                "tokens_skeleton": tokens(skeleton),
            }
        )
    total_completo = sum(item["tokens_completo"] for item in linhas)
    total_skeleton = sum(item["tokens_skeleton"] for item in linhas)
    razoes = sorted(
        item["tokens_skeleton"] / item["tokens_completo"]
        for item in linhas
        if item["tokens_completo"]
    )
    mediana = razoes[len(razoes) // 2] if razoes else None
    return {
        "arquivos": len(linhas),
        "chamadas_por_braco": len(linhas),
        "tokens_completo": total_completo,
        "tokens_skeleton": total_skeleton,
        "razao_total": (
            round(total_skeleton / total_completo, 4)
            if total_completo
            else None
        ),
        "razao_mediana_por_arquivo": (
            round(mediana, 4) if mediana is not None else None
        ),
        "detalhe": linhas,
    }


def medir(graft: str, corpus: Path, perguntas=PERGUNTAS) -> dict:
    inicio = time.monotonic()
    saida_build = _rodar_graft(graft, ["build", str(corpus)])
    tempo_build = round(time.monotonic() - inicio, 2)
    linhas = []
    for pergunta, simbolo, esperado in perguntas:
        linhas.append(
            {
                "pergunta": pergunta,
                "simbolo": simbolo,
                "esperado": esperado,
                "sem_mapa": sem_mapa(corpus, simbolo, esperado),
                "com_mapa": com_mapa(
                    graft, corpus, pergunta, simbolo, esperado
                ),
            }
        )

    def soma(braco: str, campo: str) -> int:
        return sum(item[braco][campo] for item in linhas)

    def sucessos(braco: str) -> int:
        return sum(1 for item in linhas if item[braco]["sucesso"])

    return {
        "build": {
            "chamadas": 1,
            "tempo_s": tempo_build,
            "tokens_saida": tokens(saida_build),
            "resumo": [
                linha.strip()
                for linha in saida_build.splitlines()
                if "wiring:" in linha or "parsed:" in linha
            ],
        },
        "perguntas": linhas,
        "totais": {
            "perguntas": len(linhas),
            "sem_mapa": {
                "chamadas": soma("sem_mapa", "chamadas"),
                "tokens": soma("sem_mapa", "tokens"),
                "sucessos": sucessos("sem_mapa"),
            },
            "com_mapa": {
                "chamadas": soma("com_mapa", "chamadas"),
                "tokens": soma("com_mapa", "tokens"),
                "sucessos": sucessos("com_mapa"),
                "fallbacks": sum(
                    1 for item in linhas if item["com_mapa"]["fallback"]
                ),
            },
        },
        "skeleton_agregado": agregado_skeleton(graft, corpus),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graft", required=True, help="caminho do graft")
    parser.add_argument(
        "--corpus",
        required=True,
        help="diretório do corpus (ex.: cópia com scripts/*.py)",
    )
    parser.add_argument("--saida", help="arquivo JSON de saída")
    args = parser.parse_args(argv)
    resultado = medir(args.graft, Path(args.corpus))
    texto = json.dumps(resultado, ensure_ascii=False, indent=2)
    if args.saida:
        Path(args.saida).write_text(texto + "\n", encoding="utf-8")
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
