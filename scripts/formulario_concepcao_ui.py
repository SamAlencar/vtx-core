"""Formulários dinâmicos de concepção de UI (etapa 1.5 do fluxo VTX).

Gera, a partir de uma configuração JSON declarativa, um HTML interativo
autônomo (sem dependência externa) que o gestor humano preenche com o
cliente: propostas visuais comparáveis (A/B/C), campos livres, escala,
cor, fonte e ordenação/priorização. As respostas são exportadas no
próprio navegador como JSON e Markdown — o artefato de decisão que
alimenta a concepção de UI antes de qualquer front definitivo.

O HTML gerado é sempre um assistente em etapas (wizard; decisão de
Samuel em 2026-12-17): uma etapa por vez, voltar/avançar, progresso,
validação por etapa e prévia viva. Escolhas visuais e de ferramentas
de uma etapa personalizam a seguinte por regras declarativas
opcionais em ``assistente.regras`` (mostrar/ocultar pergunta ou seção,
destacar proposta) e pela prévia (cor/fonte/menu escolhidos aparecem
na prévia das etapas seguintes). Sem ``assistente`` na configuração,
cada seção vira uma etapa. A exportação carrega a trilha auditável
das etapas e das regras disparadas.

Uso:
    python scripts/formulario_concepcao_ui.py CONFIG.json --saida FORM.html
    python scripts/formulario_concepcao_ui.py CONFIG.json --validar
    # Descoberta em etapas (triagem -> aprofundamento -> direcionamento):
    python scripts/formulario_concepcao_ui.py DESCOBERTA.json --etapa triagem --saida etapa1.html
    python scripts/formulario_concepcao_ui.py DESCOBERTA.json --respostas r1.json --etapa aprofundamento --saida etapa2.html
    python scripts/formulario_concepcao_ui.py DESCOBERTA.json --respostas r1.json --respostas r2.json \
        --config-direcionada config-final.json --trilha trilha.md --saida final.html

Somente biblioteca padrão. A validação é fail-closed: configuração
inválida é rejeitada com erros nomeados e nenhum HTML é gerado. Todo
texto vindo da configuração é escapado antes de entrar no HTML e o
JavaScript gerado lê apenas o DOM (sem innerHTML com dado da config).
"""

from __future__ import annotations

import argparse
import copy
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

VERSAO_ESQUEMA = 1

BLOCOS = {
    "objetivos-publico",
    "jornada-telas-chave",
    "identidade-visual",
    "layout-organizacao",
    "formas-exibicao",
    "navegacao",
    "ferramentas-por-pagina",
    "conteudo",
    "referencias",
    "expectativas",
    "aceite-visual",
    "outro",
}

# Blocos que uma concepção completa cobre; a configuração pode usar um
# subconjunto conforme o tipo de projeto/demanda (flexível por demanda),
# mas a ausência é nomeada por blocos_ausentes(), nunca silenciosa.
BLOCOS_CONCEPCAO_COMPLETA = (
    "objetivos-publico",
    "jornada-telas-chave",
    "identidade-visual",
    "layout-organizacao",
    "formas-exibicao",
    "navegacao",
    "ferramentas-por-pagina",
    "conteudo",
    "referencias",
    "expectativas",
    "aceite-visual",
)

CONCEITOS_UX = {
    "nielsen-visibilidade",
    "nielsen-mundo-real",
    "nielsen-controle-liberdade",
    "nielsen-consistencia-padroes",
    "nielsen-prevencao-erros",
    "nielsen-reconhecimento",
    "nielsen-flexibilidade",
    "nielsen-estetica-minimalista",
    "nielsen-recuperacao-erros",
    "nielsen-ajuda",
    "carga-cognitiva",
    "hierarquia-visual",
    "consistencia",
    "wcag-acessibilidade",
    "design-centrado-usuario",
    "jobs-to-be-done",
    "lei-de-hick",
    "lei-de-miller",
    "lei-de-jakob",
    "lei-de-tesler",
    "pico-fim",
    "divulgacao-progressiva",
    "funil-de-perguntas",
}

TIPOS_PERGUNTA = {
    "sim_nao",
    "escolha_unica",
    "escolha_multipla",
    "texto_livre",
    "escala",
    "cor",
    "fonte",
    "ordenacao",
}

TIPOS_COM_OPCOES = {"escolha_unica", "escolha_multipla", "cor", "fonte", "ordenacao"}

_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
_COR_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_FAMILIA_FONTE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ,\-']{0,79}$")

_CHAVES_RAIZ = {"versao", "id", "titulo", "descricao", "projeto", "secoes", "assistente"}
_CHAVES_ASSISTENTE = {"etapas", "regras"}
_CHAVES_ETAPA_ASSISTENTE = {"id", "titulo", "descricao", "secoes"}
_CHAVES_REGRA_ASSISTENTE = {"id", "quando", "acao", "alvo", "motivo"}
ACOES_ASSISTENTE = {"mostrar_pergunta", "ocultar_pergunta", "mostrar_secao",
                    "ocultar_secao", "destacar_proposta"}
_CHAVES_PROJETO = {"nome", "tipo", "objetivo", "publico"}
_CHAVES_SECAO = {"id", "bloco", "titulo", "descricao", "objetivo", "conceito_ux", "perguntas"}
_CHAVES_PERGUNTA = {
    "id", "tipo", "titulo", "ajuda", "obrigatoria", "objetivo", "conceito_ux",
    "opcoes", "linhas", "placeholder", "escala_min", "escala_max",
    "rotulo_min", "rotulo_max", "minimo_selecoes", "maximo_selecoes",
}
_CHAVES_OPCAO = {"id", "titulo", "descricao", "pros", "riscos", "valor", "amostra"}


class ConfigInvalida(ValueError):
    """Configuração rejeitada; ``erros`` nomeia cada problema encontrado."""

    def __init__(self, erros: list[str]) -> None:
        self.erros = list(erros)
        super().__init__("; ".join(self.erros))


# Teto de texto da configuração/descoberta e da resposta livre: campo
# de concepção é decisão curta, não depósito. Sem teto, artefato
# editado à mão com centenas de milhares de caracteres (ou controle,
# bidi e invisível que falsificam a leitura do HTML/trilha) passava
# verde e entrava no artefato auditável.
_TEXTO_MAX = 2_000
_RESPOSTA_TEXTO_MAX = 10_000
# Invisíveis/formatadores que falsificam a leitura (bidi, largura
# zero, BOM, hífen suave, tags): recusados em qualquer texto. Seletor
# de variação de emoji e marca combinante seguem legítimos.
_INVISIVEIS = frozenset(
    "\u00ad\u061c\u180e\ufeff"
    + "".join(chr(c) for c in range(0x200B, 0x2010))
    + "".join(chr(c) for c in range(0x202A, 0x202F))
    + "".join(chr(c) for c in range(0x2060, 0x2065))
    + "".join(chr(c) for c in range(0x2066, 0x2070))
    + "\U000e0001"
    + "".join(chr(c) for c in range(0xE0020, 0xE0080))
)


def _texto(valor: object, maximo: int = _TEXTO_MAX, multilinha: bool = False) -> bool:
    if not isinstance(valor, str) or not valor.strip() or len(valor) > maximo:
        return False
    for caractere in valor:
        if caractere in _INVISIVEIS:
            return False
        categoria = unicodedata.category(caractere)
        if categoria in ("Cn", "Co", "Cs", "Zl", "Zp"):
            return False
        if categoria == "Cc" and not (multilinha and caractere in "\n\r\t"):
            return False
    return True


def _rotulo_seguro(valor: object) -> str:
    """Rótulo para erro sem ecoar entrada arbitrária (controle/tamanho)."""
    if isinstance(valor, str) and _SLUG.match(valor):
        return valor
    return "<omitido>"


def _inteiro(valor: object) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool)


def _chaves_desconhecidas(obj: dict, permitidas: set[str], onde: str, erros: list[str]) -> None:
    for chave in sorted(set(obj) - permitidas):
        erros.append(f"{onde}: chave desconhecida '{_rotulo_seguro(chave)}' (fail-closed)")


def _validar_opcoes(pergunta: dict, onde: str, erros: list[str]) -> None:
    tipo = pergunta.get("tipo")
    opcoes = pergunta.get("opcoes")
    if tipo in TIPOS_COM_OPCOES:
        if not isinstance(opcoes, list) or not (2 <= len(opcoes) <= 8):
            erros.append(f"{onde}: 'opcoes' deve ter de 2 a 8 opções comparáveis")
            return
    elif opcoes is not None:
        erros.append(f"{onde}: tipo '{_rotulo_seguro(tipo)}' não aceita 'opcoes'")
        return
    else:
        return
    vistos: set[str] = set()
    for indice, opcao in enumerate(opcoes):
        local = f"{onde}.opcoes[{indice}]"
        if not isinstance(opcao, dict):
            erros.append(f"{local}: opção deve ser um objeto")
            continue
        _chaves_desconhecidas(opcao, _CHAVES_OPCAO, local, erros)
        oid = opcao.get("id")
        if not isinstance(oid, str) or not _SLUG.match(oid):
            erros.append(f"{local}: 'id' deve ser slug (a-z, 0-9, hífen)")
        elif oid in vistos:
            erros.append(f"{local}: id de opção duplicado '{oid}'")
        else:
            vistos.add(oid)
        for campo in ("titulo", "descricao"):
            if not _texto(opcao.get(campo)):
                erros.append(f"{local}: '{campo}' é obrigatório (opção comparável exige descrição)")
        for campo in ("pros", "riscos"):
            valor = opcao.get(campo, [])
            if not isinstance(valor, list) or any(not _texto(item) for item in valor):
                erros.append(f"{local}: '{campo}' deve ser lista de textos não vazios")
            elif len(valor) > 5:
                erros.append(f"{local}: '{campo}' aceita no máximo 5 itens")
        if tipo == "cor":
            valor = opcao.get("valor")
            if not isinstance(valor, str) or not _COR_HEX.match(valor):
                erros.append(f"{local}: cor exige 'valor' hexadecimal #RRGGBB")
        elif tipo == "fonte":
            valor = opcao.get("valor")
            if not isinstance(valor, str) or not _FAMILIA_FONTE.match(valor):
                erros.append(
                    f"{local}: fonte exige 'valor' com família tipográfica simples "
                    "(sem url, ponto e vírgula ou chaves)"
                )
        elif opcao.get("valor") is not None:
            erros.append(f"{local}: 'valor' só é aceito em perguntas de cor/fonte")
        amostra = opcao.get("amostra")
        if amostra is not None and not _texto(amostra):
            erros.append(f"{local}: 'amostra' deve ser texto não vazio")


