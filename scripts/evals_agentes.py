"""Evals da operação de agentes (VTX-254): valida o registro por PR e calcula a linha de base.

O registro versionado vive em ``knowledge/processos/evals-agentes-registro.yaml``
e o método (fórmulas, fontes, janela e tratamento de ausências) em
``knowledge/processos/evals-agentes.md``. Este script é somente leitura:
lê o registro, recusa caso inválido (fail-closed) e imprime o resumo
reproduzível em Markdown. Ausência nunca vira zero: campo ``null`` sai do
denominador da métrica correspondente e é contado como não observado.
"""
from __future__ import annotations

import argparse
import statistics
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

REGISTRO_PADRAO = Path("knowledge/processos/evals-agentes-registro.yaml")

VEREDITOS = {
    "aprovado",
    "aprovado_parcial",
    "reprovado",
    "parecer_sem_veredito_explicito",
    "sem_veredito_registrado",
}

CAMPOS_OBRIGATORIOS = (
    "pr",
    "tarefa",
    "titulo",
    "aberto_em",
    "mesclado_em",
    "commits",
    "arquivos",
    "rodadas_veredito",
    "veredito_final",
    "sincronizacoes",
    "commits_correcao",
    "ci_final",
    "handoff_incompleto",
    "reabertura_observada",
)

CONTADORES = (
    "commits",
    "arquivos",
    "rodadas_veredito",
    "sincronizacoes",
    "commits_correcao",
)


class RegistroInvalido(ValueError):
    """Registro de evals fora do contrato; nenhum resumo é calculado."""


def _instante(valor: Any, campo: str, pr: Any) -> datetime:
    if not isinstance(valor, str):
        raise RegistroInvalido(f"PR {pr}: {campo} deve ser texto ISO 8601")
    try:
        instante = datetime.fromisoformat(valor.replace("Z", "+00:00"))
    except ValueError as erro:
        raise RegistroInvalido(f"PR {pr}: {campo} inválido: {valor!r}") from erro
    if instante.tzinfo is None:
        raise RegistroInvalido(f"PR {pr}: {campo} sem fuso horário: {valor!r}")
    return instante


def validar_casos(casos: Any) -> list[dict[str, Any]]:
    """Valida a lista de casos do registro e devolve os casos normalizados."""
    if not isinstance(casos, list) or not casos:
        raise RegistroInvalido("registro sem casos: 'casos' deve ser lista não vazia")
    vistos: set[int] = set()
    for caso in casos:
        if not isinstance(caso, dict):
            raise RegistroInvalido("caso do registro não é um mapa")
        pr = caso.get("pr")
        for campo in CAMPOS_OBRIGATORIOS:
            if campo not in caso:
                raise RegistroInvalido(f"PR {pr}: campo obrigatório ausente: {campo}")
        if not isinstance(pr, int) or isinstance(pr, bool) or pr < 1:
            raise RegistroInvalido(f"pr inválido: {pr!r}")
        if pr in vistos:
            raise RegistroInvalido(f"PR {pr} duplicado no registro")
        vistos.add(pr)
        if caso["veredito_final"] not in VEREDITOS:
            raise RegistroInvalido(
                f"PR {pr}: veredito_final fora do vocabulário: {caso['veredito_final']!r}"
            )
        for campo in CONTADORES:
            valor = caso[campo]
            if not isinstance(valor, int) or isinstance(valor, bool) or valor < 0:
                raise RegistroInvalido(f"PR {pr}: {campo} deve ser inteiro >= 0")
        if caso["sincronizacoes"] + caso["commits_correcao"] > caso["commits"]:
            raise RegistroInvalido(
                f"PR {pr}: sincronizações + correções excedem o total de commits"
            )
        for campo in ("handoff_incompleto", "reabertura_observada"):
            if caso[campo] is not None and not isinstance(caso[campo], bool):
                raise RegistroInvalido(f"PR {pr}: {campo} deve ser true, false ou null")
        aberto = _instante(caso["aberto_em"], "aberto_em", pr)
        mesclado = _instante(caso["mesclado_em"], "mesclado_em", pr)
        if mesclado < aberto:
            raise RegistroInvalido(f"PR {pr}: mesclado_em anterior a aberto_em")
        ci = caso["ci_final"]
        partes = ci.split("/") if isinstance(ci, str) else []
        if len(partes) != 2 or not all(parte.isdigit() for parte in partes):
            raise RegistroInvalido(f"PR {pr}: ci_final deve ter formato 'verdes/total'")
        verdes, total = int(partes[0]), int(partes[1])
        if total < 1 or verdes > total:
            raise RegistroInvalido(f"PR {pr}: ci_final inconsistente: {ci!r}")
    return casos


def carregar_registro(caminho: Path = REGISTRO_PADRAO) -> dict[str, Any]:
    """Lê e valida o registro YAML; erro de leitura também é fail-closed."""
    try:
        dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as erro:
        raise RegistroInvalido(f"não foi possível ler {caminho}: {erro}") from erro
    if not isinstance(dados, dict):
        raise RegistroInvalido("registro deve ser um mapa YAML")
    if dados.get("versao") != 1:
        raise RegistroInvalido(f"versao do registro não suportada: {dados.get('versao')!r}")
    validar_casos(dados.get("casos"))
    return dados


def _taxa(numerador: int, denominador: int) -> float | None:
    return numerador / denominador if denominador else None


