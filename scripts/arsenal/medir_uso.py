#!/usr/bin/env python3
"""Mede uso observável, tokens e frequência de acesso a arquivos (VTX-076).

Não infere invocações a partir de commits. Histórico Git é reportado separadamente
como manutenção. Eventos de uso/comparação só entram quando JSONL e fonte são
versionados no mesmo repositório.

Frequência de acesso (decisão de Samuel em 2026-12-16): cada execução/PR declara
em ``registro/frequencia-acesso/AAAA-MM.jsonl`` os arquivos consultados ou
reaproveitados, lacunas encontradas e o resultado. O agregador conta somente o
que foi declarado; arquivo sem registro é "sem acesso registrado", nunca prova
de que ninguém o leu. Esquema em ``registro/frequencia-acesso/esquema.json`` e
regras em ``registro/frequencia-acesso/README.md``.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import unicodedata
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
ROTINAS = {
    "montagem_contexto": "scripts/pacote_contexto.py",
    "geracao_roadmap": "scripts/gerar_roadmap.py",
    "telemetria_agente": "core/agente/telemetria.py",
}


def _arquivo_versionado(raiz: Path, caminho: str | Path) -> bool:
    """Só aceita evidência existente e rastreada pelo Git."""
    alvo = (raiz / str(caminho).split("#", maxsplit=1)[0]).resolve()
    try:
        relativo = alvo.relative_to(raiz.resolve())
    except ValueError:
        return False
    if not alvo.is_file():
        return False
    resultado = subprocess.run(
        ["git", "-C", str(raiz), "ls-files", "--error-unmatch", relativo.as_posix()],
        capture_output=True,
        text=True,
        check=False,
    )
    return resultado.returncode == 0


_CAMPOS_EVENTO = {"tipo", "rotina", "data", "fonte"}
_CAMPOS_COMPARACAO = _CAMPOS_EVENTO | {"tokens_antes", "tokens_depois"}
_RE_ROTINA = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")
_TETO_TOKENS = 100_000_000


def _evento_valido(item: Any, raiz: Path) -> bool:
    if not isinstance(item, dict) or not _enum(
        item.get("tipo"), {"invocacao", "comparacao_tokens"}
    ):
        # Tipo malformado (lista/dict) também aqui: contar inválido,
        # nunca derrubar a leitura com TypeError de unhashable.
        return False
    esperados = (
        _CAMPOS_COMPARACAO
        if item["tipo"] == "comparacao_tokens"
        else _CAMPOS_EVENTO
    )
    if set(item) != esperados:
        # Campo extra não declarado poderia carregar texto livre/segredo
        # fora do contrato; o relatório só ecoa campos conhecidos.
        return False
    if (
        not isinstance(item.get("rotina"), str)
        or len(item["rotina"]) > 64
        or not _RE_ROTINA.fullmatch(item["rotina"])
    ):
        # Rotina é ecoada no relatório: slug canônico único, sem espaços
        # que dividam a frequência nem texto com cara de segredo/contato.
        return False
    if not _caminho_relativo(item.get("fonte"), permitir_fragmento=True):
        return False
    if not _arquivo_versionado(raiz, item["fonte"]):
        return False
    if not _data_nao_futura(item.get("data")):
        return False
    if item["tipo"] == "comparacao_tokens":
        for campo in ("tokens_antes", "tokens_depois"):
            if (
                type(item.get(campo)) is not int
                or item[campo] < 0
                or item[campo] > _TETO_TOKENS
            ):
                return False
        if item["tokens_antes"] == 0:
            return False
    return True


def _objeto_sem_chaves_duplicadas(pares: list[tuple[str, Any]]) -> dict[str, Any]:
    objeto: dict[str, Any] = {}
    for chave, valor in pares:
        if chave in objeto:
            # Chave repetida na mesma linha: o último valor venceria em
            # silêncio e a linha declararia duas coisas; conta inválida.
            raise ValueError("chave_json_duplicada")
        objeto[chave] = valor
    return objeto


def _constante_json_invalida(valor: str) -> Any:
    raise ValueError(f"constante_json_invalida:{valor}")


def _linhas_jsonl(caminho: Path) -> list[tuple[Any, bool]]:
    """Lê linhas JSONL como (item, ok); linha corrompida vira (None, False).

    UTF-8 quebrado, JSON inválido, chave duplicada, constante
    NaN/Infinity e aninhamento excessivo contam como linha inválida,
    nunca como exceção que derruba o relatório nem como item aceito.
    Erro de leitura do arquivo (OSError) propaga: relatório sem a fonte
    não pode fingir cobertura zero.
    """
    linhas: list[tuple[Any, bool]] = []
    for bruta in caminho.read_bytes().splitlines():
        if not bruta.strip():
            continue
        try:
            item = json.loads(
                bruta.decode("utf-8"),
                object_pairs_hook=_objeto_sem_chaves_duplicadas,
                parse_constant=_constante_json_invalida,
            )
        except (UnicodeDecodeError, ValueError, RecursionError):
            linhas.append((None, False))
        else:
            linhas.append((item, True))
    return linhas


def ler_eventos(caminho: Path, raiz: Path) -> tuple[list[dict[str, Any]], int]:
    """Lê JSONL versionado e conta linhas inválidas ou sem fonte versionada."""
    if not caminho.is_file():
        return [], 0
    try:
        relativo = caminho.resolve().relative_to(raiz.resolve())
    except ValueError:
        return [], 1
    if not _arquivo_versionado(raiz, relativo.as_posix()):
        return [], 1
    validos: list[dict[str, Any]] = []
    invalidos = 0
    for item, ok in _linhas_jsonl(caminho):
        if ok and _evento_valido(item, raiz):
            validos.append(item)
        else:
            invalidos += 1
    return validos, invalidos


def contar_historico_git(raiz: Path) -> dict[str, int]:
    """Conta commits que tocaram arquivos candidatos; não os trata como invocações."""
    contagens: dict[str, int] = {}
    for rotina, caminho in ROTINAS.items():
        resultado = subprocess.run(
            ["git", "-C", str(raiz), "log", "--all", "--format=%H", "--", caminho],
            capture_output=True,
            text=True,
            check=False,
        )
        if resultado.returncode:
            raise RuntimeError(resultado.stderr.strip() or "git log falhou")
        contagens[rotina] = sum(bool(linha.strip()) for linha in resultado.stdout.splitlines())
    return contagens


# --- Frequência de acesso declarada por execução (VTX-076, 2026-12-16) ---
#
# Registro leve e obrigatório: uma linha JSON por execução/PR em
# registro/frequencia-acesso/AAAA-MM.jsonl. A validação abaixo espelha
# registro/frequencia-acesso/esquema.json (JSON Schema) e falha fechada:
# linha inválida é contada e excluída, nunca corrigida por inferência.

PAPEIS_ACESSO = {
    "produtor",
    "revisor",
    "orquestrador",
    "qa",
    "arquiteto",
    "produto",
    "devops-sre",
    "dev-backend",
    "dev-frontend-mobile",
    "outro",
}
TIPOS_ARQUIVO = {
    "skill",
    "knowledge",
    "script",
    "template",
    "prompt",
    "codigo",
    "backlog",
    "outro",
}
USOS_ARQUIVO = {"reaproveitado", "consultado"}
UTILIDADES_ARQUIVO = {"util", "neutro", "nao_util"}
DESFECHOS_TAREFA = {"fechada", "parcial", "falha", "em_andamento"}
ESTADOS_CI = {"verde", "vermelho", "nao_aplicavel", "desconhecido"}
ORIGENS_REGISTRO = {"declarado", "retrospectivo"}
RESULTADOS_REGISTRO = {
    "pr_aberto",
    "aprovado",
    "correcao_solicitada",
    "mesclado",
    "bloqueado",
    "concluido_sem_pr",
    "em_andamento",
}
TIPOS_LACUNA = {"nao_encontrado", "desatualizado", "incompleto", "conflitante"}
# Universo padrão dos "sem acesso registrado": superfícies que um agente
# consulta para trabalhar. Fora dele (projects/, templates de cliente,
# testes) a ausência de registro não é interpretada.
PREFIXOS_UNIVERSO = ("knowledge/", "agents/", ".github/prompts/", "scripts/")
_CAMPOS_REGISTRO = {
    "versao",
    "id",
    "data",
    "tarefa",
    "projeto",
    "papel",
    "origem",
    "pr",
    "resultado",
    "arquivos",
    "lacunas",
    "sucesso_fluxo",
    "fonte",
}
_RE_ID = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")
_RE_TAREFA = re.compile(r"^[A-Z]+-\d+$")
_RE_PROIBIDO = re.compile(
    r"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
    r"|AKIA[0-9A-Z]{16}|sk_live_[A-Za-z0-9]{12,}"
    r"|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    r"|(?i:bearer\s+[A-Za-z0-9._-]{8,})"
    r"|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    r"|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"
    r"|(?i:https?://\S+)"
    r"|(?i:[\"']?\b(?:senha|password|passwd|token(?: de acesso)?|segredo"
    r"|secret(?:[ _-]?key)?|cookie|credencia(?:l|is)|autenticacao|auth"
    r"|codigo(?:[_-]?secreto)?|chave|pwd|pass|pin|otp"
    r"|api[ _-]?key|access[ _-]?(?:token|key)"
    r"|private[_-]?key|chave(?:[_-]?(?:privada|secreta)| de (?:acesso|api))"
    r"|bearer(?: token)?|basic)[\"']?\s*"
    r"(?:[:=]|->|=>|\|)\s*\S+)"
    r"|(?i:[\"']?\b(?:senha|password|passwd|token(?: de acesso)?|segredo"
    r"|secret(?:[ _-]?key)?|cookie|credencia(?:l|is)|autenticacao|auth"
    r"|codigo[_-]?secreto|api[ _-]?key|access[ _-]?(?:token|key)"
    r"|private[_-]?key|chave(?:[_-]?(?:privada|secreta)| de (?:acesso|api))"
    r"|bearer(?: token)?|basic)[\"']?\s*[\(\[\{]"
    r"(?=\S*(?:\d|[-_]))\S+[\)\]\}])"
    r"|(?i:\b(?:senha|password|passwd|segredo|secret|token|auth)"
    r"\s+(?:e|is)\s+[\"']\S+[\"'])"
    r"|(?i:[\"']?\b(?:senha|password|passwd|token(?: de acesso)?|segredo"
    r"|secret(?:[ _-]?key)?|cookie|credencia(?:l|is)|autenticacao|auth"
    r"|codigo[_-]?secreto|api[ _-]?key|access[ _-]?(?:token|key)"
    r"|private[_-]?key|chave(?:[_-]?(?:privada|secreta)| de (?:acesso|api))"
    r"|bearer(?: token)?|basic)[\"']?"
    r"(?:\s+[-\u2013\u2014]\s+\S+"
    r"|\s+(?:e|is)\s+(?=\S*(?:\d|[-_]))\S+))"
    r"|(?i:\b(?:authorization|auth)\s*(?:[:=]\s*\S+(?:\s+\S+)?"
    r"|(?:basic|bearer|digest|token)\s+\S+))"
    r"|(?i:\b(?:https?|hxxps?|ftp)\s*:\s*/{1,2}\S+"
    r"|//[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+/\S*"
    r"|\bwww\s*\.\s*[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\b)"
    r"|\b\d{3}[-. ]\d{3}[-. ]\d{3}[-/ ]\d{2}\b"
    r"|\b\d{2}[. ]\d{3}[. ]\d{3}[/ ]\d{4}[- ]\d{2}\b"
    r"|\(\d{2}\)\s?9?\d{4}-\d{4}\b"
    r"|\b\d{2}\s(?:9\d{4}|\d{4})-\d{4}\b"
    r"|[A-Za-z0-9._%+-]+\s*@\s*[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\b"
    r"|[A-Za-z0-9._%+-]+\s*(?:\[(?:at|arroba)\]|\((?:at|arroba)\)|\{(?:at|arroba)\}"
    r"|\barroba\b)\s*[A-Za-z0-9.-]+\s*"
    r"(?:\[(?:dot|ponto)\]|\((?:dot|ponto)\)|\{(?:dot|ponto)\}|\bponto\b|\.)\s*[A-Za-z]{2,})"
    # Rotulo composto/plural/numerado (client_secret, senha_usuario,
    # tokens, senha123) e qualificado (senha do usuario) com atribuicao:
    # a fronteira de palavra nao alcanca o rotulo apos sublinhado.
    r"|(?i:\b(?:[a-z0-9]+[_-])*(?:senha|password|passwd|secret|token"
    r"|cookie|auth|credencia(?:l|is)|api[_-]?key|private[_-]?key|chave"
    r"|pwd|otp|pin)(?:s|es|\d+|[_-][a-z0-9]+)*"
    r"(?:\s+(?:do|da|de|dos|das|of)\s+[a-z]+)?\s*[:=]\s*\S+)"
    r"|(?i:\b(?:senha|password|passwd|segredo|secret|token|auth)"
    r"(?:\s*>\s*\S+|\s+[\"']\S+[\"']))"
    r"|(?i:\bbasic\s+(?=\S*(?:\d|[-_]))\S+)"
    r"|[A-Za-z0-9._%+-]+\s+at\s+[A-Za-z0-9-]+\s+dot\s+[A-Za-z]{2,}"
    r"|(?i:\bhttps?:\\{1,2}\S+)"
)


# Tetos generosos contra inflação da métrica por um único registro;
# a coleta vigente usa no máximo 17 arquivos, 3 lacunas e 2 ciclos.
_TETO_PR = 1_000_000
_TETO_RETRABALHO = 100
_TETO_ARQUIVOS = 500
_TETO_LACUNAS = 100


def _texto_seguro(valor: Any, maximo: int) -> bool:
    if not isinstance(valor, str) or not valor.strip() or len(valor) > maximo:
        return False
    # Controle, invisível/formato, surrogate e separador de linha/partição
    # quebram o relatório (markdown/encode) e disfarçam grafia: fora.
    if any(
        unicodedata.category(caractere) in {"Cc", "Cf", "Cs", "Zl", "Zp"}
        for caractere in valor
    ):
        return False
    # Detecção sobre cópia normalizada (NFKD sem acento): grafia
    # disfarçada (fullwidth, acento trocado, sinal de largura cheia)
    # não escapa do padrão proibido; o valor original não é alterado.
    deteccao = "".join(
        caractere
        for caractere in unicodedata.normalize("NFKD", valor)
        if not unicodedata.combining(caractere)
    )
    return not _RE_PROIBIDO.search(deteccao)


def _enum(valor: Any, conjunto: set[str]) -> bool:
    # Tipo malformado (lista/dict) não pode derrubar o validador com
    # TypeError de unhashable: linha corrompida conta inválida.
    return isinstance(valor, str) and valor in conjunto


_RE_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _data_valida(valor: Any) -> bool:
    """Só AAAA-MM-DD de calendário; data de semana ISO não entra.

    O agregador filtra o período por comparação de texto: aceitar
    ``2026-W51-4`` ou ``2026-1-5`` colocaria o registro fora da janela
    certa sem nenhum erro visível.
    """
    if not isinstance(valor, str) or not _RE_DATA.fullmatch(valor):
        return False
    try:
        date.fromisoformat(valor)
    except ValueError:
        return False
    return True


def _data_nao_futura(valor: Any) -> bool:
    """Data de execução não pode estar no futuro (margem de 1 dia de fuso).

    Registro datado à frente entraria na janela da coleta antes de a
    execução acontecer e inflaria a cobertura; o limite ``--fim`` do
    período continua podendo ser futuro, por isso a regra não fica em
    ``_data_valida``.
    """
    return _data_valida(valor) and date.fromisoformat(str(valor)) <= (
        date.today() + timedelta(days=1)
    )


def _caminho_relativo(valor: Any, *, permitir_fragmento: bool = False) -> bool:
    """Caminho relativo canônico, único por arquivo.

    ``./knowledge/INDEX.md``, ``knowledge//INDEX.md``,
    ``knowledge/./INDEX.md`` e o mesmo caminho com espaços nas bordas
    são o mesmo arquivo: aceitá-los dividiria a frequência em chaves
    distintas e marcaria o arquivo do universo como "sem acesso
    registrado" mesmo com acesso declarado — ausência fabricada.
    Fragmento ``#L<n>`` só é aceito em ``fonte`` (evidência), nunca em
    ``arquivos[].caminho``, que identifica o arquivo inteiro.
    """
    if not _texto_seguro(valor, 256):
        return False
    caminho = str(valor)
    if caminho != caminho.strip():
        return False
    if "#" in caminho:
        if not permitir_fragmento:
            return False
        caminho, fragmento = caminho.split("#", maxsplit=1)
        if not re.fullmatch(r"L[1-9]\d*", fragmento):
            return False
    if caminho.startswith(("/", "~")) or "\\" in caminho or ":" in caminho:
        return False
    if "@(" in caminho or any(
        caractere in caminho for caractere in "*?{}$;&<>!\u2215\u2044\u2571\u29f8"
    ):
        # Curinga/consulta/expansão não identifica um arquivo só:
        # "knowledge/*.md" contaria acesso sem dizer a qual arquivo e
        # o universo seguiria "sem acesso" para cada arquivo real.
        # Colchetes ficam: rota dinâmica [id] é caminho real do template.
        # Extglob @(a|b) e barra unicode tambem nao identificam
        # um arquivo so na grafia canonica.
        return False
    if re.search(r"\[[!^][^\]]*\]|\[.-.\]", caminho):
        # Classe glob ([a-z], [!a], [^a]) também não identifica um
        # arquivo só; [id] e [...slug] seguem caminho real.
        return False
    if any(
        ord(caractere) > 127
        and unicodedata.category(caractere)[0] in "LN"
        and not unicodedata.name(caractere, "").startswith("LATIN")
        for caractere in caminho
    ):
        # Homóglifo de outro alfabeto (cirílico/grego) é o mesmo nome
        # visual em outra chave: dividiria a frequência e fabricaria
        # ausência. Acento latino (café.md) continua caminho legítimo.
        return False
    if unicodedata.normalize("NFC", caminho) != caminho:
        # Mesma grafia visual em NFD dividiria a frequência em duas chaves.
        return False
    if unicodedata.normalize("NFKC", caminho) != caminho or any(
        unicodedata.category(caractere) in {"Mn", "Me"}
        for caractere in caminho
    ):
        # Fullwidth/ligatura e marca combinante solta (seletor de
        # variação) são o mesmo arquivo em outra grafia: dividiriam a
        # frequência e fabricariam ausência no universo.
        return False
    if re.search(r"%[0-9a-fA-F]{2}", caminho):
        # Percent-encoding (%2e%2e, %2f) disfarça travessia/separador.
        return False
    segmentos = caminho.split("/")
    reservados = {"con", "prn", "aux", "nul"} | {
        f"{prefixo}{numero}"
        for prefixo in ("com", "lpt")
        for numero in range(0, 10)
    }
    return all(
        segmento not in {"", ".", ".."}
        and segmento == segmento.strip()
        and not segmento.endswith(".")
        and segmento.split(".", maxsplit=1)[0].strip().casefold() not in reservados
        for segmento in segmentos
    )


def validar_registro_acesso(item: Any) -> list[str]:
    """Devolve os erros do registro (vazio = válido). Espelha esquema.json."""
    if not isinstance(item, dict):
        return ["registro_nao_e_objeto"]
    erros: list[str] = []
    extras = set(item) - _CAMPOS_REGISTRO
    if extras:
        # Chave não textual (API direta) não pode derrubar a ordenação
        # nem ser ecoada; só nomes textuais entram no erro.
        nomes = sorted(extra for extra in extras if isinstance(extra, str))
        erros.append(
            "campos_desconhecidos" + (f":{','.join(nomes)}" if nomes else "")
        )
    if type(item.get("versao")) is not int or item.get("versao") != 1:
        erros.append("versao_invalida")
    if (
        not isinstance(item.get("id"), str)
        or len(item["id"]) > 128
        or not _RE_ID.fullmatch(item["id"])
    ):
        erros.append("id_invalido")
    if not _data_valida(item.get("data")):
        erros.append("data_invalida")
    elif not _data_nao_futura(item.get("data")):
        erros.append("data_futura")
    if (
        not isinstance(item.get("tarefa"), str)
        or len(item["tarefa"]) > 16
        or not _RE_TAREFA.fullmatch(item["tarefa"])
    ):
        erros.append("tarefa_invalida")
    if not _enum(item.get("papel"), PAPEIS_ACESSO):
        erros.append("papel_invalido")
    if (
        not isinstance(item.get("projeto"), str)
        or len(item["projeto"]) > 64
        or not _RE_ID.fullmatch(item["projeto"])
    ):
        erros.append("projeto_invalido")
    sucesso = item.get("sucesso_fluxo")
    if not isinstance(sucesso, dict) or set(sucesso) != {
        "desfecho_tarefa",
        "ci",
        "retrabalho_revisao",
    }:
        erros.append("sucesso_fluxo_invalido")
    else:
        if not _enum(sucesso["desfecho_tarefa"], DESFECHOS_TAREFA):
            erros.append("desfecho_tarefa_invalido")
        if not _enum(sucesso["ci"], ESTADOS_CI):
            erros.append("ci_invalido")
        retrabalho = sucesso["retrabalho_revisao"]
        # null = ainda nao observavel (ex.: PR nao revisado); nunca chutar.
        if retrabalho is not None and (
            type(retrabalho) is not int
            or retrabalho < 0
            or retrabalho > _TETO_RETRABALHO
        ):
            erros.append("retrabalho_revisao_invalido")
    if not _enum(item.get("origem"), ORIGENS_REGISTRO):
        erros.append("origem_invalida")
    if not _enum(item.get("resultado"), RESULTADOS_REGISTRO):
        erros.append("resultado_invalido")
    pr = item.get("pr")
    if pr is not None and (type(pr) is not int or pr <= 0 or pr > _TETO_PR):
        erros.append("pr_invalido")
    # Consistência resultado x PR: aprovado/mesclado/correção só existem
    # sobre um PR concreto, e concluído sem PR não pode citar um. Sem
    # isto, a coleta contaria desfecho de revisão sem objeto revisável
    # (ou conclusão sem PR amarrada a um PR). pr_aberto/em_andamento/
    # bloqueado seguem livres: o produtor declara antes de o número
    # existir (179 registros vigentes de pr_aberto sem número).
    resultado = item.get("resultado")
    if isinstance(resultado, str) and resultado in {
        "aprovado",
        "mesclado",
        "correcao_solicitada",
    } and (
        type(pr) is not int or pr <= 0 or pr > _TETO_PR
    ):
        erros.append("resultado_exige_pr")
    if resultado == "concluido_sem_pr" and pr is not None:
        erros.append("concluido_sem_pr_com_pr")
    fonte = item.get("fonte")
    if item.get("origem") == "retrospectivo" and not _caminho_relativo(
        fonte, permitir_fragmento=True
    ):
        # Retrospectivo sem evidência versionada citada não entra: é assim
        # que a coleta não fabrica acesso passado.
        erros.append("retrospectivo_sem_fonte")
    elif fonte is not None and not _caminho_relativo(
        fonte, permitir_fragmento=True
    ):
        erros.append("fonte_invalida")
    elif isinstance(fonte, str) and re.fullmatch(
        r"(?:templates/projeto/)?registro/frequencia-acesso/.+",
        fonte,
    ):
        # Nada dentro do diretório do registro comprova a execução que
        # ele carrega: arquivo mensal, esquema, README e fixture
        # sintética são a própria coleta/contrato, prova circular.
        erros.append("fonte_autorreferente")
    arquivos = item.get("arquivos")
    if not isinstance(arquivos, list) or not arquivos:
        erros.append("arquivos_vazios")
        arquivos = []
    elif len(arquivos) > _TETO_ARQUIVOS:
        erros.append("arquivos_excedentes")
        arquivos = []
    vistos: set[str] = set()
    for arquivo in arquivos:
        if not isinstance(arquivo, dict) or set(arquivo) != {
            "caminho",
            "tipo",
            "uso",
            "utilidade",
        }:
            erros.append("arquivo_invalido")
            continue
        if not _caminho_relativo(arquivo["caminho"]):
            erros.append("caminho_invalido")
        if isinstance(arquivo["caminho"], str):
            # Duplicado por caixa/NFC é o mesmo arquivo em outra grafia:
            # dividiria a frequência dentro do próprio registro.
            chave = unicodedata.normalize(
                "NFC", arquivo["caminho"]
            ).casefold()
            if chave in vistos:
                erros.append("arquivo_duplicado")
            vistos.add(chave)
        if not _enum(arquivo["tipo"], TIPOS_ARQUIVO):
            erros.append("tipo_arquivo_invalido")
        if not _enum(arquivo["uso"], USOS_ARQUIVO):
            erros.append("uso_invalido")
        if not _enum(arquivo["utilidade"], UTILIDADES_ARQUIVO):
            erros.append("utilidade_invalida")
    lacunas = item.get("lacunas", [])
    if not isinstance(lacunas, list):
        erros.append("lacunas_invalidas")
        lacunas = []
    elif len(lacunas) > _TETO_LACUNAS:
        erros.append("lacunas_excedentes")
        lacunas = []
    lacunas_vistas: set[tuple[str, str]] = set()
    for lacuna in lacunas:
        if not isinstance(lacuna, dict) or set(lacuna) != {
            "tipo",
            "procurado",
            "descricao",
        }:
            erros.append("lacuna_invalida")
            continue
        if not _enum(lacuna["tipo"], TIPOS_LACUNA):
            erros.append("tipo_lacuna_invalido")
        if not _texto_seguro(lacuna["procurado"], 160):
            erros.append("procurado_invalido")
        elif isinstance(lacuna["tipo"], str):
            # Mesma lacuna repetida no registro (caixa/acento/espaço)
            # inflaria a recorrência como se fossem execuções distintas.
            chave_lacuna = (
                lacuna["tipo"],
                "".join(
                    caractere
                    for caractere in unicodedata.normalize(
                        "NFKD",
                        " ".join(lacuna["procurado"].split()).casefold(),
                    )
                    if not unicodedata.combining(caractere)
                ),
            )
            if chave_lacuna in lacunas_vistas:
                erros.append("lacuna_duplicada")
            lacunas_vistas.add(chave_lacuna)
        if not _texto_seguro(lacuna["descricao"], 240):
            erros.append("descricao_lacuna_invalida")
    return erros


def _fonte_comprova(raiz: Path, fonte: str) -> bool:
    """Fonte versionada e, com fragmento ``#L<n>``, linha citada existente."""
    if not _arquivo_versionado(raiz, fonte):
        return False
    caminho, _, fragmento = fonte.partition("#")
    if not fragmento:
        return True
    alvo = int(fragmento[1:])
    linhas = 0
    with (raiz / caminho).open("rb") as arquivo:
        for _linha in arquivo:
            linhas += 1
            if linhas >= alvo:
                return True
    return False