def _validar_pergunta(pergunta: object, onde: str, erros: list[str]) -> str | None:
    if not isinstance(pergunta, dict):
        erros.append(f"{onde}: pergunta deve ser um objeto")
        return None
    _chaves_desconhecidas(pergunta, _CHAVES_PERGUNTA, onde, erros)
    pid = pergunta.get("id")
    if not isinstance(pid, str) or not _SLUG.match(pid):
        erros.append(f"{onde}: 'id' deve ser slug (a-z, 0-9, hífen)")
        pid = None
    tipo = pergunta.get("tipo")
    if tipo not in TIPOS_PERGUNTA:
        erros.append(f"{onde}: tipo de pergunta desconhecido '{_rotulo_seguro(tipo)}'")
    for campo in ("titulo", "objetivo"):
        if not _texto(pergunta.get(campo)):
            erros.append(f"{onde}: '{campo}' é obrigatório")
    if pergunta.get("conceito_ux") not in CONCEITOS_UX:
        erros.append(
            f"{onde}: 'conceito_ux' deve nomear um conceito conhecido "
            f"(recebido: {_rotulo_seguro(pergunta.get('conceito_ux'))})"
        )
    if "obrigatoria" in pergunta and not isinstance(pergunta["obrigatoria"], bool):
        erros.append(f"{onde}: 'obrigatoria' deve ser booleano")
    if "ajuda" in pergunta and not _texto(pergunta["ajuda"]):
        erros.append(f"{onde}: 'ajuda' deve ser texto não vazio")
    if tipo == "texto_livre":
        linhas = pergunta.get("linhas", 4)
        if not _inteiro(linhas) or not (1 <= linhas <= 12):
            erros.append(f"{onde}: 'linhas' deve ser inteiro de 1 a 12")
        if "placeholder" in pergunta and not _texto(pergunta["placeholder"]):
            erros.append(f"{onde}: 'placeholder' deve ser texto não vazio")
    elif any(campo in pergunta for campo in ("linhas", "placeholder")):
        erros.append(f"{onde}: 'linhas'/'placeholder' só valem para texto_livre")
    if tipo == "escala":
        minimo, maximo = pergunta.get("escala_min"), pergunta.get("escala_max")
        if not _inteiro(minimo) or not _inteiro(maximo) or not (0 <= minimo < maximo <= 10):
            erros.append(f"{onde}: escala exige inteiros 0 <= escala_min < escala_max <= 10")
        elif maximo - minimo > 9:
            erros.append(f"{onde}: escala aceita no máximo 10 pontos")
        for campo in ("rotulo_min", "rotulo_max"):
            if not _texto(pergunta.get(campo)):
                erros.append(f"{onde}: '{campo}' é obrigatório na escala")
    elif any(campo in pergunta for campo in ("escala_min", "escala_max", "rotulo_min", "rotulo_max")):
        erros.append(f"{onde}: campos de escala só valem para tipo escala")
    if tipo == "escolha_multipla":
        minimo = pergunta.get("minimo_selecoes", 0)
        maximo = pergunta.get("maximo_selecoes")
        total = len(pergunta["opcoes"]) if isinstance(pergunta.get("opcoes"), list) else 0
        if not _inteiro(minimo) or minimo < 0:
            erros.append(f"{onde}: 'minimo_selecoes' deve ser inteiro >= 0")
        if maximo is not None and (not _inteiro(maximo) or maximo < 1 or (total and maximo > total)):
            erros.append(f"{onde}: 'maximo_selecoes' deve estar entre 1 e o total de opções")
        if _inteiro(minimo) and _inteiro(maximo) and minimo > maximo:
            erros.append(f"{onde}: 'minimo_selecoes' maior que 'maximo_selecoes'")
        if _inteiro(minimo) and total and minimo > total:
            erros.append(f"{onde}: 'minimo_selecoes' maior que o total de opções")
        if _inteiro(minimo) and minimo > 0 and not pergunta.get("obrigatoria"):
            erros.append(
                f"{onde}: 'minimo_selecoes' positivo exige 'obrigatoria': true "
                "(mínimo em pergunta opcional seria ignorado na exportação)"
            )
    elif any(campo in pergunta for campo in ("minimo_selecoes", "maximo_selecoes")):
        erros.append(f"{onde}: limites de seleção só valem para escolha_multipla")
    _validar_opcoes(pergunta, onde, erros)
    return pid


def validar_config(config: object) -> dict:
    """Valida a configuração (fail-closed) e a devolve; levanta ConfigInvalida."""
    erros: list[str] = []
    if not isinstance(config, dict):
        raise ConfigInvalida(["configuração: a raiz deve ser um objeto JSON"])
    _chaves_desconhecidas(config, _CHAVES_RAIZ, "configuração", erros)
    if not _inteiro(config.get("versao")) or config.get("versao") != VERSAO_ESQUEMA:
        erros.append(f"configuração: 'versao' deve ser {VERSAO_ESQUEMA}")
    if not isinstance(config.get("id"), str) or not _SLUG.match(config["id"]):
        erros.append("configuração: 'id' deve ser slug (a-z, 0-9, hífen)")
    for campo in ("titulo", "descricao"):
        if not _texto(config.get(campo)):
            erros.append(f"configuração: '{campo}' é obrigatório")
    projeto = config.get("projeto")
    if not isinstance(projeto, dict):
        erros.append("configuração: 'projeto' deve ser um objeto")
    else:
        _chaves_desconhecidas(projeto, _CHAVES_PROJETO, "projeto", erros)
        for campo in ("nome", "tipo", "objetivo", "publico"):
            if not _texto(projeto.get(campo)):
                erros.append(f"projeto: '{campo}' é obrigatório")
    secoes = config.get("secoes")
    if not isinstance(secoes, list) or not (1 <= len(secoes) <= 20):
        erros.append("configuração: 'secoes' deve ter de 1 a 20 seções")
        secoes = secoes if isinstance(secoes, list) else []
    ids_secao: set[str] = set()
    ids_pergunta: set[str] = set()
    total_perguntas = 0
    for indice, secao in enumerate(secoes):
        onde = f"secoes[{indice}]"
        if not isinstance(secao, dict):
            erros.append(f"{onde}: seção deve ser um objeto")
            continue
        _chaves_desconhecidas(secao, _CHAVES_SECAO, onde, erros)
        sid = secao.get("id")
        if not isinstance(sid, str) or not _SLUG.match(sid):
            erros.append(f"{onde}: 'id' deve ser slug (a-z, 0-9, hífen)")
        elif sid in ids_secao:
            erros.append(f"{onde}: id de seção duplicado '{sid}'")
        else:
            ids_secao.add(sid)
        if secao.get("bloco") not in BLOCOS:
            erros.append(f"{onde}: 'bloco' desconhecido '{secao.get('bloco')}'")
        for campo in ("titulo", "descricao", "objetivo"):
            if not _texto(secao.get(campo)):
                erros.append(f"{onde}: '{campo}' é obrigatório")
        if secao.get("conceito_ux") not in CONCEITOS_UX:
            erros.append(f"{onde}: 'conceito_ux' deve nomear um conceito conhecido")
        perguntas = secao.get("perguntas")
        if not isinstance(perguntas, list) or not (1 <= len(perguntas) <= 12):
            erros.append(f"{onde}: 'perguntas' deve ter de 1 a 12 perguntas por seção")
            continue
        total_perguntas += len(perguntas)
        for p_indice, pergunta in enumerate(perguntas):
            pid = _validar_pergunta(pergunta, f"{onde}.perguntas[{p_indice}]", erros)
            if pid is not None:
                if pid in ids_pergunta:
                    erros.append(f"{onde}.perguntas[{p_indice}]: id de pergunta duplicado '{pid}'")
                ids_pergunta.add(pid)
    if total_perguntas > 80:
        erros.append("configuração: no máximo 80 perguntas (carga cognitiva do gestor/cliente)")
    if "assistente" in config:
        _validar_assistente(config, erros)
    if erros:
        raise ConfigInvalida(erros)
    return config


def blocos_ausentes(config: dict) -> list[str]:
    """Blocos da concepção completa que a configuração não cobre (nomeados)."""
    presentes = {secao["bloco"] for secao in config["secoes"]}
    return [bloco for bloco in BLOCOS_CONCEPCAO_COMPLETA if bloco not in presentes]


# --- Assistente em etapas no HTML (insight de Samuel, 2026-12-17) ---
# O formulário HTML também é em etapas, para ser mais personalizável:
# cada etapa personaliza a seguinte. Sem bloco "assistente", cada seção
# é uma etapa. Com bloco, o gestor agrupa seções em etapas nomeadas e
# declara regras: escolha visual/de ferramenta numa etapa mostra ou
# oculta pergunta/seção e destaca proposta nas etapas seguintes.
# Regra só olha para trás e só mira etapa posterior (fail-closed);
# a prévia viva reflete cor/fonte/menu já escolhidos.

def _validar_assistente(config: dict, erros: list[str]) -> None:
    assistente = config.get("assistente")
    if not isinstance(assistente, dict):
        erros.append("assistente: deve ser um objeto com 'etapas' (e 'regras' opcional)")
        return
    _chaves_desconhecidas(assistente, _CHAVES_ASSISTENTE, "assistente", erros)
    secoes = [s for s in config.get("secoes", []) if isinstance(s, dict)]
    ids_secao = [s.get("id") for s in secoes]
    perguntas = {}
    secao_da_pergunta = {}
    for secao in secoes:
        for pergunta in secao.get("perguntas", []) if isinstance(secao.get("perguntas"), list) else []:
            if isinstance(pergunta, dict) and isinstance(pergunta.get("id"), str):
                perguntas[pergunta["id"]] = pergunta
                secao_da_pergunta[pergunta["id"]] = secao.get("id")
    etapas = assistente.get("etapas")
    if not isinstance(etapas, list) or not (2 <= len(etapas) <= 20):
        erros.append("assistente: 'etapas' deve ter de 2 a 20 etapas (assistente é em etapas)")
        etapas = etapas if isinstance(etapas, list) else []
    ids_etapa: list[str] = []
    etapa_da_secao: dict[str, int] = {}
    for indice, etapa in enumerate(etapas):
        onde = f"assistente.etapas[{indice}]"
        if not isinstance(etapa, dict):
            erros.append(f"{onde}: etapa deve ser um objeto")
            continue
        _chaves_desconhecidas(etapa, _CHAVES_ETAPA_ASSISTENTE, onde, erros)
        eid = etapa.get("id")
        if not isinstance(eid, str) or not _SLUG.match(eid):
            erros.append(f"{onde}: 'id' deve ser slug (a-z, 0-9, hífen)")
        elif eid in ids_etapa:
            erros.append(f"{onde}: id de etapa duplicado '{eid}'")
        else:
            ids_etapa.append(eid)
        for campo in ("titulo", "descricao"):
            if not _texto(etapa.get(campo)):
                erros.append(f"{onde}: '{campo}' é obrigatório")
        lista = etapa.get("secoes")
        if not isinstance(lista, list) or not lista:
            erros.append(f"{onde}: 'secoes' deve listar ao menos uma seção")
            continue
        for sid in lista:
            if sid not in ids_secao:
                erros.append(f"{onde}: seção desconhecida '{sid}'")
            elif sid in etapa_da_secao:
                erros.append(f"{onde}: seção '{sid}' em mais de uma etapa")
            else:
                etapa_da_secao[sid] = indice
    faltam = [sid for sid in ids_secao if sid not in etapa_da_secao]
    if faltam:
        erros.append(
            "assistente: seção fora de qualquer etapa seria inalcançável: "
            + ", ".join(str(s) for s in faltam)
        )
    regras = assistente.get("regras", [])
    if not isinstance(regras, list):
        erros.append("assistente: 'regras' deve ser uma lista")
        return
    ids_regra: set[str] = set()
    for indice, regra in enumerate(regras):
        onde = f"assistente.regras[{indice}]"
        if not isinstance(regra, dict):
            erros.append(f"{onde}: regra deve ser um objeto")
            continue
        _chaves_desconhecidas(regra, _CHAVES_REGRA_ASSISTENTE, onde, erros)
        rid = regra.get("id")
        if not isinstance(rid, str) or not _SLUG.match(rid):
            erros.append(f"{onde}: 'id' deve ser slug (a-z, 0-9, hífen)")
        elif rid in ids_regra:
            erros.append(f"{onde}: id de regra duplicado '{rid}'")
        else:
            ids_regra.add(rid)
        acao = regra.get("acao")
        if not isinstance(acao, str) or acao not in ACOES_ASSISTENTE:
            erros.append(f"{onde}: 'acao' desconhecida '{acao}'")
        if not _texto(regra.get("motivo")):
            erros.append(f"{onde}: 'motivo' é obrigatório (trilha auditável da personalização)")
        quando = regra.get("quando")
        pergunta_origem = None
        etapa_origem = None
        if not isinstance(quando, dict):
            erros.append(f"{onde}: 'quando' deve ser um objeto")
        else:
            _chaves_desconhecidas(quando, {"pergunta", "operador", "valor"}, f"{onde}.quando", erros)
            pid_origem = quando.get("pergunta")
            pergunta_origem = perguntas.get(pid_origem) if isinstance(pid_origem, str) else None
            if pergunta_origem is None:
                erros.append(f"{onde}: regra olha para pergunta desconhecida '{quando.get('pergunta')}'")
            else:
                etapa_origem = etapa_da_secao.get(secao_da_pergunta.get(quando["pergunta"]))
            if not isinstance(quando.get("operador"), str) or quando.get("operador") not in {
                "igual", "diferente", "contem", "maior_igual", "menor_igual"
            }:
                erros.append(f"{onde}: 'operador' desconhecido '{quando.get('operador')}'")
            if "valor" not in quando:
                erros.append(f"{onde}: 'quando.valor' é obrigatório")
            elif pergunta_origem is not None:
                _validar_valor_regra(pergunta_origem, quando, onde, erros)
        alvo = regra.get("alvo")
        etapa_alvo = None
        if acao in ("mostrar_secao", "ocultar_secao"):
            if alvo not in ids_secao:
                erros.append(f"{onde}: alvo '{alvo}' não é seção existente")
            else:
                etapa_alvo = etapa_da_secao.get(alvo)
        elif acao in ("mostrar_pergunta", "ocultar_pergunta"):
            if not isinstance(alvo, str) or alvo not in perguntas:
                erros.append(f"{onde}: alvo '{alvo}' não é pergunta existente")
            else:
                etapa_alvo = etapa_da_secao.get(secao_da_pergunta.get(alvo))
        elif acao == "destacar_proposta":
            partes = alvo.split(":") if isinstance(alvo, str) else []
            if len(partes) != 2 or partes[0] not in perguntas:
                erros.append(f"{onde}: 'destacar_proposta' exige alvo 'pergunta:opcao' existente")
            else:
                opcoes = {o["id"] for o in perguntas[partes[0]].get("opcoes", [])
                          if isinstance(o, dict)}
                if partes[1] not in opcoes:
                    erros.append(f"{onde}: opção '{partes[1]}' não existe em '{partes[0]}'")
                etapa_alvo = etapa_da_secao.get(secao_da_pergunta.get(partes[0]))
        if etapa_origem is not None and etapa_alvo is not None and etapa_alvo <= etapa_origem:
            erros.append(
                f"{onde}: personalização só avança — alvo está na mesma etapa ou em etapa "
                "anterior à pergunta que decide"
            )


