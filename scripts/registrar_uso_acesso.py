#!/usr/bin/env python3
"""Registro append-only de uso de acessos por agentes (VTX-293).

Responde, para cada uso registrado: qual agente usou qual acesso, quando
e para quê — sem registrar segredo. Cada linha do arquivo de registro é
um envelope JSON com o evento sanitizado (contrato de
``knowledge/seguranca/auditoria-de-acessos.schema.json``) e uma cadeia de
hashes SHA-256: ``hash_anterior`` liga ao ``hash`` da linha anterior, de
modo que adulteração, remoção ou reordenação de linhas é detectável na
verificação. O primeiro hash anterior é o literal ``GENESIS``.

Fronteiras:

- Somente apelidos não secretos: referências seguem padrão slug opaco e
  qualquer valor com cara de credencial, e-mail, CPF, URL ou cabeçalho de
  autorização é recusado (fail-closed), sem ecoar o valor recusado.
- O registro é local e append-only por construção (``O_APPEND`` +
  ``fsync``); ele não é WORM nem substitui o log nativo da plataforma de
  origem. Quem tem escrita no arquivo pode reescrevê-lo inteiro com uma
  cadeia nova — a cadeia detecta adulteração parcial, não substituição
  total; ancoragem externa do hash final é o passo seguinte quando uma
  fonte real for conectada (exige A2 por fonte).
- Registrar não concede acesso: decisão/resultados são declarados por
  quem chama (executor, automação ou revisão) e conferidos na auditoria
  mensal contra a fonte nativa, quando houver.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    import fcntl
except ImportError:  # pragma: no cover - plataformas sem fcntl
    fcntl = None  # type: ignore[assignment]

GENESIS = "GENESIS"

ACOES = frozenset(
    {"leitura", "escrita", "administração", "exportação", "autenticação", "revogação"}
)
DECISOES = frozenset({"permitido", "negado", "nao_verificavel"})
RESULTADOS = frozenset({"sucesso", "falha", "cancelado", "nao_observado"})

_RE_SLUG = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")
_RE_TAREFA = re.compile(r"^[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*$")
# Valores que nunca podem entrar no registro, em nenhum campo.
_RE_PROIBIDO = re.compile(
    r"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
    r"|AKIA[0-9A-Z]{16}|sk_live_[A-Za-z0-9]{12,}|xox[baprs]-[A-Za-z0-9-]{10,}"
    r"|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    r"|(?i:bearer\s+[A-Za-z0-9._-]{8,})"
    r"|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    r"|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"
    r"|(?i:https?://\S+)"
    r"|(?i:\b(?:senha|password|token|segredo|secret|cookie)\s*[:=]\s*\S+))"
)


class ErroRegistro(ValueError):
    """Recusa fail-closed; ``codigo`` é seguro para registrar e exibir."""

    def __init__(self, codigo: str) -> None:
        super().__init__(codigo)
        self.codigo = codigo


def _slug(valor: Any, campo: str, maximo: int = 128) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ErroRegistro(f"campo_invalido:{campo}")
    texto = valor.strip()
    if len(texto) > maximo or not _RE_SLUG.fullmatch(texto):
        raise ErroRegistro(f"campo_invalido:{campo}")
    if _RE_PROIBIDO.search(texto):
        raise ErroRegistro(f"valor_proibido:{campo}")
    return texto


def _finalidade(valor: Any) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ErroRegistro("campo_invalido:purpose")
    texto = " ".join(valor.split())
    if len(texto) > 512:
        raise ErroRegistro("campo_invalido:purpose")
    if _RE_PROIBIDO.search(texto):
        raise ErroRegistro("valor_proibido:purpose")
    return texto


def _opcional_slug(valor: Any, campo: str) -> str | None:
    if valor is None:
        return None
    return _slug(valor, campo)


def montar_evento(
    *,
    actor_role: str,
    access_ref: str,
    resource_ref: str,
    action: str,
    purpose: str,
    decision: str,
    result: str,
    actor_ref: str | None = None,
    task_ref: str | None = None,
    approval_ref: str | None = None,
    run_id: str | None = None,
    trace_id: str | None = None,
    agora: datetime | None = None,
    event_id: str | None = None,
) -> dict[str, Any]:
    """Valida os campos e monta o evento sanitizado do contrato VTX-293."""
    if action not in ACOES:
        raise ErroRegistro("campo_invalido:action")
    if decision not in DECISOES:
        raise ErroRegistro("campo_invalido:decision")
    if result not in RESULTADOS:
        raise ErroRegistro("campo_invalido:result")
    if task_ref is not None and not _RE_TAREFA.fullmatch(task_ref.strip()):
        raise ErroRegistro("campo_invalido:task_ref")
    if event_id is not None and not re.fullmatch(
        r"evt-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", event_id
    ):
        raise ErroRegistro("campo_invalido:event_id")
    instante = agora or datetime.now(UTC)
    if instante.tzinfo is None:
        raise ErroRegistro("campo_invalido:timestamp_utc")
    evento: dict[str, Any] = {
        "event_id": event_id or f"evt-{uuid.uuid4().hex}",
        "timestamp_utc": instante.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "actor_role": _slug(actor_role, "actor_role"),
        "actor_ref": _opcional_slug(actor_ref, "actor_ref"),
        "access_ref": _slug(access_ref, "access_ref"),
        "resource_ref": _slug(resource_ref, "resource_ref", maximo=256),
        "action": action,
        "purpose": _finalidade(purpose),
        "task_ref": task_ref.strip() if task_ref else None,
        "decision": decision,
        "result": result,
        "approval_ref": _opcional_slug(approval_ref, "approval_ref"),
        "run_id": _opcional_slug(run_id, "run_id"),
        "trace_id": _opcional_slug(trace_id, "trace_id"),
    }
    return evento


def _hash_linha(hash_anterior: str, evento: dict[str, Any]) -> str:
    canonico = json.dumps(
        evento, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(f"{hash_anterior}\n{canonico}".encode()).hexdigest()


def ler_registro(caminho: Path) -> list[dict[str, Any]]:
    """Lê e verifica a cadeia inteira; qualquer quebra falha fechado."""
    if not caminho.exists():
        return []
    linhas: list[dict[str, Any]] = []
    hash_anterior = GENESIS
    try:
        texto = caminho.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise ErroRegistro("registro_ilegivel") from None
    for numero, linha in enumerate(texto.splitlines(), start=1):
        if not linha.strip():
            raise ErroRegistro(f"registro_corrompido:linha_{numero}")
        try:
            envelope = json.loads(linha)
        except json.JSONDecodeError:
            raise ErroRegistro(f"registro_corrompido:linha_{numero}") from None
        if not isinstance(envelope, dict) or set(envelope) != {
            "evento",
            "hash_anterior",
            "hash",
        }:
            raise ErroRegistro(f"registro_corrompido:linha_{numero}")
        evento = envelope["evento"]
        if not isinstance(evento, dict):
            raise ErroRegistro(f"registro_corrompido:linha_{numero}")
        # Revalida o conteúdo: linha adulterada com segredo não passa.
        try:
            remontado = montar_evento(
                actor_role=evento.get("actor_role"),
                access_ref=evento.get("access_ref"),
                resource_ref=evento.get("resource_ref"),
                action=evento.get("action"),
                purpose=evento.get("purpose"),
                decision=evento.get("decision"),
                result=evento.get("result"),
                actor_ref=evento.get("actor_ref"),
                task_ref=evento.get("task_ref"),
                approval_ref=evento.get("approval_ref"),
                run_id=evento.get("run_id"),
                trace_id=evento.get("trace_id"),
                agora=datetime.strptime(
                    str(evento.get("timestamp_utc")), "%Y-%m-%dT%H:%M:%SZ"
                ).replace(tzinfo=UTC),
                event_id=evento.get("event_id"),
            )
        except (ErroRegistro, ValueError, TypeError):
            raise ErroRegistro(f"registro_corrompido:linha_{numero}") from None
        if remontado != evento:
            raise ErroRegistro(f"registro_corrompido:linha_{numero}")
        if envelope["hash_anterior"] != hash_anterior:
            raise ErroRegistro(f"cadeia_quebrada:linha_{numero}")
        if envelope["hash"] != _hash_linha(hash_anterior, evento):
            raise ErroRegistro(f"cadeia_quebrada:linha_{numero}")
        hash_anterior = envelope["hash"]
        linhas.append(envelope)
    return linhas


def registrar(caminho: Path, evento: dict[str, Any]) -> dict[str, Any]:
    """Acrescenta o evento ao registro, recusando cadeia já quebrada.

    A leitura da cadeia e o acréscimo acontecem sob trava exclusiva do
    arquivo (quando ``fcntl`` existe), para dois escritores simultâneos
    não bifurcarem a cadeia com o mesmo ``hash_anterior``; ``event_id``
    repetido também é recusado. A permissão 0600 é garantida mesmo se o
    arquivo já existia com permissão mais aberta.
    """
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(caminho, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        if fcntl is not None:
            fcntl.flock(fd, fcntl.LOCK_EX)
        os.fchmod(fd, 0o600)
        existentes = ler_registro(caminho)
        if any(
            linha["evento"].get("event_id") == evento.get("event_id")
            for linha in existentes
        ):
            raise ErroRegistro("evento_duplicado:event_id")
        hash_anterior = existentes[-1]["hash"] if existentes else GENESIS
        envelope = {
            "evento": evento,
            "hash_anterior": hash_anterior,
            "hash": _hash_linha(hash_anterior, evento),
        }
        dados = (
            json.dumps(envelope, ensure_ascii=False, sort_keys=True) + "\n"
        ).encode("utf-8")
        while dados:
            escritos = os.write(fd, dados)
            dados = dados[escritos:]
        os.fsync(fd)
    finally:
        os.close(fd)
    return envelope


def consultar(
    caminho: Path,
    *,
    actor_role: str | None = None,
    access_ref: str | None = None,
    task_ref: str | None = None,
) -> list[dict[str, Any]]:
    """Devolve os eventos (cadeia verificada) que casam com os filtros."""
    eventos = [linha["evento"] for linha in ler_registro(caminho)]
    if actor_role is not None:
        eventos = [e for e in eventos if e["actor_role"] == actor_role]
    if access_ref is not None:
        eventos = [e for e in eventos if e["access_ref"] == access_ref]
    if task_ref is not None:
        eventos = [e for e in eventos if e["task_ref"] == task_ref]
    return eventos


def _comando_registrar(args: argparse.Namespace) -> int:
    evento = montar_evento(
        actor_role=args.actor_role,
        actor_ref=args.actor_ref,
        access_ref=args.access_ref,
        resource_ref=args.resource_ref,
        action=args.action,
        purpose=args.purpose,
        task_ref=args.task_ref,
        decision=args.decision,
        result=args.result,
        approval_ref=args.approval_ref,
        run_id=args.run_id,
        trace_id=args.trace_id,
    )
    envelope = registrar(Path(args.registro), evento)
    print(json.dumps(envelope, ensure_ascii=False, sort_keys=True))
    return 0


def _comando_verificar(args: argparse.Namespace) -> int:
    linhas = ler_registro(Path(args.registro))
    ultimo = linhas[-1]["hash"] if linhas else GENESIS
    print(json.dumps({"eventos": len(linhas), "hash_final": ultimo}))
    return 0


def _comando_consultar(args: argparse.Namespace) -> int:
    eventos = consultar(
        Path(args.registro),
        actor_role=args.actor_role,
        access_ref=args.access_ref,
        task_ref=args.task_ref,
    )
    for evento in eventos:
        print(json.dumps(evento, ensure_ascii=False, sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="comando", required=True)

    p_reg = sub.add_parser("registrar", help="acrescenta um evento de uso")
    p_reg.add_argument("--registro", required=True)
    p_reg.add_argument("--actor-role", required=True)
    p_reg.add_argument("--actor-ref")
    p_reg.add_argument("--access-ref", required=True)
    p_reg.add_argument("--resource-ref", required=True)
    p_reg.add_argument("--action", required=True, choices=sorted(ACOES))
    p_reg.add_argument("--purpose", required=True)
    p_reg.add_argument("--task-ref")
    p_reg.add_argument("--decision", required=True, choices=sorted(DECISOES))
    p_reg.add_argument("--result", required=True, choices=sorted(RESULTADOS))
    p_reg.add_argument("--approval-ref")
    p_reg.add_argument("--run-id")
    p_reg.add_argument("--trace-id")
    p_reg.set_defaults(func=_comando_registrar)

    p_ver = sub.add_parser("verificar", help="verifica a cadeia de hashes")
    p_ver.add_argument("--registro", required=True)
    p_ver.set_defaults(func=_comando_verificar)

    p_con = sub.add_parser("consultar", help="lista eventos filtrados")
    p_con.add_argument("--registro", required=True)
    p_con.add_argument("--actor-role")
    p_con.add_argument("--access-ref")
    p_con.add_argument("--task-ref")
    p_con.set_defaults(func=_comando_consultar)

    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ErroRegistro as erro:
        print(json.dumps({"erro": erro.codigo}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