def ler_registros_acesso(
    caminho: Path,
    raiz: Path | None = None,
) -> tuple[list[dict[str, Any]], int]:
    """Lê um .jsonl ou um diretório de .jsonl mensais; conta inválidos.

    Id repetido entre arquivos conta como inválido (a segunda ocorrência é
    excluída), para reenvio do mesmo registro não inflar a frequência. Com
    ``raiz`` informada, registro cuja ``fonte`` citada não existe
    versionada no repositório também é excluído (declarado ou
    retrospectivo): citar um caminho qualquer não prova acesso. Registro
    com data fora do mês do arquivo mensal ``AAAA-MM.jsonl`` também conta
    inválido, assim como arquivo ``.jsonl`` com nome fora desse contrato
    mensal e fonte cuja linha citada (``#L<n>``) não existe.
    """
    if not caminho.exists():
        # Caminho errado não é coleta vazia: sem esta falha, um erro de
        # digitação em --acessos geraria relatório de zero registros e
        # zero inválidos, indistinguível de ausência real de coleta.
        raise FileNotFoundError(
            f"registros de frequência de acesso não encontrados: {caminho}"
        )
    invalidos = 0
    if caminho.is_dir():
        # Descoberta em qualquer caixa: 2026-12.JSONL ignorado em silêncio
        # fabricaria cobertura zero, como o --acessos inexistente.
        arquivos = sorted(
            entrada
            for entrada in caminho.iterdir()
            if entrada.suffix.lower() == ".jsonl"
        )
        if not arquivos:
            raise FileNotFoundError(
                "nenhum arquivo .jsonl de frequência de acesso em: "
                f"{caminho}"
            )
        # .jsonl aninhado fora do contrato mensal plano não é lido nem
        # ignorado em silêncio: conta inválido, cobertura não finge.
        invalidos += sum(
            1
            for entrada in caminho.rglob("*")
            if entrada.parent != caminho
            and entrada.suffix.lower() == ".jsonl"
            and not entrada.is_dir()
        )
    else:
        if caminho.is_symlink():
            raise ValueError(
                "registros de frequência de acesso via link simbólico "
                f"não são aceitos: {caminho}"
            )
        arquivos = [caminho]
    validos: list[dict[str, Any]] = []
    ids: set[str] = set()
    linhas_vistas = 0
    for arquivo in arquivos:
        if arquivo.is_symlink() or not arquivo.is_file():
            # Link simbólico apontaria para fora do registro versionado.
            invalidos += 1
            continue
        for item, ok in _linhas_jsonl(arquivo):
            linhas_vistas += 1
            if not ok or validar_registro_acesso(item) or item["id"] in ids:
                invalidos += 1
                continue
            # Arquivo mensal AAAA-MM.jsonl só carrega registros do mês:
            # data de outro mês inflaria a cobertura do mês do arquivo
            # e escaparia do período declarado da coleta.
            mes_arquivo = arquivo.stem
            if not re.fullmatch(
                r"\d{4}-(?:0[1-9]|1[0-2])", mes_arquivo
            ) or item["data"][:7] != mes_arquivo:
                # Nome fora do contrato mensal (copia.jsonl,
                # 2026-12-copia.jsonl, 2026-13.jsonl) não escapa da
                # regra do mês só renomeando o arquivo.
                invalidos += 1
                continue
            # Fonte citada comprova o registro (README do registro):
            # declarada ou retrospectiva, com raiz conhecida ela precisa
            # existir versionada; caminho qualquer não prova nada.
            if (
                raiz is not None
                and item.get("fonte") is not None
                and not _fonte_comprova(raiz, item["fonte"])
            ):
                invalidos += 1
                continue
            ids.add(item["id"])
            validos.append(item)
    if not linhas_vistas:
        # Arquivo/diretório só com linhas em branco é cobertura zero
        # silenciosa, como o diretório sem .jsonl: falha sem relatório.
        raise ValueError(
            f"registros de frequência de acesso vazios: {caminho}"
        )
    return validos, invalidos