def etapas_do_assistente(config: dict) -> list[dict]:
    """Etapas do assistente: as declaradas ou uma por seção (padrão)."""
    validar_config(config)
    assistente = config.get("assistente")
    if assistente:
        return [
            {"id": e["id"], "titulo": e["titulo"], "descricao": e["descricao"],
             "secoes": list(e["secoes"])}
            for e in assistente["etapas"]
        ]
    return [
        {"id": s["id"], "titulo": s["titulo"], "descricao": s["descricao"],
         "secoes": [s["id"]]}
        for s in config["secoes"]
    ]


def regras_do_assistente(config: dict) -> list[dict]:
    """Regras declarativas de personalização entre etapas (pode ser vazia)."""
    validar_config(config)
    return copy.deepcopy(config.get("assistente", {}).get("regras", []))


def _esc(valor: object) -> str:
    return html.escape(str(valor), quote=True)


_CSS = """
:root{--texto:#1a1a1a;--fundo:#ffffff;--superficie:#f4f6f8;--borda:#5b6b7a;
--destaque:#0b4ea2;--destaque-fundo:#e8f0fa;--erro:#b00020;--ok:#146c2e}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;
color:var(--texto);background:var(--fundo);line-height:1.55}
main{max-width:62rem;margin:0 auto;padding:1rem 1rem 4rem}
h1{font-size:1.7rem;line-height:1.25}h2{font-size:1.3rem;margin-top:2.2rem}
fieldset{border:1px solid var(--borda);border-radius:.6rem;margin:1.2rem 0;
padding:1rem;background:var(--fundo)}
legend{font-weight:700;padding:0 .4rem}
.ajuda,.objetivo{color:#333f4d;font-size:.95rem}
.objetivo{border-left:4px solid var(--destaque);padding-left:.6rem}
.opcoes{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.8rem}
.opcao{display:block;border:2px solid var(--borda);border-radius:.6rem;
padding:.8rem;background:var(--superficie);cursor:pointer}
.opcao:has(input:checked){border-color:var(--destaque);background:var(--destaque-fundo)}
.opcao input{width:1.2rem;height:1.2rem;accent-color:var(--destaque)}
.opcao .titulo{font-weight:700}
.amostra-cor{display:block;height:3rem;border-radius:.4rem;border:1px solid var(--borda)}
.amostra-fonte{display:block;font-size:1.35rem;padding:.4rem 0}
.pros,.riscos{margin:.4rem 0;padding-left:1.2rem;font-size:.92rem}
label{display:block;font-weight:600;margin:.6rem 0 .25rem}
textarea,input[type=text]{width:100%;padding:.55rem;border:1px solid var(--borda);
border-radius:.4rem;font:inherit;color:var(--texto);background:var(--fundo)}
input[type=color]{width:5rem;height:2.6rem;padding:.15rem;border:1px solid var(--borda);
border-radius:.4rem;background:var(--fundo)}
.escala{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center}
.escala label{font-weight:400;border:1px solid var(--borda);border-radius:.5rem;
padding:.45rem .7rem;cursor:pointer}
.escala input{width:1.15rem;height:1.15rem;accent-color:var(--destaque)}
.ordenacao{list-style:none;padding:0;margin:.6rem 0}
.ordenacao li{display:flex;gap:.6rem;align-items:center;border:1px solid var(--borda);
border-radius:.5rem;padding:.6rem;margin:.4rem 0;background:var(--superficie)}
.ordenacao .posicao{font-weight:700;min-width:1.6rem;text-align:center}
button{font:inherit;font-weight:600;border:2px solid var(--destaque);
background:var(--destaque);color:#fff;border-radius:.5rem;padding:.6rem 1rem;
cursor:pointer;min-height:2.75rem}
button.secundario{background:var(--fundo);color:var(--destaque)}
button.mover{background:var(--fundo);color:var(--destaque);padding:.3rem .6rem;min-height:2.4rem}
:focus-visible{outline:3px solid var(--destaque);outline-offset:2px}
.acoes{display:flex;flex-wrap:wrap;gap:.7rem;margin:1.4rem 0}
#erros{border:2px solid var(--erro);border-radius:.6rem;padding:1rem;display:none}
#erros.visivel{display:block}
#status{color:var(--ok);font-weight:600}
progress{width:100%;height:1.1rem}
.pular{position:absolute;left:-9999px}
.pular:focus{position:static}
@media (max-width:40rem){.opcoes{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
.etapa[hidden],section[hidden],fieldset[hidden],#acoes-exportar[hidden],#avancar[hidden],#exportacao-manual[hidden]{display:none}
#exportacao-manual{border:2px solid var(--destaque);border-radius:.6rem;padding:1rem;margin:1.2rem 0}
#conteudo-exportado{width:100%;min-height:14rem;font-family:ui-monospace,monospace;font-size:.85rem}
#lista-etapas{display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0}
#lista-etapas li{border:1px solid var(--borda);border-radius:2rem;padding:.3rem .8rem}
#lista-etapas li.atual{background:var(--destaque);color:#fff;font-weight:700}
.opcao.destacada{outline:3px dashed var(--destaque);outline-offset:2px}
.selo-destaque{display:block;font-weight:700;color:var(--destaque);margin-top:.5rem}
#previa{--previa-cor:#0b4ea2;border:2px solid var(--borda);border-radius:.6rem;
padding:1rem;margin:1.2rem 0;background:var(--superficie)}
#previa .previa-topo{background:var(--previa-cor);color:#fff;border-radius:.4rem;
padding:.6rem .8rem;font-weight:700}
#previa .previa-corpo{display:flex;gap:1rem;margin-top:.8rem}
#previa .previa-menu{border:1px solid var(--borda);border-radius:.4rem;padding:.6rem;
background:var(--fundo);min-width:8rem}
#previa .previa-conteudo{flex:1;border:1px solid var(--borda);border-radius:.4rem;
padding:.6rem;background:var(--fundo)}
button[disabled]{opacity:.45;cursor:not-allowed}
@media print{button,.acoes,#lista-etapas{display:none}fieldset{break-inside:avoid}
.etapa[hidden]{display:block}}
"""

