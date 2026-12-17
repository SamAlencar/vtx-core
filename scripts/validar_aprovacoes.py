"""Validador offline do contrato da fila local de aprovações (VTX-088)."""
from __future__ import annotations

import argparse
import datetime as dt
import re
import unicodedata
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
PADRAO_ID = re.compile(r"APR-(\d{4})-\d{3}\Z")
PADRAO_TAREFA = re.compile(r"VTX-\d{3}\Z")
PADRAO_A2 = re.compile(r"A2-\d{4}-\d{3}\Z")
TETO_TEXTO = 1000
TETO_OPCAO = 300
TETO_PRAZO_DIAS = 366

# Mesmos padrões do registro central (VTX-257) e da evidência A2 (VTX-174):
# a fila guarda só resumo sanitizado e publicável, nunca dado pessoal ou
# credencial. A detecção roda sobre cópia normalizada e o erro nunca ecoa
# o valor recusado.
PADROES_SENSIVEIS = (
    re.compile(r"-----begin [a-z ]*private key-----"),
    re.compile(r"\b(?:ghp_|gho_|ghu_|ghs_|ghr_|github_pat_|xox[baprs]-"
               r"|sk-[a-z0-9]{10,}|akia[0-9a-z]{16})"),
    re.compile(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}"),
    re.compile(r"[a-z0-9._%+-]+\s*(?:\[at\]|\(at\))\s*[a-z0-9.-]+"
               r"\s*(?:\[dot\]|\(dot\)|\.)\s*[a-z]{2,}"),
    re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"),
    re.compile(r"(?<!\d)(?:\+?55\s?)?(?:\(?\d{2}\)?\s?)?9?\d{4}[-\s]\d{4}(?!\d)"),
    re.compile(r"https?://[^\s/@:]+:[^\s/@]+@"),
    re.compile(r"\b(?:senha|password|passwd|token|secret|segredo|api[ _-]?key"
               r"|chave[ _-]?(?:de[ _-]?acesso|privada)|private[ _-]?key"
               r"|credencial)\b\s*(?:[:=]|->|=>|\be\b)\s*(?=\S*\d)\S{6,}"),
    re.compile(r"\bauthorization\b\s*[:=]\s*(?:bearer|basic)\s+\S+"),
)


def _normalizar(texto: str) -> str:
    """Cópia para detecção: sem acento, invisível ou largura-cheia."""
    decomposto = unicodedata.normalize("NFKD", texto)
    limpo = "".join(
        caractere for caractere in decomposto
        if not unicodedata.combining(caractere)
        and unicodedata.category(caractere) not in {"Cf", "Cc"}
    )
    return limpo.lower()


def _texto_sensivel(texto: str) -> bool:
    normalizado = _normalizar(texto)
    return any(padrao.search(normalizado) for padrao in PADROES_SENSIVEIS)


def _data_valida(valor: object) -> bool:
    if not isinstance(valor, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor):
        return False
    try:
        dt.date.fromisoformat(valor)
    except ValueError:
        return False
    return True


def _erros_texto(prefixo: str, campo: str, valor: object, teto: int) -> list[str]:
    if not isinstance(valor, str) or not valor.strip():
        return [f"{prefixo}.{campo} deve ser texto não vazio"]
    erros = []
    if len(valor) > teto:
        erros.append(f"{prefixo}.{campo} excede {teto} caracteres de resumo")
    if any(unicodedata.category(c) in {"Cf", "Cc", "Cs"} for c in valor):
        erros.append(f"{prefixo}.{campo} contém caractere de controle ou invisível")
    if _texto_sensivel(valor):
        erros.append(
            f"{prefixo}.{campo} contém padrão de dado sensível ou credencial; "
            "registre apenas resumo sanitizado e publicável"
        )
    return erros