def _universo_git(raiz: Path) -> list[str]:
    resultado = subprocess.run(
        ["git", "-C", str(raiz), "ls-files"],
        capture_output=True,
        text=True,
        check=False,
    )
    if resultado.returncode:
        # Universo vazio por falha do Git fingiria "0 de 0 sem acesso";
        # falha de leitura propaga, como em contar_historico_git.
        raise RuntimeError(resultado.stderr.strip() or "git ls-files falhou")
    return [
        linha.strip()
        for linha in resultado.stdout.splitlines()
        if linha.strip().startswith(PREFIXOS_UNIVERSO)
    ]


def agregar_frequencia_acesso(
    registros: list[dict[str, Any]],
    *,
    invalidos: int = 0,
    universo: list[str] | None = None,
    inicio: str | None = None,
    fim: str | None = None,
) -> dict[str, Any]:
    """Agrega registros declarados; nunca infere acesso não registrado.

    Período inválido ou invertido levanta ``ValueError``: filtrar em
    silêncio produziria cobertura zero por erro de digitação, que o
    relatório final poderia ler como ausência de coleta. Universo com
    caminho não canônico também falha, e duplicado conta uma vez.
    """
    for rotulo, limite in (("inicio", inicio), ("fim", fim)):
        if limite is not None and not _data_valida(limite):
            raise ValueError(f"periodo_invalido:{rotulo}")
    if inicio is not None and fim is not None and inicio > fim:
        raise ValueError("periodo_invertido")
    if type(invalidos) is not int or invalidos < 0:
        raise ValueError("invalidos_invalido")
    ids_vistos: set[str] = set()
    for registro in registros:
        if validar_registro_acesso(registro):
            # Agregador não confia em entrada não validada: registro
            # malformado direto na API falharia com KeyError ou inflaria
            # a frequência sem passar pelo validador.
            raise ValueError("registro_invalido")
        if registro["id"] in ids_vistos:
            raise ValueError("registro_duplicado")
        ids_vistos.add(registro["id"])
    universo_lista = list(universo or [])
    if any(not _caminho_relativo(caminho) for caminho in universo_lista):
        # Inclui tipo malformado (lista/dict), sem TypeError de unhashable.
        raise ValueError("universo_invalido")
    chaves_universo = [
        unicodedata.normalize("NFKC", caminho).casefold()
        for caminho in universo_lista
    ]
    if len(set(chaves_universo)) != len(chaves_universo):
        # Mesmo arquivo em outra caixa no universo inflaria o total e
        # o "sem acesso registrado" em dobro.
        if len(set(universo_lista)) == len(universo_lista):
            raise ValueError("universo_duplicado")
    universo_unico = sorted(set(universo_lista))
    selecionados = [
        r
        for r in registros
        if (inicio is None or r["data"] >= inicio)
        and (fim is None or r["data"] <= fim)
    ]
    por_arquivo: dict[str, Counter] = {}
    por_tipo: Counter = Counter()
    por_papel: Counter = Counter()
    por_projeto: dict[str, Counter] = {}
    sucesso_por_projeto: dict[str, dict[str, Counter]] = {}
    por_tarefa: dict[str, Counter] = {}
    lacunas: Counter = Counter()
    for registro in selecionados:
        por_papel[registro["papel"]] += 1
        projeto = por_projeto.setdefault(registro["projeto"], Counter())
        projeto["registros"] += 1
        sucesso = sucesso_por_projeto.setdefault(
            registro["projeto"],
            {"desfecho_tarefa": Counter(), "ci": Counter(), "retrabalho": Counter()},
        )
        fluxo = registro["sucesso_fluxo"]
        sucesso["desfecho_tarefa"][fluxo["desfecho_tarefa"]] += 1
        sucesso["ci"][fluxo["ci"]] += 1
        if fluxo["retrabalho_revisao"] is not None:
            sucesso["retrabalho"]["ciclos"] += fluxo["retrabalho_revisao"]
            sucesso["retrabalho"]["registros_observados"] += 1
        tarefa = por_tarefa.setdefault(registro["tarefa"], Counter())
        tarefa["registros"] += 1
        for arquivo in registro["arquivos"]:
            contagem = por_arquivo.setdefault(arquivo["caminho"], Counter())
            contagem["registros"] += 1
            contagem[arquivo["uso"]] += 1
            contagem[arquivo["utilidade"]] += 1
            por_tipo[arquivo["tipo"]] += 1
            tarefa["arquivos"] += 1
            tarefa[arquivo["uso"]] += 1
            projeto["arquivos"] += 1
            projeto[arquivo["uso"]] += 1
            projeto[arquivo["utilidade"]] += 1
        for lacuna in registro.get("lacunas", []):
            procurado = "".join(
                caractere
                for caractere in unicodedata.normalize(
                    "NFKD", " ".join(lacuna["procurado"].split()).casefold()
                )
                if not unicodedata.combining(caractere)
            )
            chave = f"{lacuna['tipo']}: {procurado}"
            lacunas[chave] += 1
    acessados = set(por_arquivo)
    sem_registro = sorted(set(universo_unico) - acessados)
    total_arquivos = sum(por_tipo.values())
    reaproveitados = sum(c["reaproveitado"] for c in por_arquivo.values())
    datas = sorted(r["data"] for r in selecionados)
    return {
        "cobertura": {
            "registros_validos": len(selecionados),
            "registros_invalidos_excluidos": invalidos,
            "periodo_registrado": [datas[0], datas[-1]] if datas else None,
            "tarefas_distintas": len(por_tarefa),
            "origens": dict(
                sorted(Counter(r["origem"] for r in selecionados).items())
            ),
            "vies": (
                "Frequência declarada pelo agente ao fim da execução; "
                "execução sem registro não aparece e arquivo sem registro "
                "não prova desuso. Retrospectivos só entram com fonte "
                "versionada citada."
            ),
        },
        "frequencia_por_arquivo": [
            {
                "caminho": caminho,
                "registros": contagem["registros"],
                "reaproveitado": contagem["reaproveitado"],
                "consultado": contagem["consultado"],
                "util": contagem["util"],
                "neutro": contagem["neutro"],
                "nao_util": contagem["nao_util"],
            }
            for caminho, contagem in sorted(
                por_arquivo.items(),
                key=lambda par: (-par[1]["registros"], par[0]),
            )
        ],
        "frequencia_por_tipo": dict(sorted(por_tipo.items())),
        "registros_por_papel": dict(sorted(por_papel.items())),
        "reaproveitamento_por_tarefa": {
            tarefa: {
                "registros": contagem["registros"],
                "arquivos": contagem["arquivos"],
                "reaproveitado": contagem["reaproveitado"],
                "consultado": contagem["consultado"],
                "taxa_reaproveitamento": (
                    round(contagem["reaproveitado"] / contagem["arquivos"], 3)
                    if contagem["arquivos"]
                    else None
                ),
            }
            for tarefa, contagem in sorted(por_tarefa.items())
        },
        "taxa_reaproveitamento_geral": (
            round(reaproveitados / total_arquivos, 3) if total_arquivos else None
        ),
        "por_projeto": {
            nome: {
                "registros": contagem["registros"],
                "arquivos": contagem["arquivos"],
                "reaproveitado": contagem["reaproveitado"],
                "consultado": contagem["consultado"],
                "util": contagem["util"],
                "neutro": contagem["neutro"],
                "nao_util": contagem["nao_util"],
                "taxa_utilidade": (
                    round(contagem["util"] / contagem["arquivos"], 3)
                    if contagem["arquivos"]
                    else None
                ),
            }
            for nome, contagem in sorted(por_projeto.items())
        },
        "sucesso_fluxo_por_projeto": {
            nome: {
                "desfecho_tarefa": dict(sorted(s["desfecho_tarefa"].items())),
                "ci": dict(sorted(s["ci"].items())),
                "retrabalho_revisao_ciclos": s["retrabalho"]["ciclos"],
                "retrabalho_registros_observados": s["retrabalho"][
                    "registros_observados"
                ],
            }
            for nome, s in sorted(sucesso_por_projeto.items())
        },
        "lacunas_recorrentes": [
            {"lacuna": chave, "ocorrencias": total}
            for chave, total in lacunas.most_common()
        ],
        "universo_sem_acesso_registrado": {
            "universo_total": len(universo_unico),
            "sem_registro_total": len(sem_registro),
            "arquivos": sem_registro,
            "leitura": (
                "Sem acesso registrado no período, dentro do universo "
                "declarado; candidato a revisão de descoberta/prompt, "
                "não a exclusão automática."
            ),
        },
    }