_JS = """
"use strict";
function perguntas(){return Array.from(document.querySelectorAll("[data-pergunta]"));}
function textoDe(el){return el?el.textContent.trim():"";}
function visivel(el){return !el.hidden&&el.getAttribute("data-direcionada-fora")!=="sim";}
function coletar(){
  var respostas=[];
  perguntas().forEach(function(fs){
    var tipo=fs.getAttribute("data-tipo");
    var item={id:fs.getAttribute("data-pergunta"),tipo:tipo,
      titulo:textoDe(fs.querySelector("legend")),
      objetivo:fs.getAttribute("data-objetivo"),
      conceito_ux:fs.getAttribute("data-conceito"),
      etapa:fs.getAttribute("data-etapa"),
      direcionada_fora:!visivel(fs),resposta:null,comentario:""};
    var comentario=fs.querySelector("[data-comentario]");
    if(comentario){item.comentario=comentario.value.trim();}
    if(tipo==="texto_livre"){
      var campo=fs.querySelector("[data-campo]");item.resposta=campo?campo.value.trim():"";
    }else if(tipo==="ordenacao"){
      item.resposta=Array.from(fs.querySelectorAll(".ordenacao li")).map(function(li){
        return {id:li.getAttribute("data-opcao"),titulo:textoDe(li.querySelector(".titulo"))};});
    }else if(tipo==="escolha_multipla"){
      item.resposta=Array.from(fs.querySelectorAll("input:checked")).map(function(inp){
        return {id:inp.value,titulo:inp.getAttribute("data-titulo")};});
    }else if(tipo==="escala"){
      var marcado=fs.querySelector("input:checked");
      item.resposta=marcado?Number(marcado.value):null;
    }else if(tipo==="cor"){
      var sel=fs.querySelector("input[type=radio]:checked");
      var livre=fs.querySelector("input[type=color]");
      item.resposta={proposta:sel?{id:sel.value,titulo:sel.getAttribute("data-titulo"),
        valor:sel.getAttribute("data-valor")}:null,
        cor_livre:(livre&&livre.getAttribute("data-ajustada")==="sim")?livre.value:null};
    }else{
      var unico=fs.querySelector("input:checked");
      item.resposta=unico?{id:unico.value,titulo:unico.getAttribute("data-titulo"),
        valor:unico.getAttribute("data-valor")}:null;
    }
    respostas.push(item);
  });
  return respostas;
}
function respondida(fs,resposta){
  var tipo=fs.getAttribute("data-tipo");
  if(tipo==="texto_livre"){return resposta!=="";}
  if(tipo==="escolha_multipla"){
    var minimo=Number(fs.getAttribute("data-minimo")||"0");
    var maximo=fs.getAttribute("data-maximo");
    if(resposta.length<Math.max(minimo,1)){return false;}
    if(maximo&&resposta.length>Number(maximo)){return false;}
    return true;
  }
  if(tipo==="ordenacao"){return true;}
  if(tipo==="cor"){return resposta.proposta!==null;}
  return resposta!==null;
}
function faltantes(respostas,soEtapa){
  var faltam=[];
  perguntas().forEach(function(fs,i){
    if(!visivel(fs)){return;}
    if(soEtapa&&fs.getAttribute("data-etapa")!==soEtapa){return;}
    if(fs.getAttribute("data-obrigatoria")==="sim"&&!respondida(fs,respostas[i].resposta)){
      faltam.push(textoDe(fs.querySelector("legend")));
    }
    if(fs.getAttribute("data-tipo")==="escolha_multipla"&&
       fs.getAttribute("data-obrigatoria")!=="sim"){
      var maximo=fs.getAttribute("data-maximo");
      if(maximo&&respostas[i].resposta.length>Number(maximo)){
        faltam.push(textoDe(fs.querySelector("legend"))+" (máximo de "+maximo+" seleções)");
      }
    }
  });
  return faltam;
}
var trilha=[];
function registrar(evento,detalhe){
  trilha.push({quando:new Date().toISOString(),evento:evento,
    etapa:etapas[etapaAtual]?etapas[etapaAtual].getAttribute("data-etapa"):null,
    detalhe:detalhe||""});
}
function artefato(){
  return {formulario:document.body.getAttribute("data-formulario"),
    projeto:document.body.getAttribute("data-projeto"),
    exportado_em:new Date().toISOString(),respostas:coletar(),
    trilha_assistente:trilha};
}
function resumoResposta(item){
  if(item.direcionada_fora){return "(direcionada para fora por regra de etapa anterior)";}
  var r=item.resposta;
  if(r===null||r===""){return "(sem resposta)";}
  if(Array.isArray(r)){
    if(item.tipo==="ordenacao"){
      return r.map(function(o,i){return (i+1)+". "+o.titulo;}).join("; ");
    }
    return r.map(function(o){return o.titulo;}).join("; ")||"(sem resposta)";
  }
  if(typeof r==="object"){
    if(item.tipo==="cor"){
      var base=r.proposta?r.proposta.titulo+" ("+r.proposta.valor+")":"(sem proposta)";
      return base+"; cor livre: "+(r.cor_livre||"-");
    }
    return r.titulo+(r.valor?" ("+r.valor+")":"");
  }
  return String(r);
}
function markdown(dados){
  var linhas=["# Concepção de UI — "+dados.projeto,"",
    "Formulário: "+dados.formulario,"Exportado em: "+dados.exportado_em,""];
  dados.respostas.forEach(function(item){
    linhas.push("## "+item.titulo,"");
    linhas.push("- Etapa: "+item.etapa);
    linhas.push("- Resposta: "+resumoResposta(item));
    linhas.push("- Objetivo do projeto: "+item.objetivo);
    linhas.push("- Conceito de UX: "+item.conceito_ux);
    if(item.comentario){linhas.push("- Comentário do gestor/cliente: "+item.comentario);}
    linhas.push("");
  });
  linhas.push("## Trilha do assistente em etapas","");
  dados.trilha_assistente.forEach(function(t){
    linhas.push("- "+t.quando+" · "+t.evento+" · etapa "+t.etapa+
      (t.detalhe?" · "+t.detalhe:""));
  });
  linhas.push("");
  return linhas.join("\\n");
}
function mostrarConteudo(nome,conteudo){
  var painel=document.getElementById("exportacao-manual");
  var area=document.getElementById("conteudo-exportado");
  document.getElementById("nome-exportado").textContent=nome;
  area.value=conteudo;painel.hidden=false;
  if(painel.scrollIntoView){painel.scrollIntoView({block:"nearest"});}
  return area;
}
function baixar(nome,conteudo,tipo){
  mostrarConteudo(nome,conteudo);
  try{
    var blob=new Blob([conteudo],{type:tipo});
    var url=URL.createObjectURL(blob);
    var a=document.createElement("a");a.href=url;a.download=nome;
    a.rel="noopener";document.body.appendChild(a);a.click();a.remove();
    setTimeout(function(){URL.revokeObjectURL(url);},60000);
    return true;
  }catch(e){return false;}
}
function copiarConteudo(nome,conteudo,rotulo){
  var area=mostrarConteudo(nome,conteudo);
  function feito(){status(rotulo+" copiado. Se preferir, o conteúdo também está exibido abaixo.");}
  function manual(){
    area.focus();area.select();
    var ok=false;
    try{ok=document.execCommand("copy");}catch(e){ok=false;}
    if(ok){feito();}
    else{status("Não foi possível copiar automaticamente; o conteúdo está selecionado abaixo para copiar manualmente.");}
  }
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText(conteudo).then(feito,manual);
  }else{manual();}
}
function mostrarErros(faltam){
  var caixa=document.getElementById("erros");
  caixa.textContent="";
  var titulo=document.createElement("p");
  titulo.textContent="Faltam respostas obrigatórias (ou acima do máximo):";
  caixa.appendChild(titulo);
  var lista=document.createElement("ul");
  faltam.forEach(function(nome){
    var li=document.createElement("li");li.textContent=nome;lista.appendChild(li);});
  caixa.appendChild(lista);caixa.classList.add("visivel");caixa.focus();
}
function preparar(){
  var dados=artefato();
  var faltam=faltantes(dados.respostas,null);
  var caixa=document.getElementById("erros");
  if(faltam.length){mostrarErros(faltam);return null;}
  caixa.classList.remove("visivel");return dados;
}
function status(msg){document.getElementById("status").textContent=msg;}
function exportar(formato,acao){
  var dados=preparar();if(!dados){return;}
  registrar(acao==="copiar"?"copiou-"+formato:"exportou-"+formato,"");
  dados.trilha_assistente=trilha;
  var json=formato==="json";
  var nome=dados.formulario+"-respostas."+(json?"json":"md");
  var conteudo=json?JSON.stringify(dados,null,2):markdown(dados);
  var rotulo=json?"JSON":"Markdown";
  if(acao==="copiar"){copiarConteudo(nome,conteudo,rotulo);return;}
  var tentou=baixar(nome,conteudo,json?"application/json":"text/markdown");
  status(tentou
    ?"Download do "+rotulo+" solicitado. Se o arquivo não baixar neste aparelho, copie o conteúdo exibido abaixo."
    :"Download não foi possível neste contexto; copie o conteúdo exibido abaixo.");
}
document.getElementById("baixar-json").addEventListener("click",function(){exportar("json","baixar");});
document.getElementById("baixar-md").addEventListener("click",function(){exportar("markdown","baixar");});
document.getElementById("copiar-json").addEventListener("click",function(){exportar("json","copiar");});
document.getElementById("copiar-md").addEventListener("click",function(){exportar("markdown","copiar");});
document.getElementById("selecionar-exportado").addEventListener("click",function(){
  var area=document.getElementById("conteudo-exportado");
  area.focus();area.select();
  status("Conteúdo selecionado; copie com o comando do seu aparelho.");
});
document.querySelectorAll(".ordenacao").forEach(function(lista){
  function renumerar(){
    Array.from(lista.children).forEach(function(li,i){
      li.querySelector(".posicao").textContent=String(i+1);});
  }
  lista.addEventListener("click",function(ev){
    var botao=ev.target.closest("button.mover");if(!botao){return;}
    var li=botao.closest("li");
    if(botao.getAttribute("data-direcao")==="sobe"&&li.previousElementSibling){
      lista.insertBefore(li,li.previousElementSibling);
    }
    if(botao.getAttribute("data-direcao")==="desce"&&li.nextElementSibling){
      lista.insertBefore(li.nextElementSibling,li);
    }
    renumerar();botao.focus();atualizar();
  });
  renumerar();
});
var etapas=Array.from(document.querySelectorAll("[data-etapa-bloco]"));
var etapaAtual=0;
var regras=[];
try{regras=JSON.parse(document.getElementById("regras-assistente").textContent);}catch(e){regras=[];}
function valorSimples(item){
  var r=item.resposta;
  if(r===null||r===""){return null;}
  if(Array.isArray(r)){return r.map(function(o){return o.id;});}
  if(typeof r==="object"){
    if(item.tipo==="cor"){return r.proposta?r.proposta.id:null;}
    return r.id;
  }
  return r;
}
function regraDispara(regra,respostas){
  var item=null;
  respostas.forEach(function(r){if(r.id===regra.quando.pergunta){item=r;}});
  if(!item){return false;}
  var valor=valorSimples(item);
  if(valor===null||(Array.isArray(valor)&&!valor.length)){return false;}
  var alvo=regra.quando.valor;
  if(regra.quando.operador==="igual"){return valor===alvo;}
  if(regra.quando.operador==="diferente"){return valor!==alvo;}
  if(regra.quando.operador==="contem"){
    if(Array.isArray(valor)){return valor.indexOf(alvo)>=0;}
    return String(valor).toLowerCase().indexOf(String(alvo).toLowerCase())>=0;
  }
  if(regra.quando.operador==="maior_igual"){return Number(valor)>=Number(alvo);}
  if(regra.quando.operador==="menor_igual"){return Number(valor)<=Number(alvo);}
  return false;
}
var regrasRegistradas={};
function aplicarRegras(){
  var respostas=coletar();
  perguntas().forEach(function(fs){fs.removeAttribute("data-direcionada-fora");fs.hidden=false;});
  document.querySelectorAll("[data-secao]").forEach(function(sec){
    sec.removeAttribute("data-direcionada-fora");sec.hidden=false;});
  document.querySelectorAll(".opcao.destacada").forEach(function(op){
    op.classList.remove("destacada");
    var selo=op.querySelector(".selo-destaque");if(selo){selo.remove();}});
  var ocultasPerguntas={},ocultasSecoes={};
  regras.forEach(function(regra){
    if(!regraDispara(regra,respostas)){return;}
    if(!regrasRegistradas[regra.id]){
      regrasRegistradas[regra.id]=true;
      registrar("regra-disparou",regra.id+": "+regra.acao+" "+regra.alvo+" — "+regra.motivo);
    }
    if(regra.acao==="ocultar_pergunta"){ocultasPerguntas[regra.alvo]=true;}
    else if(regra.acao==="mostrar_pergunta"){delete ocultasPerguntas[regra.alvo];}
    else if(regra.acao==="ocultar_secao"){ocultasSecoes[regra.alvo]=true;}
    else if(regra.acao==="mostrar_secao"){delete ocultasSecoes[regra.alvo];}
    else if(regra.acao==="destacar_proposta"){
      var partes=regra.alvo.split(":");
      var input=document.getElementById("p-"+partes[0]+"-"+partes[1]);
      if(input){
        var rotulo=input.closest(".opcao");
        if(rotulo&&!rotulo.classList.contains("destacada")){
          rotulo.classList.add("destacada");
          var selo=document.createElement("span");
          selo.className="selo-destaque";
          selo.textContent="Recomendada a partir da etapa anterior: "+regra.motivo;
          rotulo.appendChild(selo);
        }
      }
    }
  });
  Object.keys(ocultasPerguntas).forEach(function(id){
    var fs=document.querySelector('[data-pergunta="'+id+'"]');
    if(fs){fs.hidden=true;fs.setAttribute("data-direcionada-fora","sim");}
  });
  Object.keys(ocultasSecoes).forEach(function(id){
    var sec=document.querySelector('[data-secao="'+id+'"]');
    if(sec){sec.hidden=true;sec.setAttribute("data-direcionada-fora","sim");
      sec.querySelectorAll("[data-pergunta]").forEach(function(p){
        p.setAttribute("data-direcionada-fora","sim");});}
  });
}
function atualizarPrevia(){
  var previa=document.getElementById("previa");
  if(!previa){return;}
  var respostas=coletar();var notas=[];
  respostas.forEach(function(item){
    if(item.direcionada_fora){return;}
    if(item.tipo==="cor"&&item.resposta&&item.resposta.proposta){
      previa.style.setProperty("--previa-cor",
        item.resposta.cor_livre||item.resposta.proposta.valor);
      notas.push("Cor: "+item.resposta.proposta.titulo);
    }
    if(item.tipo==="fonte"&&item.resposta&&item.resposta.valor){
      previa.style.fontFamily=item.resposta.valor;
      notas.push("Fonte: "+item.resposta.titulo);
    }
    if((item.id.indexOf("menu")>=0||item.id.indexOf("navegacao")>=0||
        item.id.indexOf("barra")>=0||item.id.indexOf("layout")>=0||
        item.id.indexOf("organizacao")>=0||item.id.indexOf("exibicao")>=0||
        item.id.indexOf("densidade")>=0)&&item.resposta&&item.resposta.titulo){
      notas.push(item.titulo+" "+item.resposta.titulo);
    }
  });
  document.getElementById("previa-notas").textContent=
    notas.length?("Escolhas já aplicadas à prévia: "+notas.join(" · ")):"";
}
function atualizarProgresso(){
  var respostas=coletar();var feitas=0;var total=0;
  perguntas().forEach(function(fs,i){
    if(!visivel(fs)||fs.getAttribute("data-obrigatoria")!=="sim"){return;}
    total++;
    if(respondida(fs,respostas[i].resposta)){feitas++;}
  });
  var barra=document.getElementById("progresso");
  barra.max=Math.max(total,1);barra.value=feitas;
  document.getElementById("progresso-texto").textContent=
    "Etapa "+(etapaAtual+1)+" de "+etapas.length+" · "+
    feitas+" de "+total+" perguntas obrigatórias respondidas";
  document.querySelectorAll("#lista-etapas li").forEach(function(li,i){
    if(i===etapaAtual){li.setAttribute("aria-current","step");}
    else{li.removeAttribute("aria-current");}
    li.classList.toggle("atual",i===etapaAtual);
  });
}
function mostrarEtapa(indice,focar){
  etapaAtual=Math.max(0,Math.min(indice,etapas.length-1));
  etapas.forEach(function(bloco,i){bloco.hidden=i!==etapaAtual;});
  document.getElementById("voltar").disabled=etapaAtual===0;
  document.getElementById("avancar").hidden=etapaAtual===etapas.length-1;
  document.getElementById("acoes-exportar").hidden=etapaAtual!==etapas.length-1;
  document.getElementById("erros").classList.remove("visivel");
  atualizar();
  if(focar){
    var titulo=etapas[etapaAtual].querySelector("h2");
    if(titulo){titulo.setAttribute("tabindex","-1");titulo.focus();}
  }
}
function atualizar(){aplicarRegras();atualizarPrevia();atualizarProgresso();}
document.getElementById("voltar").addEventListener("click",function(){
  registrar("voltou","de "+etapas[etapaAtual].getAttribute("data-etapa")+
    " para "+etapas[Math.max(0,etapaAtual-1)].getAttribute("data-etapa"));
  mostrarEtapa(etapaAtual-1,true);
});
document.getElementById("avancar").addEventListener("click",function(){
  var idEtapa=etapas[etapaAtual].getAttribute("data-etapa");
  var faltam=faltantes(coletar(),idEtapa);
  if(faltam.length){mostrarErros(faltam);return;}
  registrar("avancou","etapa "+idEtapa+" validada");
  mostrarEtapa(etapaAtual+1,true);
});
document.addEventListener("input",function(ev){
  if(ev.target&&ev.target.type==="color"){ev.target.setAttribute("data-ajustada","sim");}
});
document.addEventListener("change",atualizar);
document.addEventListener("input",atualizar);
registrar("iniciou","assistente em "+etapas.length+" etapas");
mostrarEtapa(0,false);

"""


