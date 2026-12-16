#!/usr/bin/env python3
"""Valida o registro de dado pessoal e LGPD de um projeto (VTX-291), fail-closed.

Contrato (knowledge/seguranca/lgpd-por-projeto.md, secoes 3 e 10): cada
projeto de cliente mantem um registro proprio, uma linha por categoria de
dado e finalidade, com finalidade especifica, necessidade, base legal com
artigo compativel com a classe do dado, papeis, sistemas/pais, acesso por
funcao e ambiente, retencao com prazo ou evento de termino, eliminacao com
ciclo de backup, direitos/incidentes e checklist de entrega sem item
pendente. Placeholder, finalidade generica, retencao indefinida, acesso
generico, acesso de desenvolvimento/QA/agente de IA a producao
sem excecao aprovada (qualquer operacao, inclusive em texto livre), transferencia internacional sem mecanismo e dado
pessoal real no proprio registro reprovam a validacao.

O validador confere completude e coerencia interna; nao escolhe base legal,
nao certifica conformidade e nao substitui a decisao do controlador nem a
aprovacao A2 de Samuel para tratamento real.

Uso: python scripts/validar_registro_lgpd.py <registro.yaml>
"""

import argparse
import re
import sys
import unicodedata
from pathlib import Path

import yaml

CLASSES = {"comum", "sensivel", "crianca_adolescente", "sigilo", "autenticacao_financeiro"}
ARTIGOS_POR_CLASSE = {
    "comum": {7},
    "sensivel": {11},
    "crianca_adolescente": {14},
    "sigilo": {7, 11},
    "autenticacao_financeiro": {7, 11},
}
HIPOTESES_POR_ARTIGO = {
    7: {
        "consentimento",
        "obrigacao_legal_regulatoria",
        "politicas_publicas",
        "estudos_pesquisa",
        "execucao_contrato",
        "exercicio_direitos_processo",
        "protecao_vida",
        "tutela_saude",
        "legitimo_interesse",
        "protecao_credito",
    },
    11: {
        "consentimento_especifico_destacado",
        "obrigacao_legal_regulatoria",
        "politicas_publicas",
        "estudos_pesquisa",
        "exercicio_direitos_processo",
        "protecao_vida",
        "tutela_saude_profissional",
        "prevencao_fraude_seguranca",
    },
    14: {"consentimento_especifico_destacado_responsavel"},
}
OPERACOES = {
    "coleta",
    "consulta",
    "alteracao",
    "compartilhamento",
    "exportacao",
    "eliminacao",
    "administracao",
}
AMBIENTES = {"producao", "homologacao", "desenvolvimento"}
FUNCOES_GENERICAS = {"todos", "equipe", "admin", "administrador", "geral", "usuarios"}
TOKENS_GENERICOS = {"todos", "todas", "equipe", "admin", "geral", "usuarios"}
TOKENS_SEM_PRODUCAO = {
    "desenvolvimento",
    "desenvolvedor",
    "desenvolvedores",
    "dev",
    "qa",
    "quality",
    "assurance",
    "teste",
    "testes",
}
ACOES_VENCIMENTO = {"eliminar", "anonimizar", "bloquear"}
EVENTOS_TERMINO = {
    "encerramento_contrato",
    "fim_finalidade",
    "revogacao_consentimento",
    "conclusao_atendimento",
}
CHECKLIST_ENTREGA = (
    "inventario_finalidade_base_legal",
    "papeis_controlador_operador",
    "fornecedores_transferencias",
    "retencao_eliminacao",
    "matriz_acesso",
    "isolamento_testado",
    "logs_sanitizados",
    "direitos_titular",
    "incidente_runbook",
    "pacote_evidencias",
    "pendencias_aceite_controlador",
)
FINALIDADES_GENERICAS = {
    "melhorar o servico",
    "melhorar o serviço",
    "operacao do sistema",
    "operação do sistema",
    "uso interno",
    "funcionamento do sistema",
}
PADRAO_CPF = re.compile(r"\b(?:\d{3}\.\d{3}\.\d{3}-\d{2}|\d{11})\b")
PADRAO_PLACEHOLDER = re.compile(
    r"<[^>]+>|\b(?:todo|fixme|xxx|tbd)\b|a preencher|preencher depois|lorem ipsum",
    re.IGNORECASE,
)
ITENS_NAO_DISPENSAVEIS = {
    "inventario_finalidade_base_legal",
    "papeis_controlador_operador",
    "retencao_eliminacao",
    "matriz_acesso",
    "direitos_titular",
    "incidente_runbook",
    "pendencias_aceite_controlador",
}
PADRAO_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
PADRAO_PRAZO = re.compile(r"^\d+\s+(dias|meses|anos)$")