def resumir(casos: list[dict[str, Any]]) -> dict[str, Any]:
    """Calcula a linha de base; ``null`` sai do denominador, nunca vira zero."""
    validar_casos(casos)
    tempos_h = [
        (
            _instante(caso["mesclado_em"], "mesclado_em", caso["pr"])
            - _instante(caso["aberto_em"], "aberto_em", caso["pr"])
        ).total_seconds()
        / 3600
        for caso in casos
    ]
    handoff_observados = [c for c in casos if c["handoff_incompleto"] is not None]
    reabertura_observados = [c for c in casos if c["reabertura_observada"] is not None]
    return {
        "casos": len(casos),
        "tempo_abertura_merge_h_mediana": statistics.median(tempos_h),
        "tempo_abertura_merge_h_min": min(tempos_h),
        "tempo_abertura_merge_h_max": max(tempos_h),
        "commits_mediana": statistics.median([c["commits"] for c in casos]),
        "commits_total": sum(c["commits"] for c in casos),
        "sincronizacoes_total": sum(c["sincronizacoes"] for c in casos),
        "commits_correcao_total": sum(c["commits_correcao"] for c in casos),
        "retrabalho_por_pr": (
            sum(c["sincronizacoes"] + c["commits_correcao"] for c in casos) / len(casos)
        ),
        "prs_rodada_extra": sum(1 for c in casos if c["rodadas_veredito"] > 1),
        "taxa_rodada_extra": _taxa(
            sum(1 for c in casos if c["rodadas_veredito"] > 1), len(casos)
        ),
        "aprovados": sum(1 for c in casos if c["veredito_final"] == "aprovado"),
        "aprovados_parciais": sum(
            1 for c in casos if c["veredito_final"] == "aprovado_parcial"
        ),
        "sem_veredito_explicito": sum(
            1
            for c in casos
            if c["veredito_final"]
            in {"parecer_sem_veredito_explicito", "sem_veredito_registrado"}
        ),
        "ci_final_verde": sum(
            1
            for c in casos
            if c["ci_final"].split("/")[0] == c["ci_final"].split("/")[1]
        ),
        "handoff_incompleto": sum(1 for c in handoff_observados if c["handoff_incompleto"]),
        "handoff_observados": len(handoff_observados),
        "taxa_handoff_incompleto": _taxa(
            sum(1 for c in handoff_observados if c["handoff_incompleto"]),
            len(handoff_observados),
        ),
        "reaberturas": sum(1 for c in reabertura_observados if c["reabertura_observada"]),
        "reabertura_observados": len(reabertura_observados),
        "taxa_reabertura": _taxa(
            sum(1 for c in reabertura_observados if c["reabertura_observada"]),
            len(reabertura_observados),
        ),
    }


def _percentual(taxa: float | None) -> str:
    if taxa is None:
        return "não observável"
    return f"{taxa * 100:.1f}%".replace(".", ",")


def _numero(valor: float, casas: int = 2) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def formatar_resumo(resumo: dict[str, Any]) -> str:
    """Renderiza o resumo como tabela Markdown estável para evidência."""
    linhas = [
        "| Métrica | Linha de base |",
        "|---|---|",
        f"| Casos (PRs mesclados) | {resumo['casos']} |",
        (
            "| Tempo abertura→merge (mediana; mín–máx) | "
            f"{_numero(resumo['tempo_abertura_merge_h_mediana'])} h; "
            f"{_numero(resumo['tempo_abertura_merge_h_min'])}–"
            f"{_numero(resumo['tempo_abertura_merge_h_max'])} h |"
        ),
        (
            "| Commits por PR (mediana; total) | "
            f"{_numero(resumo['commits_mediana'], 1)}; {resumo['commits_total']} |"
        ),
        (
            "| Retrabalho atribuível por PR (sincronizações + correções) | "
            f"{_numero(resumo['retrabalho_por_pr'])} commits/PR "
            f"({resumo['sincronizacoes_total']} sincronizações, "
            f"{resumo['commits_correcao_total']} correções) |"
        ),
        (
            "| PRs com rodada extra de veredito | "
            f"{resumo['prs_rodada_extra']}/{resumo['casos']} "
            f"({_percentual(resumo['taxa_rodada_extra'])}) |"
        ),
        (
            "| Veredito final | "
            f"{resumo['aprovados']} aprovados, "
            f"{resumo['aprovados_parciais']} aprovados parciais, "
            f"{resumo['sem_veredito_explicito']} sem veredito explícito |"
        ),
        (
            "| CI final verde na HEAD mesclada | "
            f"{resumo['ci_final_verde']}/{resumo['casos']} |"
        ),
        (
            "| Handoff incompleto | "
            f"{resumo['handoff_incompleto']}/{resumo['handoff_observados']} "
            f"({_percentual(resumo['taxa_handoff_incompleto'])}) |"
        ),
        (
            "| Reabertura observada | "
            f"{resumo['reaberturas']}/{resumo['reabertura_observados']} "
            f"({_percentual(resumo['taxa_reabertura'])}) |"
        ),
    ]
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--registro",
        type=Path,
        default=REGISTRO_PADRAO,
        help="caminho do registro de evals por PR (YAML)",
    )
    args = parser.parse_args(argv)
    try:
        registro = carregar_registro(args.registro)
    except RegistroInvalido as erro:
        print(f"registro inválido: {erro}", file=sys.stderr)
        return 1
    print(formatar_resumo(resumir(registro["casos"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