def _opcao_html(pergunta: dict, opcao: dict, indice: int) -> str:
    tipo = pergunta["tipo"]
    input_tipo = "checkbox" if tipo == "escolha_multipla" else "radio"
    nome = f"p-{pergunta['id']}"
    oid = f"{nome}-{opcao['id']}"
    valor_attr = ""
    amostra = ""
    if tipo == "cor":
        valor_attr = f' data-valor="{_esc(opcao["valor"])}"'
        amostra = (
            f'<span class="amostra-cor" style="background:{_esc(opcao["valor"])}" '
            f'aria-hidden="true"></span>'
        )
    elif tipo == "fonte":
        valor_attr = f' data-valor="{_esc(opcao["valor"])}"'
        texto_amostra = opcao.get("amostra", "Aa — Título e texto de exemplo 123")
        amostra = (
            f'<span class="amostra-fonte" style="font-family:{_esc(opcao["valor"])}">'
            f"{_esc(texto_amostra)}</span>"
        )
    elif opcao.get("amostra"):
        amostra = f'<span class="amostra-fonte">{_esc(opcao["amostra"])}</span>'
    pros = "".join(f"<li>{_esc(item)}</li>" for item in opcao.get("pros", []))
    riscos = "".join(f"<li>{_esc(item)}</li>" for item in opcao.get("riscos", []))
    letra = chr(ord("A") + indice)
    partes = [
        f'<label class="opcao" for="{_esc(oid)}">',
        f'<input type="{input_tipo}" id="{_esc(oid)}" name="{_esc(nome)}" '
        f'value="{_esc(opcao["id"])}" data-titulo="{_esc(opcao["titulo"])}"{valor_attr}>',
        f' <span class="titulo">Proposta {letra} — {_esc(opcao["titulo"])}</span>',
        amostra,
        f'<span>{_esc(opcao["descricao"])}</span>',
    ]
    if pros:
        partes.append(f'<span>Prós:</span><ul class="pros">{pros}</ul>')
    if riscos:
        partes.append(f'<span>Riscos:</span><ul class="riscos">{riscos}</ul>')
    partes.append("</label>")
    return "".join(partes)


def _pergunta_html(pergunta: dict, etapa_id: str = "") -> str:
    pid = pergunta["id"]
    tipo = pergunta["tipo"]
    obrigatoria = "sim" if pergunta.get("obrigatoria") else "nao"
    extras = ""
    if tipo == "escolha_multipla":
        extras = f' data-minimo="{pergunta.get("minimo_selecoes", 0)}"'
        if pergunta.get("maximo_selecoes") is not None:
            extras += f' data-maximo="{pergunta["maximo_selecoes"]}"'
    descrita = f' aria-describedby="ajuda-{_esc(pid)}"' if pergunta.get("ajuda") else ""
    partes = [
        f'<fieldset data-pergunta="{_esc(pid)}" data-tipo="{_esc(tipo)}" '
        f'data-obrigatoria="{obrigatoria}" data-objetivo="{_esc(pergunta["objetivo"])}" '
        f'data-conceito="{_esc(pergunta["conceito_ux"])}" '
        f'data-etapa="{_esc(etapa_id)}"{extras}{descrita}>',
        f"<legend>{_esc(pergunta['titulo'])}"
        + (" (obrigatória)" if obrigatoria == "sim" else " (opcional)")
        + "</legend>",
    ]
    if pergunta.get("ajuda"):
        partes.append(f'<p class="ajuda" id="ajuda-{_esc(pid)}">{_esc(pergunta["ajuda"])}</p>')
    partes.append(
        f'<p class="objetivo">Objetivo do projeto: {_esc(pergunta["objetivo"])} '
        f'· Conceito de UX: {_esc(pergunta["conceito_ux"])}</p>'
    )
    if tipo == "sim_nao":
        itens = []
        for valor, rotulo in (("sim", "Sim"), ("nao", "Não")):
            itens.append(
                f'<label class="opcao" for="p-{_esc(pid)}-{valor}">'
                f'<input type="radio" id="p-{_esc(pid)}-{valor}" name="p-{_esc(pid)}" '
                f'value="{valor}" data-titulo="{rotulo}"> '
                f'<span class="titulo">{rotulo}</span></label>'
            )
        partes.append(f'<div class="opcoes">{"".join(itens)}</div>')
    elif tipo in ("escolha_unica", "escolha_multipla", "cor", "fonte"):
        opcoes = "".join(
            _opcao_html(pergunta, opcao, i) for i, opcao in enumerate(pergunta["opcoes"])
        )
        partes.append(f'<div class="opcoes">{opcoes}</div>')
        if tipo == "cor":
            partes.append(
                f'<label for="cor-livre-{_esc(pid)}">Ou ajuste a cor principal livremente</label>'
                f'<input type="color" id="cor-livre-{_esc(pid)}" value="#0b4ea2">'
            )
    elif tipo == "texto_livre":
        linhas = pergunta.get("linhas", 4)
        placeholder = pergunta.get("placeholder", "")
        partes.append(
            f'<label for="campo-{_esc(pid)}">Sua resposta</label>'
            f'<textarea id="campo-{_esc(pid)}" data-campo rows="{linhas}" '
            f'placeholder="{_esc(placeholder)}"></textarea>'
        )
    elif tipo == "escala":
        itens = [f'<span>{_esc(pergunta["rotulo_min"])}</span>']
        for valor in range(pergunta["escala_min"], pergunta["escala_max"] + 1):
            itens.append(
                f'<label for="escala-{_esc(pid)}-{valor}">'
                f'<input type="radio" id="escala-{_esc(pid)}-{valor}" '
                f'name="p-{_esc(pid)}" value="{valor}"> {valor}</label>'
            )
        itens.append(f'<span>{_esc(pergunta["rotulo_max"])}</span>')
        partes.append(f'<div class="escala">{"".join(itens)}</div>')
    elif tipo == "ordenacao":
        itens = []
        for opcao in pergunta["opcoes"]:
            itens.append(
                f'<li data-opcao="{_esc(opcao["id"])}">'
                '<span class="posicao" aria-hidden="true">1</span>'
                f'<span class="titulo">{_esc(opcao["titulo"])}</span>'
                f'<span>{_esc(opcao["descricao"])}</span>'
                f'<button type="button" class="mover" data-direcao="sobe" '
                f'aria-label="Subir {_esc(opcao["titulo"])} na prioridade">↑ Subir</button>'
                f'<button type="button" class="mover" data-direcao="desce" '
                f'aria-label="Descer {_esc(opcao["titulo"])} na prioridade">↓ Descer</button>'
                "</li>"
            )
        partes.append(
            '<p class="ajuda">Use os botões Subir/Descer (funciona só com teclado) '
            "para ordenar da maior para a menor prioridade.</p>"
            f'<ol class="ordenacao">{"".join(itens)}</ol>'
        )
    partes.append(
        f'<label for="comentario-{_esc(pid)}">Por quê / ajuste desejado (opcional)</label>'
        f'<textarea id="comentario-{_esc(pid)}" data-comentario rows="2"></textarea>'
    )
    partes.append("</fieldset>")
    return "".join(partes)


