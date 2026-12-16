"""Política pura de privacidade em IA (VTX-150).

Fail-closed: dado pessoal só sai para provedor com checklist completo e
vigente (não treino, retenção zero aprovada, DPA, transferência
internacional com mecanismo, subprocessadores listados e revisão datada).
Dado sensível nunca vai ao prompt. A minimização redige padrões
identificadores e devolve só tipo e contagem dos achados, nunca o valor.
Sem rede, sem provedor e sem dado real: quem chama decide a classe do
dado e fornece o registro do provedor já conferido contra a fonte.
"""

from __future__ import annotations

import re
from datetime import date, timedelta

CLASSES = ("sintetico", "pessoal", "sensivel")
MECANISMOS_TRANSFERENCIA = (
    "adequacao-anpd",
    "clausulas-padrao-anpd",
    "sem-transferencia",
)
VALIDADE_REVISAO_DIAS = 180

CAMPOS_OBRIGATORIOS = (
    "provedor",
    "modelo",
    "endpoint",
    "nao_treina",
    "retencao_zero_aprovada",
    "retencao_dias",
    "dpa_assinado",
    "mecanismo_transferencia",
    "subprocessadores",
    "regiao",
    "exclusao_solicitavel",
    "byok",
    "fonte",
    "revisado_em",
)

_CAMPOS_TEXTO = ("provedor", "modelo", "endpoint", "regiao", "fonte")

_PADROES = (
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    # Telefone antes do CPF puro: celular sem máscara tem 11 dígitos.
    (
        "telefone",
        re.compile(r"\(?\b\d{2}\)?\s?9?\d{4}-\d{4}\b|\b\d{2}9\d{8}\b"),
    ),
    ("cartao", re.compile(r"\b(?:\d{4}[ -]?){3}\d{4}\b")),
    # CPF com ou sem pontuação; 11 dígitos restantes são tratados como
    # identificador e redigidos (fail-closed, mesmo com falso positivo).
    ("cpf", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b")),
)


def minimizar_prompt(texto: str) -> tuple[str, dict[str, int]]:
    """Redige identificadores conhecidos; achados só com tipo e contagem."""
    if not isinstance(texto, str):
        raise TypeError("texto deve ser str")
    achados: dict[str, int] = {}
    redigido = texto
    for tipo, padrao in _PADROES:
        redigido, quantidade = padrao.subn(f"[{tipo.upper()}]", redigido)
        if quantidade:
            achados[tipo] = quantidade
    return redigido, achados


def pendencias_provedor(registro: dict, hoje: date) -> list[str]:
    """Lista o que falta no checklist do provedor; vazia = aprovado."""
    if not isinstance(registro, dict):
        return ["registro ausente ou inválido"]
    pendencias = [
        f"campo obrigatório ausente: {campo}"
        for campo in CAMPOS_OBRIGATORIOS
        if campo not in registro or registro[campo] in (None, "")
    ]
    if pendencias:
        return pendencias
    for campo in _CAMPOS_TEXTO:
        valor = registro[campo]
        if not isinstance(valor, str) or not valor.strip():
            pendencias.append(f"campo de texto vazio ou inválido: {campo}")
    if registro["nao_treina"] is not True:
        pendencias.append("não treino não confirmado por contrato/fonte")
    if registro["retencao_zero_aprovada"] is not True:
        pendencias.append("retenção zero (ZDR) não aprovada pelo provedor")
    retencao = registro["retencao_dias"]
    if type(retencao) is not int or retencao != 0:
        pendencias.append("retenção declarada diferente de zero dias")
    if registro["dpa_assinado"] is not True:
        pendencias.append("DPA não assinado")
    if registro["mecanismo_transferencia"] not in MECANISMOS_TRANSFERENCIA:
        pendencias.append("mecanismo de transferência internacional inválido")
    subprocessadores = registro["subprocessadores"]
    if not isinstance(subprocessadores, list) or any(
        not isinstance(item, str) or not item.strip()
        for item in subprocessadores
    ):
        pendencias.append(
            "subprocessadores devem ser lista de nomes (vazia se nenhum)"
        )
    if registro["exclusao_solicitavel"] is not True:
        pendencias.append("exclusão de dados não solicitável ao provedor")
    if not isinstance(registro["byok"], bool):
        pendencias.append("byok deve ser booleano explícito")
    elif registro["byok"]:
        titular = registro.get("titular_conta_byok")
        if not isinstance(titular, str) or not titular.strip():
            pendencias.append("BYOK sem titular da conta registrado")
    revisado = registro["revisado_em"]
    if type(revisado) is not date or type(hoje) is not date:
        pendencias.append("revisado_em e hoje devem ser datas")
    elif revisado > hoje:
        pendencias.append("revisão datada no futuro")
    elif hoje - revisado > timedelta(days=VALIDADE_REVISAO_DIAS):
        pendencias.append("checklist vencido: reconferir na fonte")
    return pendencias


def decidir_envio(
    classe_dado: str, texto: str, registro: dict | None, hoje: date
) -> dict:
    """Decide o envio ao provedor sem nunca devolver o valor redigido."""
    if classe_dado not in CLASSES:
        return {"permitido": False, "motivos": ["classe de dado desconhecida"]}
    if classe_dado == "sensivel":
        return {
            "permitido": False,
            "motivos": ["dado sensível não vai ao prompt (LGPD art. 11)"],
        }
    redigido, achados = minimizar_prompt(texto)
    if classe_dado == "sintetico":
        return {
            "permitido": True,
            "motivos": [],
            "texto_minimizado": redigido,
            "achados": achados,
        }
    pendencias = pendencias_provedor(registro or {}, hoje)
    if pendencias:
        return {"permitido": False, "motivos": pendencias, "achados": achados}
    return {
        "permitido": True,
        "motivos": [],
        "texto_minimizado": redigido,
        "achados": achados,
    }