def _ler_mapa(caminho: Path, rotulo: str, erros: list[str]) -> dict:
    if not caminho.is_file():
        erros.append(f"{rotulo} não encontrado")
        return {}
    try:
        documento = yaml.safe_load(caminho.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        erros.append(f"{rotulo} não pôde ser lido")
        return {}
    if not isinstance(documento, dict):
        erros.append(f"{rotulo} deve ser um mapa YAML")
        return {}
    return documento


def validar(documento: object, raiz: Path) -> list[str]:
    erros: list[str] = []
    if not isinstance(documento, dict):
        return ["documento deve ser um mapa YAML"]
    if set(documento) != CHAVES_TOPO:
        return ["topo deve conter somente versao e aprovacoes"]
    versao = documento.get("versao")
    if not isinstance(versao, int) or isinstance(versao, bool) or versao != 1:
        erros.append("versao deve ser 1")
    itens = documento.get("aprovacoes")
    if not isinstance(itens, list):
        return [*erros, "aprovacoes deve ser uma lista"]

    projeto = _ler_mapa(raiz / "backlog" / "projeto.yaml",
                        "backlog/projeto.yaml", erros)
    tarefas = projeto.get("tarefas")
    if tarefas is not None and not isinstance(tarefas, list):
        erros.append("backlog/projeto.yaml: tarefas deve ser uma lista")
        tarefas = []
    ids_tarefas = {
        tarefa.get("id") for tarefa in tarefas or []
        if isinstance(tarefa, dict) and isinstance(tarefa.get("id"), str)
    }

    central = _ler_mapa(raiz / "backlog" / "decisoes.yaml",
                        "backlog/decisoes.yaml", erros)
    decisoes_lista = central.get("decisoes")
    if decisoes_lista is not None and not isinstance(decisoes_lista, list):
        erros.append("backlog/decisoes.yaml: decisoes deve ser uma lista")
        decisoes_lista = []
    decisoes_centrais = {
        item.get("id"): item for item in decisoes_lista or []
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }

    hoje = dt.date.today().isoformat()
    ids: set[str] = set()
    decisoes: set[str] = set()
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
        casamento = PADRAO_ID.fullmatch(identificador) \
            if isinstance(identificador, str) else None
        if casamento is None:
            erros.append(f"{prefixo}.id deve seguir APR-AAAA-NNN")
        elif identificador in ids:
            erros.append(f"{prefixo}.id duplicado: {identificador}")
        else:
            ids.add(identificador)
            if _data_valida(item.get("pedido_em")) \
                    and casamento.group(1) != item["pedido_em"][:4]:
                erros.append(f"{prefixo}.id deve ter o ano de pedido_em")

        tarefa = item.get("tarefa_id")
        if not isinstance(tarefa, str) or not PADRAO_TAREFA.fullmatch(tarefa):
            erros.append(f"{prefixo}.tarefa_id deve seguir VTX-NNN")
        elif tarefa not in ids_tarefas:
            erros.append(f"{prefixo}.tarefa_id não existe em backlog/projeto.yaml")
        categoria = item.get("categoria")
        if not isinstance(categoria, str) or categoria not in CATEGORIAS:
            erros.append(f"{prefixo}.categoria inválida")
        for campo in ("pedido", "motivo", "impacto_risco"):
            erros.extend(_erros_texto(prefixo, campo, item.get(campo), TETO_TEXTO))
        opcoes = item.get("opcoes")
        if (not isinstance(opcoes, list) or not 2 <= len(opcoes) <= 3
                or any(not isinstance(opcao, str) or not opcao.strip()
                       for opcao in opcoes)):
            erros.append(f"{prefixo}.opcoes deve conter 2 ou 3 opções textuais")
        else:
            for numero, opcao in enumerate(opcoes):
                erros.extend(_erros_texto(
                    prefixo, f"opcoes[{numero}]", opcao, TETO_OPCAO))
            normalizadas = [" ".join(_normalizar(opcao).split()) for opcao in opcoes]
            if len(set(normalizadas)) != len(normalizadas):
                erros.append(f"{prefixo}.opcoes não pode repetir a mesma opção")
        for campo in ("pedido_em", "prazo_decisao"):
            if not _data_valida(item.get(campo)):
                erros.append(f"{prefixo}.{campo} deve ser data AAAA-MM-DD")
        if _data_valida(item.get("pedido_em")):
            if item["pedido_em"] > hoje:
                erros.append(f"{prefixo}.pedido_em não pode ser futura")
            if _data_valida(item.get("prazo_decisao")):
                if item["prazo_decisao"] < item["pedido_em"]:
                    erros.append(f"{prefixo}.prazo_decisao não pode anteceder pedido_em")
                limite = dt.date.fromisoformat(item["pedido_em"]) \
                    + dt.timedelta(days=TETO_PRAZO_DIAS)
                if item["prazo_decisao"] > limite.isoformat():
                    erros.append(
                        f"{prefixo}.prazo_decisao excede {TETO_PRAZO_DIAS} dias do pedido")
        if not isinstance(status, str) or status not in STATUS:
            erros.append(f"{prefixo}.status inválido")
        elif status == "aguardando":
            if set(item) & (CHAVES_RESPOSTA | CHAVES_RETIRADA):
                erros.append(f"{prefixo}: aguardando não pode conter resposta ou encerramento")
        elif status == "respondida":
            decisao = item.get("decisao_a2_id")
            registro = None
            if not isinstance(decisao, str) or not PADRAO_A2.fullmatch(decisao):
                erros.append(f"{prefixo}.decisao_a2_id deve seguir A2-AAAA-NNN")
            elif decisao not in decisoes_centrais:
                erros.append(f"{prefixo}.decisao_a2_id ausente de backlog/decisoes.yaml")
            elif decisao in decisoes:
                erros.append(f"{prefixo}.decisao_a2_id duplicada na fila")
            else:
                decisoes.add(decisao)
                registro = decisoes_centrais[decisao]
            if registro is not None:
                tarefa_central = registro.get("tarefa_id")
                if isinstance(tarefa_central, str) and tarefa_central != tarefa:
                    erros.append(
                        f"{prefixo}.decisao_a2_id pertence a outra tarefa no registro central")
                respondido_central = registro.get("respondido_em")
                if _data_valida(respondido_central) \
                        and _data_valida(item.get("respondido_em")) \
                        and respondido_central != item["respondido_em"]:
                    erros.append(
                        f"{prefixo}.respondido_em diverge do registro central")
            if not _data_valida(item.get("respondido_em")):
                erros.append(f"{prefixo}.respondido_em deve ser data AAAA-MM-DD")
            elif item["respondido_em"] > hoje:
                erros.append(f"{prefixo}.respondido_em não pode ser futura")
            elif _data_valida(item.get("pedido_em")) \
                    and item["respondido_em"] < item["pedido_em"]:
                erros.append(f"{prefixo}.respondido_em não pode anteceder pedido_em")
        elif status == "retirada":
            if not _data_valida(item.get("encerrada_em")):
                erros.append(f"{prefixo}.encerrada_em deve ser data AAAA-MM-DD")
            elif item["encerrada_em"] > hoje:
                erros.append(f"{prefixo}.encerrada_em não pode ser futura")
            elif _data_valida(item.get("pedido_em")) \
                    and item["encerrada_em"] < item["pedido_em"]:
                erros.append(f"{prefixo}.encerrada_em não pode anteceder pedido_em")
            erros.extend(_erros_texto(
                prefixo, "motivo_encerramento",
                item.get("motivo_encerramento"), TETO_TEXTO))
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