def gerar_html(config: dict) -> str:
    """Valida a configuração e devolve o HTML autônomo do formulário.

    O HTML é um assistente em etapas: uma etapa por vez, voltar/avançar
    com validação por etapa, progresso, prévia viva das escolhas
    visuais/de ferramentas e regras declarativas que personalizam as
    etapas seguintes. Sem JavaScript, todas as etapas ficam visíveis
    (o JS é quem esconde as demais) e a exportação continua acessível.
    """
    validar_config(config)
    projeto = config["projeto"]
    etapas = etapas_do_assistente(config)
    regras = regras_do_assistente(config)
    secao_por_id = {secao["id"]: secao for secao in config["secoes"]}
    blocos_html = []
    for numero, etapa in enumerate(etapas, start=1):
        secoes_html = []
        for sid in etapa["secoes"]:
            secao = secao_por_id[sid]
            perguntas = "".join(_pergunta_html(p, etapa["id"]) for p in secao["perguntas"])
            secoes_html.append(
                f'<section data-secao="{_esc(secao["id"])}" '
                f'aria-labelledby="secao-{_esc(secao["id"])}">'
                f'<h3 id="secao-{_esc(secao["id"])}">{_esc(secao["titulo"])}</h3>'
                f'<p>{_esc(secao["descricao"])}</p>'
                f'<p class="objetivo">Objetivo: {_esc(secao["objetivo"])} '
                f'· Conceito de UX: {_esc(secao["conceito_ux"])}</p>'
                f"{perguntas}</section>"
            )
        blocos_html.append(
            f'<div class="etapa" data-etapa-bloco data-etapa="{_esc(etapa["id"])}" '
            f'aria-labelledby="etapa-{_esc(etapa["id"])}">'
            f'<h2 id="etapa-{_esc(etapa["id"])}">Etapa {numero} de {len(etapas)} — '
            f'{_esc(etapa["titulo"])}</h2>'
            f'<p>{_esc(etapa["descricao"])}</p>'
            + "".join(secoes_html)
            + "</div>"
        )
    lista_etapas = "".join(
        f'<li>{numero}. {_esc(etapa["titulo"])}</li>'
        for numero, etapa in enumerate(etapas, start=1)
    )
    regras_json = json.dumps(regras, ensure_ascii=False).replace("</", "<\\/")
    ausentes = blocos_ausentes(config)
    aviso = ""
    if ausentes:
        aviso = (
            '<p class="objetivo">Blocos da concepção completa fora desta '
            f"configuração (decisão do gestor, registrada): {_esc(', '.join(ausentes))}.</p>"
        )
    return (
        "<!DOCTYPE html>\n"
        '<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{_esc(config['titulo'])}</title>\n"
        f"<style>{_CSS}</style>\n</head>\n"
        f'<body data-formulario="{_esc(config["id"])}" '
        f'data-projeto="{_esc(projeto["nome"])}">\n'
        '<a class="pular" href="#conteudo">Pular para o formulário</a>\n'
        '<main id="conteudo">\n'
        f"<h1>{_esc(config['titulo'])}</h1>\n"
        f"<p>{_esc(config['descricao'])}</p>\n"
        f'<p class="objetivo">Projeto: {_esc(projeto["nome"])} '
        f'({ _esc(projeto["tipo"])}) · Objetivo: {_esc(projeto["objetivo"])} '
        f'· Público: {_esc(projeto["publico"])}</p>\n'
        "<p>Assistente em etapas, preenchido pelo gestor humano a partir do "
        "cliente, na etapa 1.5 de concepção de UI: avance etapa a etapa — "
        "as escolhas visuais e de ferramentas de cada etapa personalizam as "
        "propostas, as perguntas e a prévia das seguintes. Compare as "
        "propostas, registre o porquê e exporte o artefato de decisão "
        "(JSON/Markdown, com a trilha das etapas) na última etapa. "
        "Nada é enviado a servidor: tudo fica neste arquivo/navegador.</p>\n"
        f"{aviso}\n"
        f'<ol id="lista-etapas" aria-label="Etapas do assistente">{lista_etapas}</ol>\n'
        '<label for="progresso">Progresso</label>\n'
        '<progress id="progresso" max="1" value="0"></progress>\n'
        '<p id="progresso-texto" aria-live="polite"></p>\n'
        '<aside id="previa" aria-label="Prévia viva das escolhas">'
        '<p><strong>Prévia viva</strong> — cor, fonte, menu e organização '
        "escolhidos aparecem aqui e acompanham as próximas etapas.</p>"
        f'<div class="previa-topo">{_esc(projeto["nome"])}</div>'
        '<div class="previa-corpo"><div class="previa-menu">Menu<br>· Início'
        "<br>· Projetos<br>· Ajustes</div>"
        '<div class="previa-conteudo"><strong>Título de exemplo</strong>'
        "<p>Texto de exemplo para julgar fonte, cor e organização "
        "antes de aprovar o desenho.</p></div></div>"
        '<p id="previa-notas" aria-live="polite"></p></aside>\n'
        '<div id="erros" tabindex="-1" role="alert"></div>\n'
        + "\n".join(blocos_html)
        + '\n<div class="acoes">'
        '<button type="button" class="secundario" id="voltar">← Voltar</button>'
        '<button type="button" id="avancar">Avançar →</button>'
        "</div>\n"
        '<div class="acoes" id="acoes-exportar">'
        '<button type="button" id="baixar-json">Baixar respostas (JSON)</button>'
        '<button type="button" id="baixar-md">Baixar respostas (Markdown)</button>'
        '<button type="button" class="secundario" id="copiar-json">Copiar JSON</button>'
        '<button type="button" class="secundario" id="copiar-md">Copiar Markdown</button>'
        "</div>\n"
        '<section id="exportacao-manual" hidden aria-label="Conteúdo exportado">'
        "<h2>Conteúdo exportado: <span id=\"nome-exportado\"></span></h2>"
        "<p>Se o download não funcionar neste aparelho, copie o conteúdo "
        "abaixo e envie ao gestor. Nada foi perdido.</p>"
        '<label for="conteudo-exportado">Respostas exportáveis</label>'
        '<textarea id="conteudo-exportado" readonly></textarea>'
        '<div class="acoes"><button type="button" class="secundario" '
        'id="selecionar-exportado">Selecionar tudo</button></div>'
        "</section>\n"
        '<p id="status" aria-live="polite"></p>\n'
        "</main>\n"
        f'<script type="application/json" id="regras-assistente">{regras_json}</script>\n'
        f"<script>{_JS}</script>\n"
        "</body>\n</html>\n"
    )


# --- Descoberta em etapas (insight de Samuel, 2026-12-16 23:12) ---
# Antes do formulário HTML final, múltiplos formulários em etapas:
# triagem simples/objetiva (sim/não, escolha curta) -> aprofundamento
# (objetivos, jornada, dores, referências) -> direcionamento da
# concepção. Respostas de uma etapa direcionam a próxima e a
# configuração final por regras declarativas com trilha auditável.
# Divulgação progressiva e funil de perguntas: complexidade só aparece
# quando a resposta anterior mostra que ela é necessária (carga
# cognitiva), e cada exclusão é nomeada, nunca silenciosa.

TIPOS_TRIAGEM = {"sim_nao", "escolha_unica", "escala"}
OPERADORES_REGRA = {"igual", "diferente", "contem", "maior_igual", "menor_igual"}
ACOES_REGRA = {"incluir_secao", "excluir_secao", "incluir_pergunta", "excluir_pergunta"}
_CHAVES_DESCOBERTA = {"versao", "id", "titulo", "descricao", "projeto", "etapas", "configuracao_final"}
_CHAVES_ETAPA = {
    "id", "titulo", "descricao", "objetivo", "conceito_ux", "criterio_saida",
    "secoes", "regras",
}
_CHAVES_REGRA = {"id", "quando", "acao", "escopo", "alvo", "motivo"}
_CHAVES_QUANDO = {"pergunta", "operador", "valor"}


def _perguntas_de_secoes(secoes: list) -> dict:
    return {p["id"]: p for s in secoes for p in s["perguntas"]}


def _validar_secoes(secoes: object, onde: str, erros: list[str]) -> tuple[set, set]:
    """Valida lista de seções reusando o validador de pergunta; devolve ids."""
    ids_secao: set[str] = set()
    ids_pergunta: set[str] = set()
    if not isinstance(secoes, list) or not (1 <= len(secoes) <= 20):
        erros.append(f"{onde}: 'secoes' deve ter de 1 a 20 seções")
        return ids_secao, ids_pergunta
    for indice, secao in enumerate(secoes):
        local = f"{onde}[{indice}]"
        if not isinstance(secao, dict):
            erros.append(f"{local}: seção deve ser um objeto")
            continue
        _chaves_desconhecidas(secao, _CHAVES_SECAO, local, erros)
        sid = secao.get("id")
        if not isinstance(sid, str) or not _SLUG.match(sid):
            erros.append(f"{local}: 'id' deve ser slug (a-z, 0-9, hífen)")
        elif sid in ids_secao:
            erros.append(f"{local}: id de seção duplicado '{sid}'")
        else:
            ids_secao.add(sid)
        if secao.get("bloco") not in BLOCOS:
            erros.append(f"{local}: 'bloco' desconhecido '{secao.get('bloco')}'")
        for campo in ("titulo", "descricao", "objetivo"):
            if not _texto(secao.get(campo)):
                erros.append(f"{local}: '{campo}' é obrigatório")
        if secao.get("conceito_ux") not in CONCEITOS_UX:
            erros.append(f"{local}: 'conceito_ux' deve nomear um conceito conhecido")
        perguntas = secao.get("perguntas")
        if not isinstance(perguntas, list) or not (1 <= len(perguntas) <= 12):
            erros.append(f"{local}: 'perguntas' deve ter de 1 a 12 perguntas por seção")
            continue
        for p_indice, pergunta in enumerate(perguntas):
            pid = _validar_pergunta(pergunta, f"{local}.perguntas[{p_indice}]", erros)
            if pid is not None:
                if pid in ids_pergunta:
                    erros.append(f"{local}.perguntas[{p_indice}]: id de pergunta duplicado '{pid}'")
                ids_pergunta.add(pid)
    return ids_secao, ids_pergunta


def validar_descoberta(descoberta: object) -> dict:
    """Valida o modelo de descoberta em etapas (fail-closed)."""
    erros: list[str] = []
    if not isinstance(descoberta, dict):
        raise ConfigInvalida(["descoberta: a raiz deve ser um objeto JSON"])
    _chaves_desconhecidas(descoberta, _CHAVES_DESCOBERTA, "descoberta", erros)
    if not _inteiro(descoberta.get("versao")) or descoberta.get("versao") != VERSAO_ESQUEMA:
        erros.append(f"descoberta: 'versao' deve ser {VERSAO_ESQUEMA}")
    if not isinstance(descoberta.get("id"), str) or not _SLUG.match(descoberta["id"]):
        erros.append("descoberta: 'id' deve ser slug (a-z, 0-9, hífen)")
    for campo in ("titulo", "descricao"):
        if not _texto(descoberta.get(campo)):
            erros.append(f"descoberta: '{campo}' é obrigatório")
    projeto = descoberta.get("projeto")
    if not isinstance(projeto, dict):
        erros.append("descoberta: 'projeto' deve ser um objeto")
    else:
        _chaves_desconhecidas(projeto, _CHAVES_PROJETO, "projeto", erros)
        for campo in ("nome", "tipo", "objetivo", "publico"):
            if not _texto(projeto.get(campo)):
                erros.append(f"projeto: '{campo}' é obrigatório")
    final = descoberta.get("configuracao_final")
    final_secoes: set = set()
    final_perguntas: set = set()
    if not isinstance(final, dict):
        erros.append("descoberta: 'configuracao_final' deve ser a configuração do formulário HTML final")
    else:
        try:
            validar_config(final)
            final_secoes = {s["id"] for s in final["secoes"]}
            final_perguntas = set(_perguntas_de_secoes(final["secoes"]))
        except ConfigInvalida as exc:
            erros.extend(f"configuracao_final: {e}" for e in exc.erros)
    etapas = descoberta.get("etapas")
    if not isinstance(etapas, list) or not (2 <= len(etapas) <= 5):
        erros.append("descoberta: 'etapas' deve ter de 2 a 5 etapas (descoberta é em etapas, não isolada)")
        etapas = etapas if isinstance(etapas, list) else []
    ids_etapa: list[str] = []
    perguntas_por_etapa: list[dict] = []
    secoes_por_etapa: list[set] = []
    todas_perguntas: set[str] = set()
    for indice, etapa in enumerate(etapas):
        onde = f"etapas[{indice}]"
        if not isinstance(etapa, dict):
            erros.append(f"{onde}: etapa deve ser um objeto")
            perguntas_por_etapa.append({})
            secoes_por_etapa.append(set())
            continue
        _chaves_desconhecidas(etapa, _CHAVES_ETAPA, onde, erros)
        eid = etapa.get("id")
        if not isinstance(eid, str) or not _SLUG.match(eid):
            erros.append(f"{onde}: 'id' deve ser slug (a-z, 0-9, hífen)")
            eid = f"etapa-{indice}"
        elif eid in ids_etapa:
            erros.append(f"{onde}: id de etapa duplicado '{eid}'")
        ids_etapa.append(eid)
        for campo in ("titulo", "descricao", "objetivo", "criterio_saida"):
            if not _texto(etapa.get(campo)):
                erros.append(f"{onde}: '{campo}' é obrigatório (etapa sem critério de saída não fecha)")
        if etapa.get("conceito_ux") not in CONCEITOS_UX:
            erros.append(f"{onde}: 'conceito_ux' deve nomear um conceito conhecido")
        ids_secao, _ = _validar_secoes(etapa.get("secoes"), f"{onde}.secoes", erros)
        secoes_por_etapa.append(ids_secao)
        perguntas = {}
        if isinstance(etapa.get("secoes"), list):
            for secao in etapa["secoes"]:
                if isinstance(secao, dict) and isinstance(secao.get("perguntas"), list):
                    for pergunta in secao["perguntas"]:
                        if isinstance(pergunta, dict) and isinstance(pergunta.get("id"), str):
                            if pergunta["id"] in todas_perguntas:
                                erros.append(f"{onde}: id de pergunta repetido entre etapas '{pergunta['id']}'")
                            todas_perguntas.add(pergunta["id"])
                            perguntas[pergunta["id"]] = pergunta
        perguntas_por_etapa.append(perguntas)
        if indice == 0:
            # Triagem: simples e objetiva antes de aprofundar.
            if len(perguntas) > 12:
                erros.append(f"{onde}: triagem aceita no máximo 12 perguntas simples")
            for pid, pergunta in perguntas.items():
                if pergunta.get("tipo") not in TIPOS_TRIAGEM:
                    erros.append(
                        f"{onde}: pergunta '{pid}' de triagem deve ser simples/objetiva "
                        f"({'/'.join(sorted(TIPOS_TRIAGEM))}); aprofundamento vem depois"
                    )
                if not pergunta.get("obrigatoria"):
                    erros.append(f"{onde}: pergunta de triagem '{pid}' deve ser obrigatória (direciona a próxima etapa)")
    # Regras: só olham para trás (pergunta da própria etapa ou anterior)
    # e só miram etapa posterior ou a configuração final.
    ids_regra: set[str] = set()
    for indice, etapa in enumerate(etapas):
        if not isinstance(etapa, dict):
            continue
        onde = f"etapas[{indice}]"
        regras = etapa.get("regras", [])
        if not isinstance(regras, list):
            erros.append(f"{onde}: 'regras' deve ser uma lista")
            continue
        conhecidas: dict = {}
        for anterior in perguntas_por_etapa[: indice + 1]:
            conhecidas.update(anterior)
        for r_indice, regra in enumerate(regras):
            local = f"{onde}.regras[{r_indice}]"
            if not isinstance(regra, dict):
                erros.append(f"{local}: regra deve ser um objeto")
                continue
            _chaves_desconhecidas(regra, _CHAVES_REGRA, local, erros)
            rid = regra.get("id")
            if not isinstance(rid, str) or not _SLUG.match(rid):
                erros.append(f"{local}: 'id' deve ser slug (a-z, 0-9, hífen)")
            elif rid in ids_regra:
                erros.append(f"{local}: id de regra duplicado '{rid}'")
            else:
                ids_regra.add(rid)
            if regra.get("acao") not in ACOES_REGRA:
                erros.append(f"{local}: 'acao' desconhecida '{regra.get('acao')}'")
            if not _texto(regra.get("motivo")):
                erros.append(f"{local}: 'motivo' é obrigatório (trilha auditável do direcionamento)")
            quando = regra.get("quando")
            pergunta = None
            if not isinstance(quando, dict):
                erros.append(f"{local}: 'quando' deve ser um objeto")
            else:
                _chaves_desconhecidas(quando, _CHAVES_QUANDO, f"{local}.quando", erros)
                pergunta = conhecidas.get(quando.get("pergunta"))
                if pergunta is None:
                    erros.append(
                        f"{local}: regra olha para pergunta desconhecida ou de etapa futura "
                        f"'{quando.get('pergunta')}'"
                    )
                if quando.get("operador") not in OPERADORES_REGRA:
                    erros.append(f"{local}: 'operador' desconhecido '{quando.get('operador')}'")
                if "valor" not in quando:
                    erros.append(f"{local}: 'quando.valor' é obrigatório")
                elif pergunta is not None:
                    _validar_valor_regra(pergunta, quando, local, erros)
            escopo = regra.get("escopo")
            alvo = regra.get("alvo")
            acao = regra.get("acao")
            if escopo == "final":
                validos = final_secoes if acao and acao.endswith("_secao") else final_perguntas
                if alvo not in validos:
                    erros.append(f"{local}: alvo '{alvo}' não existe na configuração final")
            elif isinstance(escopo, str) and escopo in ids_etapa:
                destino = ids_etapa.index(escopo)
                if destino <= indice:
                    erros.append(f"{local}: escopo '{escopo}' não é etapa posterior (direcionamento só avança)")
                else:
                    validos = (
                        secoes_por_etapa[destino]
                        if acao and acao.endswith("_secao")
                        else set(perguntas_por_etapa[destino])
                    )
                    if alvo not in validos:
                        erros.append(f"{local}: alvo '{alvo}' não existe na etapa '{escopo}'")
            else:
                erros.append(f"{local}: 'escopo' deve ser 'final' ou id de etapa posterior")
    if erros:
        raise ConfigInvalida(erros)
    return descoberta