def _texto(valor: object) -> str:
    return valor.strip() if isinstance(valor, str) else ""


def _normalizar(texto: str) -> str:
    sem_acento = "".join(
        caractere
        for caractere in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(caractere)
    )
    return re.sub(r"[^a-z0-9]+", "_", sem_acento.casefold()).strip("_")


def _funcao_generica(funcao: str) -> bool:
    normalizada = _normalizar(funcao)
    return normalizada in FUNCOES_GENERICAS or bool(set(normalizada.split("_")) & TOKENS_GENERICOS)


def _funcao_sem_producao(funcao: str) -> bool:
    tokens = set(_normalizar(funcao).split("_"))
    return bool(
        tokens & TOKENS_SEM_PRODUCAO
        or {"agente", "ia"} <= tokens
        or {"inteligencia", "artificial"} <= tokens
        or tokens == {"ia"}
    )


def _strings(valor: object):
    if isinstance(valor, str):
        yield valor
    elif isinstance(valor, dict):
        for chave, item in valor.items():
            yield from _strings(chave)
            yield from _strings(item)
    elif isinstance(valor, list):
        for item in valor:
            yield from _strings(item)


def _exigir_texto(erros: list[str], contexto: str, campo: str, valor: object, minimo: int = 3) -> str:
    texto = _texto(valor)
    if len(texto) < minimo:
        erros.append(f"{contexto}: campo '{campo}' ausente ou insuficiente")
    return texto


def _validar_acesso(erros: list[str], contexto: str, acesso: object) -> None:
    if not isinstance(acesso, list) or not acesso:
        erros.append(f"{contexto}: matriz de acesso ausente ou vazia")
        return
    for indice, item in enumerate(acesso, 1):
        onde = f"{contexto} acesso {indice}"
        if not isinstance(item, dict):
            erros.append(f"{onde}: deve ser um mapa funcao/ambiente/operacoes/justificativa")
            continue
        funcao = _exigir_texto(erros, onde, "funcao", item.get("funcao"))
        if _funcao_generica(funcao):
            erros.append(f"{onde}: funcao generica nao e acesso por funcao: {funcao!r}")
        ambiente = _texto(item.get("ambiente"))
        if ambiente not in AMBIENTES:
            erros.append(f"{onde}: ambiente fora do vocabulario: {ambiente!r}")
        operacoes = item.get("operacoes")
        if not isinstance(operacoes, list) or not operacoes:
            erros.append(f"{onde}: operacoes ausentes")
            operacoes = []
        for operacao in operacoes:
            if operacao not in OPERACOES:
                erros.append(f"{onde}: operacao fora do vocabulario: {operacao!r}")
        _exigir_texto(erros, onde, "justificativa", item.get("justificativa"), minimo=15)
        if _funcao_sem_producao(funcao) and ambiente == "producao" and operacoes:
            excepcional = item.get("excepcional")
            if not isinstance(excepcional, dict):
                erros.append(
                    f"{onde}: {funcao} com acesso a producao exige excecao com "
                    "justificativa, escopo, janela, responsavel, trilha de auditoria e aprovacao"
                )
            else:
                for campo in (
                    "justificativa",
                    "escopo",
                    "janela",
                    "responsavel",
                    "trilha_auditoria",
                    "aprovacao",
                ):
                    _exigir_texto(erros, onde, f"excepcional.{campo}", excepcional.get(campo), minimo=8)


