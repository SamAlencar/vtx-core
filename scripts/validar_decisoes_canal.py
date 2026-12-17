"""Validador fail-closed do canal de decisões por registro estruturado.

Contrato aprovado por Samuel em 2026-12-17 (A2-2026-012): pedido
estruturado versionado, decisão escrita pela plataforma como PR e válida
somente após CI verde e merge. Este módulo valida pedidos em
``backlog/decisoes/pedidos/DEC-AAAA-NNN.yaml`` e registros em
``backlog/decisoes/registros/DEC-AAAA-NNN.yaml`` sem rede e sem segredo.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

EMAIL_AUTORIZADO = "samuel.vtxsystems@gmail.com"
PADRAO_ID = re.compile(r"DEC-\d{4}-\d{3}\Z")
PADRAO_TAREFA = re.compile(r"VTX-\d{3}\Z")
PADRAO_HASH = re.compile(r"[0-9a-f]{64}\Z")
PADRAO_SENSIVEL = re.compile(
    r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
CHAVES_PEDIDO = {
    "versao", "id", "tarefa_id", "pergunta", "opcoes", "recomendacao",
    "limites", "pedido_em", "valido_ate", "status", "contexto_hash",
}
CHAVES_REGISTRO = {
    "versao", "id", "opcao_escolhida", "decidido_por", "decidido_em",
    "contexto_hash",
}
CHAVES_REGISTRO_OPCIONAIS = {"substitui", "ressalva"}
STATUS_PEDIDO = {"pendente", "respondida", "retirada"}


def calcular_hash_contexto(pedido: dict) -> str:
    """Hash canônico do contexto apresentado a Samuel."""
    contexto = {
        chave: pedido.get(chave)
        for chave in ("id", "tarefa_id", "pergunta", "opcoes", "recomendacao", "limites")
    }
    bruto = json.dumps(contexto, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(bruto).hexdigest()


def _data(valor: object) -> dt.date | None:
    if isinstance(valor, dt.date) and not isinstance(valor, dt.datetime):
        return valor
    if isinstance(valor, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor):
        try:
            return dt.date.fromisoformat(valor)
        except ValueError:
            return None
    return None


def _texto(valor: object) -> bool:
    return isinstance(valor, str) and bool(valor.strip())


def _sensivel(documento: object) -> bool:
    return bool(PADRAO_SENSIVEL.search(json.dumps(documento, ensure_ascii=False, default=str)))


def validar_pedido(documento: object, nome_arquivo: str) -> list[str]:
    erros: list[str] = []
    if not isinstance(documento, dict):
        return [f"{nome_arquivo}: pedido deve ser um mapa YAML"]
    if set(documento) != CHAVES_PEDIDO:
        erros.append(f"{nome_arquivo}: chaves devem ser exatamente {sorted(CHAVES_PEDIDO)}")
    if documento.get("versao") != 1:
        erros.append(f"{nome_arquivo}: versao deve ser 1")
    ident = documento.get("id")
    if not isinstance(ident, str) or not PADRAO_ID.fullmatch(ident):
        erros.append(f"{nome_arquivo}: id deve seguir DEC-AAAA-NNN")
    elif nome_arquivo != f"{ident}.yaml":
        erros.append(f"{nome_arquivo}: nome do arquivo deve ser {ident}.yaml")
    tarefa = documento.get("tarefa_id")
    if not isinstance(tarefa, str) or not PADRAO_TAREFA.fullmatch(tarefa):
        erros.append(f"{nome_arquivo}: tarefa_id deve seguir VTX-NNN")
    for campo in ("pergunta", "limites"):
        if not _texto(documento.get(campo)):
            erros.append(f"{nome_arquivo}: {campo} é obrigatório")
    opcoes = documento.get("opcoes")
    ids_opcoes: list[str] = []
    if not isinstance(opcoes, list) or not 2 <= len(opcoes) <= 4:
        erros.append(f"{nome_arquivo}: opcoes deve ter de 2 a 4 itens")
    else:
        for opcao in opcoes:
            if not isinstance(opcao, dict) or set(opcao) != {"id", "rotulo"}:
                erros.append(f"{nome_arquivo}: cada opção tem somente id e rotulo")
                continue
            if not _texto(opcao["id"]) or not _texto(opcao["rotulo"]):
                erros.append(f"{nome_arquivo}: opção sem id ou rotulo")
            else:
                ids_opcoes.append(opcao["id"])
        if len(ids_opcoes) != len(set(ids_opcoes)):
            erros.append(f"{nome_arquivo}: ids de opções duplicados")
    if documento.get("recomendacao") not in ids_opcoes:
        erros.append(f"{nome_arquivo}: recomendacao deve ser uma das opções")
    pedido_em, valido_ate = _data(documento.get("pedido_em")), _data(documento.get("valido_ate"))
    if pedido_em is None or valido_ate is None:
        erros.append(f"{nome_arquivo}: pedido_em/valido_ate devem ser AAAA-MM-DD")
    elif valido_ate < pedido_em:
        erros.append(f"{nome_arquivo}: valido_ate anterior a pedido_em")
    if documento.get("status") not in STATUS_PEDIDO:
        erros.append(f"{nome_arquivo}: status inválido")
    hash_declarado = documento.get("contexto_hash")
    if not isinstance(hash_declarado, str) or not PADRAO_HASH.fullmatch(hash_declarado):
        erros.append(f"{nome_arquivo}: contexto_hash deve ser sha256 hexadecimal")
    elif hash_declarado != calcular_hash_contexto(documento):
        erros.append(f"{nome_arquivo}: contexto_hash diverge do contexto apresentado")
    if _sensivel(documento):
        erros.append(f"{nome_arquivo}: conteúdo com padrão de segredo recusado")
    return erros


def validar_registro(documento: object, nome_arquivo: str, pedido: dict | None) -> list[str]:
    erros: list[str] = []
    if not isinstance(documento, dict):
        return [f"{nome_arquivo}: registro deve ser um mapa YAML"]
    chaves = set(documento)
    if not CHAVES_REGISTRO <= chaves <= CHAVES_REGISTRO | CHAVES_REGISTRO_OPCIONAIS:
        erros.append(f"{nome_arquivo}: chaves obrigatórias/opcionais fora do contrato")
    if documento.get("versao") != 1:
        erros.append(f"{nome_arquivo}: versao deve ser 1")
    ident = documento.get("id")
    if not isinstance(ident, str) or not PADRAO_ID.fullmatch(ident):
        erros.append(f"{nome_arquivo}: id deve seguir DEC-AAAA-NNN")
    elif nome_arquivo != f"{ident}.yaml":
        erros.append(f"{nome_arquivo}: nome do arquivo deve ser {ident}.yaml")
    if pedido is None:
        erros.append(f"{nome_arquivo}: pedido correspondente inexistente")
        return erros
    if pedido.get("status") == "retirada":
        erros.append(f"{nome_arquivo}: pedido retirado não aceita decisão")
    ids_opcoes = [o.get("id") for o in pedido.get("opcoes", []) if isinstance(o, dict)]
    if documento.get("opcao_escolhida") not in ids_opcoes:
        erros.append(f"{nome_arquivo}: opcao_escolhida fora das opções oferecidas")
    if documento.get("decidido_por") != EMAIL_AUTORIZADO:
        erros.append(f"{nome_arquivo}: decidido_por não é o e-mail autorizado")
    decidido_em = _data(documento.get("decidido_em"))
    valido_ate = _data(pedido.get("valido_ate"))
    pedido_em = _data(pedido.get("pedido_em"))
    if decidido_em is None:
        erros.append(f"{nome_arquivo}: decidido_em deve ser AAAA-MM-DD")
    elif valido_ate and decidido_em > valido_ate:
        erros.append(f"{nome_arquivo}: decisão expirada (após valido_ate)")
    elif pedido_em and decidido_em < pedido_em:
        erros.append(f"{nome_arquivo}: decisão anterior ao pedido")
    if documento.get("contexto_hash") != pedido.get("contexto_hash"):
        erros.append(f"{nome_arquivo}: contexto_hash diverge do pedido")
    substitui = documento.get("substitui")
    if substitui is not None and substitui != ident:
        erros.append(f"{nome_arquivo}: substitui deve citar o próprio id substituído")
    if "ressalva" in documento and not _texto(documento["ressalva"]):
        erros.append(f"{nome_arquivo}: ressalva vazia")
    if _sensivel(documento):
        erros.append(f"{nome_arquivo}: conteúdo com padrão de segredo recusado")
    return erros


def validar_canal(raiz: Path) -> list[str]:
    """Valida todos os pedidos e registros; lista vazia = canal íntegro."""
    base = raiz / "backlog" / "decisoes"
    erros: list[str] = []
    pedidos: dict[str, dict] = {}
    for arquivo in sorted((base / "pedidos").glob("*.yaml")):
        documento = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
        erros.extend(validar_pedido(documento, arquivo.name))
        if isinstance(documento, dict) and isinstance(documento.get("id"), str):
            if documento["id"] in pedidos:
                erros.append(f"{arquivo.name}: id de pedido duplicado")
            pedidos[documento["id"]] = documento
    registros: dict[str, int] = {}
    for arquivo in sorted((base / "registros").glob("*.yaml")):
        documento = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
        ident = documento.get("id") if isinstance(documento, dict) else None
        erros.extend(validar_registro(documento, arquivo.name, pedidos.get(ident)))
        if isinstance(ident, str):
            registros[ident] = registros.get(ident, 0) + 1
    for ident, total in registros.items():
        if total > 1:
            erros.append(f"{ident}: mais de um registro para o mesmo pedido")
    return erros


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    erros = validar_canal(args.raiz)
    for erro in erros:
        print(f"ERRO: {erro}", file=sys.stderr)
    if erros:
        return 1
    print("canal de decisões válido")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