def _validar_valor_regra(pergunta: dict, quando: dict, local: str, erros: list[str]) -> None:
    tipo, operador, valor = pergunta.get("tipo"), quando.get("operador"), quando.get("valor")
    if isinstance(valor, (list, dict)):
        erros.append(f"{local}: 'quando.valor' deve ser valor simples da pergunta, não lista/objeto")
        return
    if tipo == "sim_nao":
        if operador not in ("igual", "diferente") or valor not in ("sim", "nao"):
            erros.append(f"{local}: pergunta sim_nao exige operador igual/diferente e valor 'sim'/'nao'")
    elif tipo in ("escolha_unica", "cor", "fonte"):
        opcoes = {o["id"] for o in pergunta.get("opcoes", []) if isinstance(o, dict)}
        if operador not in ("igual", "diferente") or valor not in opcoes:
            erros.append(f"{local}: valor deve ser id de opção existente com operador igual/diferente")
    elif tipo in ("escolha_multipla", "ordenacao"):
        opcoes = {o["id"] for o in pergunta.get("opcoes", []) if isinstance(o, dict)}
        if operador != "contem" or valor not in opcoes:
            erros.append(f"{local}: {tipo} exige operador 'contem' e valor id de opção existente")
    elif tipo == "escala":
        if operador not in ("igual", "diferente", "maior_igual", "menor_igual") or not _inteiro(valor):
            erros.append(f"{local}: escala exige valor inteiro e operador de comparação")
        elif not (pergunta.get("escala_min", 0) <= valor <= pergunta.get("escala_max", 10)):
            erros.append(f"{local}: valor fora da faixa da escala")
    elif tipo == "texto_livre":
        if operador not in ("igual", "diferente", "contem") or not _texto(valor):
            erros.append(f"{local}: texto_livre exige operador igual/diferente/contem e valor textual")
    elif operador not in ("igual", "diferente"):
        erros.append(f"{local}: operador '{operador}' não se aplica ao tipo '{tipo}'")


def _normalizar_resposta(valor: object) -> object:
    """Aceita artefato exportado ({id,titulo}), lista dele, ou valor simples."""
    if isinstance(valor, dict):
        if "proposta" in valor:
            proposta = valor.get("proposta")
            return proposta.get("id") if isinstance(proposta, dict) else None
        return valor.get("id")
    if isinstance(valor, list):
        return [_normalizar_resposta(item) for item in valor]
    if isinstance(valor, str) and valor.strip().lstrip("-").isdigit():
        return int(valor)
    return valor


def _coletar_respostas(artefatos: list) -> dict:
    """Junta artefatos exportados ({respostas:[...]}) ou mapas simples id->valor."""
    respostas: dict = {}
    for artefato in artefatos:
        if not isinstance(artefato, dict):
            raise ConfigInvalida(["respostas: cada artefato deve ser um objeto JSON"])
        itens = artefato.get("respostas")
        if isinstance(itens, list):
            pares = []
            for item in itens:
                if not isinstance(item, dict) or not isinstance(item.get("id"), str) \
                        or "resposta" not in item:
                    raise ConfigInvalida(
                        ["respostas: item de artefato sem 'id'/'resposta' (fail-closed)"]
                    )
                pares.append((item["id"], item["resposta"]))
        else:
            pares = list(artefato.items())
        for chave, valor in pares:
            normalizada = _normalizar_resposta(valor)
            if chave in respostas and respostas[chave] != normalizada:
                raise ConfigInvalida(
                    [f"respostas: '{chave}' respondida com valores conflitantes "
                     "entre artefatos (fail-closed)"]
                )
            respostas[chave] = normalizada
    return respostas


def _regra_dispara(quando: dict, respostas: dict) -> tuple[bool, object]:
    pid = quando["pergunta"]
    if pid not in respostas or respostas[pid] in (None, "", []):
        raise ConfigInvalida(
            [f"resposta ausente para '{pid}': direcionamento não adivinha pelo cliente (fail-closed)"]
        )
    resposta, valor, operador = respostas[pid], quando["valor"], quando["operador"]
    if operador == "igual":
        return resposta == valor, resposta
    if operador == "diferente":
        return resposta != valor, resposta
    if operador == "contem":
        if isinstance(resposta, list):
            return valor in resposta, resposta
        return isinstance(resposta, str) and valor.lower() in resposta.lower(), resposta
    if not _inteiro(resposta):
        raise ConfigInvalida([f"resposta de '{pid}' deveria ser inteira para comparar (valor omitido)"])
    if operador == "maior_igual":
        return resposta >= valor, resposta
    return resposta <= valor, resposta


def _validar_resposta(pergunta: dict, resposta: object) -> None:
    """Resposta fora do domínio da pergunta é fail-closed, não chute."""
    pid, tipo = pergunta["id"], pergunta.get("tipo")
    opcoes = {o["id"] for o in pergunta.get("opcoes", []) if isinstance(o, dict)}
    valida = True
    if tipo == "sim_nao":
        valida = resposta in ("sim", "nao")
    elif tipo in ("escolha_unica", "cor", "fonte"):
        valida = isinstance(resposta, str) and resposta in opcoes
    elif tipo == "escolha_multipla":
        # O artefato exportado pode ser editado à mão: os limites que o
        # HTML impõe (mínimo/máximo, sem repetir opção) valem também aqui,
        # senão o direcionamento aceita resposta que o formulário recusaria.
        minimo = pergunta.get("minimo_selecoes", 0)
        maximo = pergunta.get("maximo_selecoes")
        valida = isinstance(resposta, list) and bool(resposta) \
            and all(isinstance(item, str) and item in opcoes for item in resposta) \
            and len(set(resposta)) == len(resposta) \
            and len(resposta) >= minimo \
            and (maximo is None or len(resposta) <= maximo)
    elif tipo == "ordenacao":
        # Ordenação exportada é a permutação completa das opções; lista
        # parcial ou com repetição não é a ordenação que o cliente viu.
        valida = isinstance(resposta, list) \
            and len(resposta) == len(opcoes) \
            and all(isinstance(item, str) for item in resposta) \
            and set(resposta) == opcoes
    elif tipo == "escala":
        valida = _inteiro(resposta) and pergunta.get("escala_min", 0) <= resposta \
            <= pergunta.get("escala_max", 10)
    elif tipo == "texto_livre":
        valida = _texto(resposta, maximo=_RESPOSTA_TEXTO_MAX, multilinha=True)
    if not valida:
        raise ConfigInvalida(
            [f"resposta de '{pid}' fora do domínio da pergunta {tipo} "
             "(valor omitido; fail-closed)"]
        )


def _podar_assistente(final: dict) -> list[dict]:
    """Poda o assistente declarado às seções/perguntas que restaram.

    O direcionamento da descoberta pode excluir seção/pergunta citada em
    ``assistente.etapas``/``regras`` da configuração final; sem poda, o
    HTML final direcionado falharia na validação em vez de nascer em
    etapas. Etapa que fica vazia e regra cuja origem/alvo saiu são
    removidas e nomeadas (nunca em silêncio); se restar menos de duas
    etapas, o bloco sai e vale o padrão de uma seção por etapa.
    """
    assistente = final.get("assistente")
    if not isinstance(assistente, dict):
        return []
    removidos: list[dict] = []
    secoes_restantes = {secao["id"] for secao in final["secoes"]}
    perguntas_restantes = set(_perguntas_de_secoes(final["secoes"]))
    etapas = []
    for etapa in assistente.get("etapas", []):
        mantidas = [sid for sid in etapa.get("secoes", []) if sid in secoes_restantes]
        if mantidas:
            etapas.append({**etapa, "secoes": mantidas})
        else:
            removidos.append({
                "tipo": "etapa_assistente", "id": etapa.get("id"),
                "motivo": "todas as seções da etapa foram direcionadas para fora",
            })
    if len(etapas) < 2:
        removidos.append({
            "tipo": "assistente", "id": "assistente",
            "motivo": "menos de duas etapas após o direcionamento; "
                      "vale o padrão de uma seção por etapa",
        })
        final.pop("assistente", None)
        return removidos
    assistente["etapas"] = etapas
    regras = []
    for regra in assistente.get("regras", []):
        alvo = regra.get("alvo")
        alvo_pergunta = alvo.split(":", 1)[0] if regra.get("acao") == "destacar_proposta" \
            and isinstance(alvo, str) else alvo
        alvo_existe = alvo in secoes_restantes if str(regra.get("acao", "")).endswith("_secao") \
            else alvo_pergunta in perguntas_restantes
        if regra.get("quando", {}).get("pergunta") in perguntas_restantes and alvo_existe:
            regras.append(regra)
        else:
            removidos.append({
                "tipo": "regra_assistente", "id": regra.get("id"),
                "motivo": "pergunta de origem ou alvo direcionado para fora",
            })
    assistente["regras"] = regras
    return removidos