def _validar_registro(erros: list[str], registro: object, vistos: set[str], pares: set[tuple[str, str]]) -> None:
    if not isinstance(registro, dict):
        erros.append("registro deve ser um mapa por categoria/finalidade")
        return
    id_registro = _texto(registro.get("id"))
    contexto = id_registro or "registro sem id"
    if not re.fullmatch(r"DADO-\d{2,}", id_registro):
        erros.append(f"{contexto}: id deve seguir o padrao DADO-NN")
    elif id_registro in vistos:
        erros.append(f"{contexto}: id duplicado")
    vistos.add(id_registro)

    categoria = _exigir_texto(erros, contexto, "categoria", registro.get("categoria"), minimo=10)
    _exigir_texto(erros, contexto, "titulares", registro.get("titulares"), minimo=5)
    finalidade = _exigir_texto(erros, contexto, "finalidade", registro.get("finalidade"), minimo=25)
    if any(_normalizar(generica) in _normalizar(finalidade) for generica in FINALIDADES_GENERICAS):
        erros.append(f"{contexto}: finalidade generica nao sustenta tratamento: {finalidade!r}")
    _exigir_texto(erros, contexto, "necessidade", registro.get("necessidade"), minimo=20)
    par = (categoria.casefold(), finalidade.casefold())
    if par in pares:
        erros.append(f"{contexto}: categoria/finalidade duplicada; uma linha por finalidade")
    pares.add(par)

    classe = _texto(registro.get("classe"))
    if classe not in CLASSES:
        erros.append(f"{contexto}: classe fora do vocabulario: {classe!r}")

    base = registro.get("base_legal")
    if not isinstance(base, dict):
        erros.append(f"{contexto}: base_legal ausente (decisao do controlador, com artigo)")
        base = {}
    hipotese = _texto(base.get("hipotese"))
    artigo = base.get("artigo")
    if type(artigo) is not int:
        erros.append(f"{contexto}: base_legal.artigo deve ser inteiro: {artigo!r}")
        artigo = None
    if classe in ARTIGOS_POR_CLASSE and artigo not in ARTIGOS_POR_CLASSE[classe]:
        erros.append(
            f"{contexto}: artigo {artigo!r} incompativel com a classe {classe!r} "
            f"(esperado {sorted(ARTIGOS_POR_CLASSE[classe])})"
        )
    if artigo in HIPOTESES_POR_ARTIGO and hipotese not in HIPOTESES_POR_ARTIGO[artigo]:
        erros.append(f"{contexto}: hipotese {hipotese!r} fora do vocabulario do art. {artigo}")
    _exigir_texto(erros, contexto, "base_legal.decisao_controlador", base.get("decisao_controlador"), minimo=10)
    if hipotese == "legitimo_interesse":
        _exigir_texto(erros, contexto, "base_legal.balanceamento", base.get("balanceamento"), minimo=20)
    if hipotese.startswith("consentimento"):
        _exigir_texto(erros, contexto, "base_legal.revogacao", base.get("revogacao"), minimo=15)
    if classe == "crianca_adolescente":
        _exigir_texto(
            erros, contexto, "base_legal.justificativa_juridica", base.get("justificativa_juridica"), minimo=20
        )

    operadores = registro.get("operadores")
    if not isinstance(operadores, list):
        erros.append(f"{contexto}: operadores deve ser lista (vazia so com justificativa)")
    elif not operadores:
        _exigir_texto(erros, contexto, "operadores_justificativa", registro.get("operadores_justificativa"), minimo=15)
    else:
        for indice, operador in enumerate(operadores, 1):
            onde = f"{contexto} operador {indice}"
            if not isinstance(operador, dict):
                erros.append(f"{onde}: deve ser mapa nome/papel")
                continue
            _exigir_texto(erros, onde, "nome", operador.get("nome"))
            _exigir_texto(erros, onde, "papel", operador.get("papel"), minimo=5)

    sistemas = registro.get("sistemas")
    if not isinstance(sistemas, list) or not sistemas:
        erros.append(f"{contexto}: sistemas ausentes (origem, destino e pais sao obrigatorios)")
    else:
        for indice, sistema in enumerate(sistemas, 1):
            onde = f"{contexto} sistema {indice}"
            if not isinstance(sistema, dict):
                erros.append(f"{onde}: deve ser mapa nome/pais")
                continue
            _exigir_texto(erros, onde, "nome", sistema.get("nome"))
            pais = _texto(sistema.get("pais"))
            if not re.fullmatch(r"[A-Z]{2}", pais):
                erros.append(f"{onde}: pais deve ser codigo de duas letras maiusculas: {pais!r}")
            elif pais != "BR":
                _exigir_texto(
                    erros, onde, "transferencia_mecanismo", sistema.get("transferencia_mecanismo"), minimo=15
                )

    _validar_acesso(erros, contexto, registro.get("acesso"))

    retencao = registro.get("retencao")
    if not isinstance(retencao, dict):
        erros.append(f"{contexto}: retencao ausente")
        retencao = {}
    prazo = _texto(retencao.get("prazo_ou_evento"))
    if prazo.casefold() in {"indefinido", "indeterminado", "permanente"}:
        erros.append(f"{contexto}: retencao indefinida nao e prazo nem evento de termino")
    elif PADRAO_PRAZO.fullmatch(prazo) and int(prazo.split()[0]) < 1:
        erros.append(f"{contexto}: prazo_ou_evento deve ser positivo: {prazo!r}")
    elif not (PADRAO_PRAZO.fullmatch(prazo) or prazo in EVENTOS_TERMINO):
        erros.append(
            f"{contexto}: prazo_ou_evento deve ser '<n> dias|meses|anos' ou evento "
            f"{sorted(EVENTOS_TERMINO)}: {prazo!r}"
        )
    _exigir_texto(erros, contexto, "retencao.fundamento", retencao.get("fundamento"), minimo=15)
    if _texto(retencao.get("acao_vencimento")) not in ACOES_VENCIMENTO:
        erros.append(f"{contexto}: acao_vencimento fora do vocabulario: {retencao.get('acao_vencimento')!r}")

    eliminacao = registro.get("eliminacao")
    if not isinstance(eliminacao, dict):
        erros.append(f"{contexto}: eliminacao ausente")
        eliminacao = {}
    _exigir_texto(erros, contexto, "eliminacao.metodo", eliminacao.get("metodo"), minimo=15)
    _exigir_texto(erros, contexto, "eliminacao.backup_ciclo", eliminacao.get("backup_ciclo"), minimo=10)
    _exigir_texto(erros, contexto, "evidencia", registro.get("evidencia"), minimo=10)


