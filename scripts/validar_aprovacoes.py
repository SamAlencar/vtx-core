"""Validador offline do contrato da fila local de aprovações (VTX-088)."""
from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

import yaml

CHAVES_TOPO = {"versao", "aprovacoes"}
CHAVES_BASE = {
    "id", "tarefa_id", "categoria", "pedido", "motivo", "opcoes",
    "impacto_risco", "pedido_em", "prazo_decisao", "status",
}
CHAVES_RESPOSTA = {"decisao_a2_id", "respondido_em"}
CHAVES_RETIRADA = {"encerrada_em", "motivo_encerramento"}
CATEGORIAS = {
    "escopo_prazo", "dinheiro", "producao_publicacao",
    "comunicacao_externa", "dados_lgpd", "seguranca_acessos",
    "irreversivel", "juridico_estrategico",
}
STATUS = {"aguardando", "respondida", "retirada"}
PADRAO_ID = re.compile(r"APR-\d{4}-\d{3}\Z")
PADRAO_TAREFA = re.compile(r"VTX-\d{3}\Z")
PADRAO_A2 = re.compile(r"A2-\d{4}-\d{3}\Z")


def _data_valida(valor: object) -> bool:
    if not isinstance(valor, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor):
        return False
    try:
        dt.date.fromisoformat(valor)
    except ValueError:
        return False
    return True


def validar(documento: object, raiz: Path) -> list[str]:
    erros: list[str] = []
    if not isinstance(documento, dict):
        return ["documento deve ser um mapa YAML"]
    if set(documento) != CHAVES_TOPO:
        return ["topo deve conter somente versao e aprovacoes"]
    if documento.get("versao") != 1:
        erros.append("versao deve ser 1")
    itens = documento.get("aprovacoes")
    if not isinstance(itens, list):
        return erros + ["aprovacoes deve ser uma lista"]

    ids: set[str] = set()
    decisoes: set[str] = set()
    arquivo_projeto = raiz / "backlog" / "projeto.yaml"
    ids_tarefas: set[str] = set()
    if not arquivo_projeto.is_file():
        erros.append("backlog/projeto.yaml não encontrado")
    else:
        try:
            projeto = yaml.safe_load(arquivo_projeto.read_text(encoding="utf-8")) or {}
            ids_tarefas = {
                tarefa.get("id") for tarefa in projeto.get("tarefas", [])
                if isinstance(tarefa, dict) and isinstance(tarefa.get("id"), str)
            }
        except (OSError, yaml.YAMLError):
            erros.append("backlog/projeto.yaml não pôde ser lido")

    arquivo_decisoes = raiz / "backlog" / "decisoes.yaml"
    ids_centrais: set[str] = set()
    if arquivo_decisoes.is_file():
        try:
            central = yaml.safe_load(arquivo_decisoes.read_text(encoding="utf-8")) or {}
            ids_centrais = {
                item.get("id") for item in central.get("decisoes", [])
                if isinstance(item, dict) and isinstance(item.get("id"), str)
            }
        except (OSError, yaml.YAMLError):
            erros.append("backlog/decisoes.yaml não pôde ser lido")

    for indice, item in enumerate(itens):
        prefixo = f"aprovacoes[{indice}]"
        if not isinstance(item, dict):
            erros.append(f"{prefixo} deve ser um mapa")
            continue
        status = item.get("status")
        permitidas = CHAVES_BASE | (
            CHAVES_RESPOSTA if status == "respondida" else
            CHAVES_RETIRADA if status == "retirada" else set()
        )
        if set(item) - permitidas:
            erros.append(f"{prefixo} contém chaves desconhecidas")
        faltantes = CHAVES_BASE - set(item)
        if faltantes:
            erros.append(f"{prefixo} sem campos obrigatórios: {', '.join(sorted(faltantes))}")

        identificador = item.get("id")
        if not isinstance(identificador, str) or not PADRAO_ID.fullmatch(identificador):
            erros.append(f"{prefixo}.id deve seguir APR-AAAA-NNN")
        elif identificador in ids:
            erros.append(f"{prefixo}.id duplicado: {identificador}")
        else:
            ids.add(identificador)

        tarefa = item.get("tarefa_id")
        if not isinstance(tarefa, str) or not PADRAO_TAREFA.fullmatch(tarefa):
            erros.append(f"{prefixo}.tarefa_id deve seguir VTX-NNN")
        elif tarefa not in ids_tarefas:
            erros.append(f"{prefixo}.tarefa_id não existe em backlog/projeto.yaml")
        if item.get("categoria") not in CATEGORIAS:
            erros.append(f"{prefixo}.categoria inválida")
        for campo in ("pedido", "motivo", "impacto_risco"):
            if not isinstance(item.get(campo), str) or not item[campo].strip():
                erros.append(f"{prefixo}.{campo} deve ser texto não vazio")
        opcoes = item.get("opcoes")
        if (not isinstance(opcoes, list) or not 2 <= len(opcoes) <= 3
                or any(not isinstance(opcao, str) or not opcao.strip() for opcao in opcoes)):
            erros.append(f"{prefixo}.opcoes deve conter 2 ou 3 opções textuais")
        for campo in ("pedido_em", "prazo_decisao"):
            if not _data_valida(item.get(campo)):
                erros.append(f"{prefixo}.{campo} deve ser data AAAA-MM-DD")
        if _data_valida(item.get("pedido_em")) and _data_valida(item.get("prazo_decisao")):
            if item["prazo_decisao"] < item["pedido_em"]:
                erros.append(f"{prefixo}.prazo_decisao não pode anteceder pedido_em")
        if status not in STATUS:
            erros.append(f"{prefixo}.status inválido")
        elif status == "aguardando":
            if set(item) & (CHAVES_RESPOSTA | CHAVES_RETIRADA):
                erros.append(f"{prefixo}: aguardando não pode conter resposta ou encerramento")
        elif status == "respondida":
            decisao = item.get("decisao_a2_id")
            if not isinstance(decisao, str) or not PADRAO_A2.fullmatch(decisao):
                erros.append(f"{prefixo}.decisao_a2_id deve seguir A2-AAAA-NNN")
            elif decisao not in ids_centrais:
                erros.append(f"{prefixo}.decisao_a2_id ausente de backlog/decisoes.yaml")
            elif decisao in decisoes:
                erros.append(f"{prefixo}.decisao_a2_id duplicada na fila")
            else:
                decisoes.add(decisao)
            if not _data_valida(item.get("respondido_em")):
                erros.append(f"{prefixo}.respondido_em deve ser data AAAA-MM-DD")
            elif _data_valida(item.get("pedido_em")) and item["respondido_em"] < item["pedido_em"]:
                erros.append(f"{prefixo}.respondido_em não pode anteceder pedido_em")
        elif status == "retirada":
            if not _data_valida(item.get("encerrada_em")):
                erros.append(f"{prefixo}.encerrada_em deve ser data AAAA-MM-DD")
            if not isinstance(item.get("motivo_encerramento"), str) or not item["motivo_encerramento"].strip():
                erros.append(f"{prefixo}.motivo_encerramento deve ser texto não vazio")
    return erros


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", nargs="?", default="registro/aprovacoes.yaml")
    args = parser.parse_args()
    caminho = Path(args.arquivo)
    try:
        documento = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as erro:
        print(f"Erro ao ler {caminho}: {erro}")
        return 2
    erros = validar(documento, Path.cwd())
    if erros:
        print("\n".join(erros))
        return 1
    print(f"Fila válida: {len(documento['aprovacoes'])} aprovação(ões).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