def aplicar_direcionamento(
    descoberta: dict, artefatos_respostas: list, escopos: set | None = None
) -> dict:
    """Aplica as regras e devolve etapas direcionadas, config final e trilha.

    Tudo começa incluído; regra disparada inclui/exclui seção ou pergunta
    na etapa posterior ou na configuração final, na ordem declarada.
    A trilha nomeia cada regra avaliada e o destino de cada bloco.
    Com ``escopos``, avalia só as regras que miram esses destinos: gerar
    a etapa seguinte não exige resposta de etapa que ainda não aconteceu.
    """
    validar_descoberta(descoberta)
    respostas = _coletar_respostas(artefatos_respostas)
    perguntas = {}
    for etapa in descoberta["etapas"]:
        perguntas.update(_perguntas_de_secoes(etapa["secoes"]))
    desconhecidas = sorted(set(respostas) - set(perguntas))
    if desconhecidas:
        raise ConfigInvalida(
            [f"respostas: pergunta desconhecida na descoberta '{_rotulo_seguro(pid)}' (fail-closed)"
             for pid in desconhecidas]
        )
    for pid, resposta in respostas.items():
        if resposta not in (None, "", []):
            _validar_resposta(perguntas[pid], resposta)
    excluidos: dict[tuple, str] = {}
    trilha: list[dict] = []
    for etapa in descoberta["etapas"]:
        for regra in etapa.get("regras", []):
            if escopos is not None and regra["escopo"] not in escopos:
                continue
            disparou, resposta = _regra_dispara(regra["quando"], respostas)
            chave = (regra["escopo"], regra["acao"].split("_", 1)[1], regra["alvo"])
            if disparou:
                if regra["acao"].startswith("excluir"):
                    excluidos[chave] = regra["motivo"]
                else:
                    excluidos.pop(chave, None)
            trilha.append(
                {
                    "regra": regra["id"],
                    "etapa_origem": etapa["id"],
                    "pergunta": regra["quando"]["pergunta"],
                    "resposta": resposta,
                    "operador": regra["quando"]["operador"],
                    "valor": regra["quando"]["valor"],
                    "disparou": disparou,
                    "acao": regra["acao"],
                    "escopo": regra["escopo"],
                    "alvo": regra["alvo"],
                    "motivo": regra["motivo"],
                }
            )

    def direcionar(secoes: list, escopo: str) -> tuple[list, list]:
        resultado, removidos = [], []
        for secao in secoes:
            if (escopo, "secao", secao["id"]) in excluidos:
                removidos.append({"tipo": "secao", "id": secao["id"],
                                  "motivo": excluidos[(escopo, "secao", secao["id"])]})
                continue
            copia = copy.deepcopy(secao)
            mantidas = []
            for pergunta in copia["perguntas"]:
                chave = (escopo, "pergunta", pergunta["id"])
                if chave in excluidos:
                    removidos.append({"tipo": "pergunta", "id": pergunta["id"],
                                      "motivo": excluidos[chave]})
                else:
                    mantidas.append(pergunta)
            if mantidas:
                copia["perguntas"] = mantidas
                resultado.append(copia)
            else:
                removidos.append({"tipo": "secao", "id": secao["id"],
                                  "motivo": "todas as perguntas direcionadas para fora"})
        return resultado, removidos

    etapas_direcionadas = {}
    for etapa in descoberta["etapas"]:
        secoes, removidos = direcionar(etapa["secoes"], etapa["id"])
        etapas_direcionadas[etapa["id"]] = {"secoes": secoes, "removidos": removidos}
    final = copy.deepcopy(descoberta["configuracao_final"])
    secoes_finais, removidos_finais = direcionar(final["secoes"], "final")
    if not secoes_finais:
        raise ConfigInvalida(["direcionamento excluiu todas as seções do formulário final"])
    final["secoes"] = secoes_finais
    removidos_finais.extend(_podar_assistente(final))
    validar_config(final)
    return {
        "respostas": respostas,
        "trilha": trilha,
        "etapas": etapas_direcionadas,
        "configuracao_final": final,
        "removidos_final": removidos_finais,
        "blocos_ausentes_final": blocos_ausentes(final),
    }


def config_da_etapa(descoberta: dict, etapa_id: str, artefatos_respostas: list | None = None) -> dict:
    """Configuração de formulário de uma etapa, já direcionada pelas respostas anteriores."""
    validar_descoberta(descoberta)
    indice = next(
        (i for i, e in enumerate(descoberta["etapas"]) if e["id"] == etapa_id), None
    )
    if indice is None:
        raise ConfigInvalida([f"etapa desconhecida '{_rotulo_seguro(etapa_id)}'"])
    etapa = descoberta["etapas"][indice]
    secoes = copy.deepcopy(etapa["secoes"])
    if indice > 0:
        # Etapa seguinte nasce das respostas anteriores: só as regras que
        # miram esta etapa são avaliadas, e resposta ausente é fail-closed
        # (gerar sem direcionamento seria formulário isolado de novo).
        resultado = aplicar_direcionamento(
            descoberta, artefatos_respostas or [], escopos={etapa_id}
        )
        secoes = resultado["etapas"][etapa_id]["secoes"]
        if not secoes:
            raise ConfigInvalida([f"direcionamento excluiu todas as seções da etapa '{etapa_id}'"])
    config = {
        "versao": VERSAO_ESQUEMA,
        "id": f"{descoberta['id']}-{etapa_id}",
        "titulo": etapa["titulo"],
        "descricao": etapa["descricao"] + f" Critério de saída: {etapa['criterio_saida']}",
        "projeto": copy.deepcopy(descoberta["projeto"]),
        "secoes": secoes,
    }
    validar_config(config)
    return config


def trilha_markdown(descoberta: dict, resultado: dict) -> str:
    """Artefato auditável do direcionamento: por que cada bloco entrou ou saiu."""
    linhas = [
        f"# Trilha de direcionamento — {descoberta['titulo']}",
        "",
        "Gestor humano conduziu as etapas com o cliente; agente não respondeu pelo cliente.",
        "Cada regra avaliada, disparada ou não, com a resposta que a decidiu:",
        "",
    ]
    for item in resultado["trilha"]:
        estado = "DISPAROU" if item["disparou"] else "não disparou"
        linhas.append(
            f"- `{item['regra']}` ({estado}): {item['pergunta']}={item['resposta']!r} "
            f"{item['operador']} {item['valor']!r} -> {item['acao']} "
            f"{item['alvo']} em {item['escopo']}. Motivo: {item['motivo']}"
        )
    for etapa_id, direcionada in resultado["etapas"].items():
        if direcionada["removidos"]:
            linhas += ["", f"Removidos da etapa {etapa_id} (nomeados):", ""]
            for removido in direcionada["removidos"]:
                linhas.append(f"- {removido['tipo']} `{removido['id']}`: {removido['motivo']}")
    linhas += ["", "Removidos da configuração final (nomeados, nunca silenciosos):", ""]
    if resultado["removidos_final"]:
        for removido in resultado["removidos_final"]:
            linhas.append(f"- {removido['tipo']} `{removido['id']}`: {removido['motivo']}")
    else:
        linhas.append("- nenhum")
    if resultado["blocos_ausentes_final"]:
        linhas += ["", "Blocos da concepção completa fora do formulário final: "
                   + ", ".join(resultado["blocos_ausentes_final"])]
    return "\n".join(linhas) + "\n"


def _objeto_sem_chave_duplicada(pares: list) -> dict:
    objeto: dict = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError(f"chave JSON duplicada '{_rotulo_seguro(chave)}' (fail-closed)")
        objeto[chave] = valor
    return objeto


def _constante_invalida(nome: str) -> None:
    raise ValueError(f"constante JSON inválida '{nome}' (fail-closed)")


def _carregar_json(caminho: str) -> object:
    """Lê JSON estrito: sem chave duplicada nem NaN/Infinity.

    O ``json.loads`` padrão aceita os dois em silêncio — chave duplicada
    ficaria com o último valor (contornando, por exemplo, a detecção de
    respostas conflitantes) e NaN/Infinity não são JSON válido.
    """
    return json.loads(
        Path(caminho).read_text(encoding="utf-8"),
        object_pairs_hook=_objeto_sem_chave_duplicada,
        parse_constant=_constante_invalida,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Valida a configuração e gera o formulário de concepção de UI "
        "(configuração única ou descoberta em etapas com direcionamento)."
    )
    parser.add_argument("config", help="arquivo JSON de configuração ou de descoberta em etapas")
    parser.add_argument("--saida", help="arquivo HTML de saída")
    parser.add_argument("--validar", action="store_true", help="só validar, sem gerar HTML")
    parser.add_argument("--etapa", help="gerar o formulário desta etapa da descoberta")
    parser.add_argument(
        "--respostas", action="append", default=[],
        help="artefato JSON de respostas de etapa anterior (repetível)",
    )
    parser.add_argument("--config-direcionada", help="gravar a configuração final direcionada (JSON)")
    parser.add_argument("--trilha", help="gravar a trilha auditável do direcionamento (Markdown)")
    args = parser.parse_args(argv)
    try:
        dados = _carregar_json(args.config)
        artefatos = [_carregar_json(caminho) for caminho in args.respostas]
    except (OSError, ValueError, RecursionError) as exc:
        print(f"erro: não foi possível ler a configuração/respostas: {exc}", file=sys.stderr)
        return 2
    try:
        if isinstance(dados, dict) and "etapas" in dados:
            validar_descoberta(dados)
            if args.validar and not (args.etapa or args.config_direcionada or args.trilha or args.saida):
                print("descoberta em etapas válida")
                return 0
            if args.etapa:
                if args.config_direcionada:
                    print("erro: --config-direcionada é a configuração final; "
                          "com --etapa use só --saida/--trilha", file=sys.stderr)
                    return 2
                config = config_da_etapa(dados, args.etapa, artefatos or None)
                if args.trilha:
                    resultado = aplicar_direcionamento(
                        dados, artefatos, escopos={args.etapa}
                    )
                    Path(args.trilha).write_text(
                        trilha_markdown(dados, resultado), encoding="utf-8"
                    )
                    print(f"trilha de direcionamento gravada: {args.trilha}")
            else:
                if not artefatos:
                    print("erro: descoberta exige --etapa ou --respostas das etapas anteriores",
                          file=sys.stderr)
                    return 2
                resultado = aplicar_direcionamento(dados, artefatos)
                config = resultado["configuracao_final"]
                if args.config_direcionada:
                    Path(args.config_direcionada).write_text(
                        json.dumps(config, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8"
                    )
                    print(f"configuração direcionada gravada: {args.config_direcionada}")
                if args.trilha:
                    Path(args.trilha).write_text(
                        trilha_markdown(dados, resultado), encoding="utf-8"
                    )
                    print(f"trilha de direcionamento gravada: {args.trilha}")
                for removido in resultado["removidos_final"]:
                    print(f"aviso: {removido['tipo']} '{removido['id']}' fora do formulário "
                          f"final: {removido['motivo']}")
        else:
            if args.etapa or args.respostas or args.config_direcionada or args.trilha:
                print("erro: --etapa/--respostas/--config-direcionada/--trilha exigem "
                      "configuração de descoberta em etapas", file=sys.stderr)
                return 2
            config = validar_config(dados)
    except ConfigInvalida as exc:
        for erro in exc.erros:
            print(f"configuração inválida: {erro}", file=sys.stderr)
        return 2
    ausentes = blocos_ausentes(config)
    if ausentes:
        print(f"aviso: blocos fora desta configuração: {', '.join(ausentes)}")
    if args.validar:
        print("configuração válida")
        return 0
    if not args.saida:
        if args.config_direcionada or args.trilha:
            return 0
        print("erro: informe --saida FORM.html ou use --validar", file=sys.stderr)
        return 2
    Path(args.saida).write_text(gerar_html(config), encoding="utf-8")
    print(f"formulário gerado: {args.saida}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