def validar(dados: object) -> list[str]:
    """Retorna a lista de erros; vazia significa registro completo e coerente."""
    erros: list[str] = []
    if not isinstance(dados, dict):
        return ["registro deve ser um mapa YAML com projeto, registros e checklist_entrega"]

    for texto in _strings(dados):
        if (
            "[" in texto
            or "]" in texto
            or texto.strip().casefold() in {"tbd", "a definir", "xxx"}
            or PADRAO_PLACEHOLDER.search(texto)
        ):
            erros.append(f"placeholder nao preenchido no registro: {texto.strip()!r}")
        if PADRAO_CPF.search(texto) or PADRAO_EMAIL.search(texto):
            erros.append("registro nao deve conter dado pessoal real (padrao de CPF ou e-mail encontrado)")

    projeto = dados.get("projeto")
    if not isinstance(projeto, dict):
        erros.append("secao 'projeto' ausente")
        projeto = {}
    for campo, minimo in (
        ("id", 3),
        ("cliente_ref", 3),
        ("controlador", 5),
        ("encarregado_canal", 5),
        ("aprovacao_a2", 8),
        ("versao", 1),
        ("data", 8),
    ):
        _exigir_texto(erros, "projeto", campo, projeto.get(campo), minimo=minimo)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", _texto(projeto.get("data"))):
        erros.append("projeto: data deve seguir AAAA-MM-DD")
    ambientes = projeto.get("ambientes")
    if not isinstance(ambientes, list) or not ambientes or not set(ambientes) <= AMBIENTES:
        erros.append(f"projeto: ambientes deve ser lista nao vazia de {sorted(AMBIENTES)}")

    for secao, campos in (
        ("direitos_titular", ("canal", "responsavel_funcao")),
        ("incidente", ("escalonamento", "responsavel_funcao")),
    ):
        bloco = dados.get(secao)
        if not isinstance(bloco, dict):
            erros.append(f"secao '{secao}' ausente")
            continue
        for campo in campos:
            valor = _exigir_texto(erros, secao, campo, bloco.get(campo), minimo=5)
            if campo == "responsavel_funcao" and _funcao_generica(valor):
                erros.append(f"{secao}: responsavel_funcao generica: {valor!r}")

    registros = dados.get("registros")
    if not isinstance(registros, list) or not registros:
        erros.append("registros ausentes: ao menos uma linha por categoria/finalidade")
    else:
        vistos: set[str] = set()
        pares: set[tuple[str, str]] = set()
        for registro in registros:
            _validar_registro(erros, registro, vistos, pares)

    checklist = dados.get("checklist_entrega")
    if not isinstance(checklist, dict):
        erros.append("checklist_entrega ausente")
    else:
        for item in CHECKLIST_ENTREGA:
            entrada = checklist.get(item)
            if not isinstance(entrada, dict):
                erros.append(f"checklist_entrega: item ausente: {item}")
                continue
            status = _texto(entrada.get("status"))
            if status == "pendente":
                erros.append(f"checklist_entrega: item pendente bloqueia a entrega: {item}")
            elif status == "concluido":
                _exigir_texto(erros, f"checklist {item}", "evidencia", entrada.get("evidencia"), minimo=10)
            elif status == "nao_aplicavel":
                if item in ITENS_NAO_DISPENSAVEIS:
                    erros.append(f"checklist_entrega: item obrigatorio nao pode ser nao_aplicavel: {item}")
                _exigir_texto(erros, f"checklist {item}", "justificativa", entrada.get("justificativa"), minimo=15)
            else:
                erros.append(f"checklist_entrega: status invalido em {item}: {status!r}")
        for item in checklist:
            if item not in CHECKLIST_ENTREGA:
                erros.append(f"checklist_entrega: item desconhecido: {item}")
    return erros


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valida o registro LGPD por projeto (VTX-291).")
    parser.add_argument("registro", help="arquivo YAML do registro do projeto")
    args = parser.parse_args(argv)
    caminho = Path(args.registro)
    try:
        dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as erro:
        print(f"ERRO: nao foi possivel ler {caminho}: {erro}", file=sys.stderr)
        return 1
    erros = validar(dados)
    if erros:
        for erro in erros:
            print(f"ERRO: {erro}", file=sys.stderr)
        print(f"Registro LGPD invalido: {len(erros)} erro(s).", file=sys.stderr)
        return 1
    registros = dados.get("registros", []) if isinstance(dados, dict) else []
    print(
        f"Registro LGPD valido: {len(registros)} linha(s) categoria/finalidade, "
        f"checklist de entrega com {len(CHECKLIST_ENTREGA)} itens sem pendencia."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