def relatorio_frequencia_markdown(agregado: dict[str, Any]) -> str:
    """Relatório legível do agregado, com cobertura e limites explícitos."""
    cobertura = agregado["cobertura"]
    linhas = [
        "# Frequência de acesso a arquivos (VTX-076)",
        "",
        f"- Registros válidos: **{cobertura['registros_validos']}** "
        f"(inválidos excluídos: {cobertura['registros_invalidos_excluidos']})",
        f"- Período registrado: {cobertura['periodo_registrado']}",
        f"- Tarefas distintas: {cobertura['tarefas_distintas']} · "
        f"origens: {cobertura['origens']}",
        f"- Taxa de reaproveitamento geral: "
        f"{agregado['taxa_reaproveitamento_geral']}",
        f"- Viés de declaração: {cobertura['vies']}",
        "",
        "## Arquivos mais acessados (entre os registrados)",
        "",
        "| Arquivo | Registros | Reaproveitado | Só consultado |",
        "|---|---:|---:|---:|",
    ]
    for item in agregado["frequencia_por_arquivo"][:20]:
        caminho_md = item["caminho"].replace("`", "\\`").replace("|", "\\|")
        linhas.append(
            f"| `{caminho_md}` | {item['registros']} | "
            f"{item['reaproveitado']} | {item['consultado']} |"
        )
    if not agregado["frequencia_por_arquivo"]:
        linhas.append("| — nenhum registro no período — | 0 | 0 | 0 |")
    linhas += [
        "",
        "## Por tipo e por papel",
        "",
        f"- Por tipo de arquivo: {agregado['frequencia_por_tipo']}",
        f"- Registros por papel: {agregado['registros_por_papel']}",
        f"- Por projeto (frequência/utilidade): {agregado['por_projeto']}",
        f"- Sucesso do fluxo por projeto: "
        f"{agregado['sucesso_fluxo_por_projeto']}",
        "",
        "## Lacunas recorrentes",
        "",
    ]
    if agregado["lacunas_recorrentes"]:
        linhas += [
            "- "
            + item["lacuna"]
            .replace("`", "\\`")
            .replace("|", "\\|")
            .replace("[", "\\[")
            .replace("]", "\\]")
            .replace("<", "\\<")
            + f" — {item['ocorrencias']} ocorrência(s)"
            for item in agregado["lacunas_recorrentes"]
        ]
    else:
        linhas.append("- Nenhuma lacuna registrada no período.")
    universo = agregado["universo_sem_acesso_registrado"]
    linhas += [
        "",
        "## Sem acesso registrado no universo declarado",
        "",
        f"{universo['sem_registro_total']} de {universo['universo_total']} "
        f"arquivos do universo. {universo['leitura']}",
        "",
        "## Como alimenta prompt e coordenação",
        "",
        "- Lacuna recorrente (`nao_encontrado`/`desatualizado`) vira tarefa "
        "de base ou correção do documento, não memória de conversa.",
        "- Arquivo muito consultado e pouco reaproveitado indica prompt, "
        "índice ou roteamento falhando: revisar descoberta antes de criar "
        "documento novo.",
        "- Arquivo sem acesso registrado em janela longa é candidato a "
        "revisão de necessidade, com decisão registrada; nunca exclusão "
        "automática por esta métrica.",
        "- Reaproveitamento baixo por tarefa/papel orienta o despacho: "
        "incluir no pacote de contexto o que o papel de fato reaproveita.",
        "",
    ]
    return "\n".join(linhas)


def gerar_relatorio(
    raiz: Path,
    eventos_path: Path,
    acessos_path: Path | None = None,
    universo: list[str] | None = None,
    inicio: str | None = None,
    fim: str | None = None,
) -> dict[str, Any]:
    eventos, invalidos = ler_eventos(eventos_path, raiz)
    invocacoes = Counter(
        evento["rotina"] for evento in eventos if evento["tipo"] == "invocacao"
    )
    comparacoes = [
        evento for evento in eventos if evento["tipo"] == "comparacao_tokens"
    ]
    antes = sum(evento["tokens_antes"] for evento in comparacoes)
    depois = sum(evento["tokens_depois"] for evento in comparacoes)
    economia = antes - depois
    frequencia = None
    if acessos_path is not None:
        registros, invalidos_acesso = ler_registros_acesso(acessos_path, raiz)
        frequencia = agregar_frequencia_acesso(
            registros,
            invalidos=invalidos_acesso,
            universo=universo if universo is not None else _universo_git(raiz),
            inicio=inicio,
            fim=fim,
        )
    fonte_eventos_presente = eventos_path.is_file()
    limites = [
        "Commits por arquivo medem manutenção, não execução.",
        "JSONL de eventos e fontes precisam estar versionados no mesmo repositório.",
        "Comparações de tokens exigem pares antes/depois comparáveis; ausência não é economia zero.",
        "Telemetria local ignorada pelo Git não entra na amostra.",
    ]
    if not fonte_eventos_presente:
        limites.append(
            "Arquivo de eventos ausente: zero invocações/comparações é "
            "ausência de fonte, não evidência de zero usos."
        )
    return {
        "eventos_fonte_presente": fonte_eventos_presente,
        "historico_git_commits_por_arquivo": contar_historico_git(raiz),
        "invocacoes_observadas_por_rotina": dict(sorted(invocacoes.items())),
        "total_invocacoes_observadas": sum(invocacoes.values()),
        "comparacoes_de_tokens": len(comparacoes),
        "tokens_antes_total": antes,
        "tokens_depois_total": depois,
        "economia_tokens_absoluta": economia,
        "economia_tokens_percentual": round(economia / antes * 100, 2) if antes else None,
        "linhas_invalidas_ou_sem_fonte_versionada": invalidos,
        "frequencia_acesso": frequencia,
        "limites": limites,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=RAIZ)
    parser.add_argument(
        "--eventos",
        type=Path,
        default=RAIZ / "docs/evidencias/vtx-076/eventos.jsonl",
        help="JSONL versionado com eventos invocacao/comparacao_tokens",
    )
    parser.add_argument(
        "--acessos",
        type=Path,
        default=RAIZ / "registro/frequencia-acesso",
        help="diretório ou .jsonl de registros de frequência de acesso",
    )
    parser.add_argument(
        "--universo",
        type=Path,
        default=None,
        help="arquivo com um caminho por linha; padrão: git ls-files "
        "nos prefixos do universo declarado",
    )
    parser.add_argument("--inicio", default=None, help="AAAA-MM-DD inclusive")
    parser.add_argument("--fim", default=None, help="AAAA-MM-DD inclusive")
    parser.add_argument(
        "--formato", choices=("json", "markdown"), default="json"
    )
    args = parser.parse_args()
    universo = None
    try:
        if args.universo is not None:
            universo = [
                linha.strip()
                for linha in args.universo.read_text(
                    encoding="utf-8"
                ).splitlines()
                if linha.strip()
            ]
        relatorio = gerar_relatorio(
            args.repo.resolve(),
            args.eventos.resolve(),
            acessos_path=args.acessos.resolve(),
            universo=universo,
            inicio=args.inicio,
            fim=args.fim,
        )
    except (OSError, RuntimeError, ValueError) as erro:
        parser.error(str(erro))
    if args.formato == "markdown":
        print(relatorio_frequencia_markdown(relatorio["frequencia_acesso"]))
    else:
        print(json.dumps(relatorio, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
