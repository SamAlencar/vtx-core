"""Executor confiável de segredos para agentes (VTX-289).

O agente pede uma operação allowlisted pelo nome lógico. O valor da
credencial existe somente no ambiente deste processo — injetado pelo
GitHub Secrets/Environments no step de CI ou pelo ``.env`` local fora do
Git, conforme a decisão A2-2026-12-12-segredos — e nunca é devolvido,
impresso ou aceito como argumento. A saída é JSON sanitizado com
metadados da operação (projeto, ambiente, conta de serviço, escopo) e o
resultado mínimo necessário.

Fronteira: este módulo não cria isolamento de sistema operacional. Ele
deve rodar onde o agente não tem shell nem leitura do ambiente: step de
CI sem o agente presente, ou processo local sob identidade técnica
distinta (conta de serviço) com permissões próprias. Se o agente
compartilha usuário/shell irrestrito com o executor, não alegar que ele
usa a chave sem poder lê-la; ver ``knowledge/seguranca/cofre-de-segredos.md``.

Sem shell arbitrário: o registro só pode nomear operações embutidas
neste módulo, cada uma com escopo exato de menor privilégio. Registro
inválido, operação fora da allowlist, ambiente divergente, revisão
vencida ou credencial ausente falham fechado (``ErroExecutor``) sem
emitir valor, prefixo, sufixo ou hash da credencial.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import re
import sys
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

REGISTRO_PADRAO = Path(__file__).with_name("executor_seguro_registro.json")

AMBIENTES = frozenset({"dev", "staging", "prod"})

# Operações embutidas e o único escopo aceito para cada uma. O registro
# não pode inventar operação, comando ou escopo mais amplo.
ESCOPO_POR_OPERACAO: dict[str, tuple[str, ...]] = {
    "verificar-presenca": ("presenca:verificar",),
    "assinar-desafio": ("desafio:assinar",),
}

CAMPOS_OBRIGATORIOS = frozenset(
    {
        "nome",
        "variavel",
        "conta_servico",
        "projeto",
        "ambiente",
        "finalidade",
        "escopo",
        "revisao_ate",
        "origem",
    }
)
CAMPOS_OPCIONAIS = frozenset({"aprovacao"})
# Nomes de campo que indicariam valor secreto no registro versionado.
CAMPOS_PROIBIDOS = frozenset(
    {"valor", "senha", "password", "token", "segredo", "secret", "chave", "key"}
)
VARIAVEIS_SISTEMA = frozenset(
    {"PATH", "HOME", "USER", "SHELL", "PWD", "LANG", "TERM", "HOSTNAME"}
)

_RE_NOME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_RE_VARIAVEL = re.compile(r"^[A-Z][A-Z0-9_]{2,63}$")
_RE_CONTA = re.compile(r"^svc-[a-z0-9]+(?:-[a-z0-9]+)+$")
_RE_ESCOPO = re.compile(r"^[a-z0-9-]+:[a-z0-9-]+$")
_RE_DESAFIO = re.compile(r"^[A-Za-z0-9._-]{16,128}$")
_RE_CREDENCIAL = re.compile(
    r"(?:gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|sk_live_[A-Za-z0-9]{12,}"
    r"|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)"
)


class ErroExecutor(ValueError):
    """Recusa fail-closed; ``codigo`` é seguro para registrar e exibir."""

    def __init__(self, codigo: str) -> None:
        super().__init__(codigo)
        self.codigo = codigo


@dataclass(frozen=True)
class Operacao:
    nome: str
    variavel: str
    conta_servico: str
    projeto: str
    ambiente: str
    finalidade: str
    escopo: tuple[str, ...]
    revisao_ate: date
    origem: str
    aprovacao: str | None = None


def _texto(valor: Any, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ErroExecutor(f"registro_invalido:{campo}")
    if _RE_CREDENCIAL.search(valor):
        raise ErroExecutor(f"registro_invalido:{campo}")
    return valor.strip()


def _validar_operacao(bruta: Any, hoje: date) -> Operacao:
    if not isinstance(bruta, dict):
        raise ErroExecutor("registro_invalido:operacao")
    campos = set(bruta)
    if campos & CAMPOS_PROIBIDOS:
        raise ErroExecutor("registro_invalido:campo_proibido")
    if not CAMPOS_OBRIGATORIOS <= campos:
        raise ErroExecutor("registro_invalido:campo_ausente")
    if not campos <= CAMPOS_OBRIGATORIOS | CAMPOS_OPCIONAIS:
        raise ErroExecutor("registro_invalido:campo_desconhecido")

    nome = _texto(bruta["nome"], "nome")
    if not _RE_NOME.fullmatch(nome) or nome not in ESCOPO_POR_OPERACAO:
        raise ErroExecutor("registro_invalido:nome")

    variavel = _texto(bruta["variavel"], "variavel")
    if not _RE_VARIAVEL.fullmatch(variavel) or variavel in VARIAVEIS_SISTEMA:
        raise ErroExecutor("registro_invalido:variavel")

    projeto = _texto(bruta["projeto"], "projeto")
    if not _RE_NOME.fullmatch(projeto):
        raise ErroExecutor("registro_invalido:projeto")

    ambiente = _texto(bruta["ambiente"], "ambiente")
    if ambiente not in AMBIENTES:
        raise ErroExecutor("registro_invalido:ambiente")

    conta = _texto(bruta["conta_servico"], "conta_servico")
    # Menor privilégio também na identidade: a conta de serviço precisa
    # ser svc-<projeto>-<ambiente>-<finalidade>, sem reaproveitar conta
    # de outro projeto ou ambiente.
    if not _RE_CONTA.fullmatch(conta) or not conta.startswith(
        f"svc-{projeto}-{ambiente}-"
    ):
        raise ErroExecutor("registro_invalido:conta_servico")

    escopo_bruto = bruta["escopo"]
    if (
        not isinstance(escopo_bruto, list)
        or not escopo_bruto
        or not all(isinstance(item, str) for item in escopo_bruto)
    ):
        raise ErroExecutor("registro_invalido:escopo")
    escopo = tuple(item.strip() for item in escopo_bruto)
    if len(set(escopo)) != len(escopo) or any(
        not _RE_ESCOPO.fullmatch(item) or item.startswith("admin:")
        for item in escopo
    ):
        raise ErroExecutor("registro_invalido:escopo")
    if escopo != ESCOPO_POR_OPERACAO[nome]:
        raise ErroExecutor("registro_invalido:escopo")

    try:
        revisao_ate = date.fromisoformat(_texto(bruta["revisao_ate"], "revisao_ate"))
    except ValueError:
        raise ErroExecutor("registro_invalido:revisao_ate") from None
    if revisao_ate < hoje:
        raise ErroExecutor("registro_invalido:revisao_vencida")

    aprovacao = bruta.get("aprovacao")
    if aprovacao is not None:
        aprovacao = _texto(aprovacao, "aprovacao")
    if ambiente == "prod" and not aprovacao:
        raise ErroExecutor("registro_invalido:aprovacao")

    return Operacao(
        nome=nome,
        variavel=variavel,
        conta_servico=conta,
        projeto=projeto,
        ambiente=ambiente,
        finalidade=_texto(bruta["finalidade"], "finalidade"),
        escopo=escopo,
        revisao_ate=revisao_ate,
        origem=_texto(bruta["origem"], "origem"),
        aprovacao=aprovacao,
    )


def carregar_registro(
    caminho: Path | str = REGISTRO_PADRAO, hoje: date | None = None
) -> dict[str, Operacao]:
    """Lê e valida o registro de operações; qualquer desvio falha fechado."""
    try:
        bruto = json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ErroExecutor("registro_ilegivel") from None
    if not isinstance(bruto, dict) or set(bruto) != {"operacoes"}:
        raise ErroExecutor("registro_invalido:raiz")
    lista = bruto["operacoes"]
    if not isinstance(lista, list) or not lista:
        raise ErroExecutor("registro_invalido:operacoes")
    registro: dict[str, Operacao] = {}
    for bruta in lista:
        operacao = _validar_operacao(bruta, hoje or date.today())
        if operacao.nome in registro:
            raise ErroExecutor("registro_invalido:duplicada")
        registro[operacao.nome] = operacao
    return registro


def sanitizar(texto: str, segredo: str | None = None) -> str:
    """Remove o valor conhecido e padrões de credencial de um texto."""
    limpo = texto
    if segredo:
        limpo = limpo.replace(segredo, "[removido]")
    return _RE_CREDENCIAL.sub("[removido]", limpo)


def executar(
    nome: str,
    registro: Mapping[str, Operacao],
    ambiente_executor: str | None,
    parametros: Mapping[str, str] | None = None,
    environ: Mapping[str, str] | None = None,
    agora: datetime | None = None,
) -> dict[str, Any]:
    """Executa uma operação allowlisted sem expor o valor da credencial.

    O agente fornece apenas o nome lógico e parâmetros não secretos
    validados. O retorno contém metadados e o resultado mínimo; nunca o
    valor, trecho ou hash da credencial.
    """
    operacao = registro.get(nome)
    if operacao is None:
        raise ErroExecutor("operacao_nao_permitida")
    if ambiente_executor != operacao.ambiente:
        raise ErroExecutor("ambiente_divergente")

    ambiente = os.environ if environ is None else environ
    segredo = ambiente.get(operacao.variavel, "")
    if not segredo.strip():
        raise ErroExecutor("credencial_ausente")

    parametros = dict(parametros or {})
    detalhe: dict[str, Any]
    if operacao.nome == "verificar-presenca":
        if parametros:
            raise ErroExecutor("parametro_nao_permitido")
        detalhe = {"presente": True}
    elif operacao.nome == "assinar-desafio":
        if set(parametros) != {"desafio"}:
            raise ErroExecutor("parametro_nao_permitido")
        desafio = parametros["desafio"]
        if not _RE_DESAFIO.fullmatch(desafio) or segredo in desafio:
            raise ErroExecutor("parametro_invalido")
        # Prova de uso verificável pelo serviço sem revelar o valor: o
        # HMAC é derivado com finalidade e operação no domínio, e o
        # desafio é validado para não virar oráculo de texto arbitrário.
        mensagem = f"vtx-executor:{operacao.nome}:{desafio}".encode()
        prova = hmac.new(segredo.encode(), mensagem, hashlib.sha256).hexdigest()
        detalhe = {"prova_hmac_sha256": prova}
    else:  # pragma: no cover - registro validado só aceita operações embutidas
        raise ErroExecutor("operacao_nao_permitida")

    instante = agora or datetime.now(UTC)
    resultado: dict[str, Any] = {
        "resultado": "sucesso",
        "operacao": operacao.nome,
        "projeto": operacao.projeto,
        "ambiente": operacao.ambiente,
        "conta_servico": operacao.conta_servico,
        "escopo": list(operacao.escopo),
        "finalidade": operacao.finalidade,
        "referencia_logica": operacao.variavel,
        "id_operacao": uuid.uuid4().hex,
        "executado_em": instante.astimezone(UTC).isoformat(),
        "detalhe": detalhe,
    }
    if segredo in json.dumps(resultado, ensure_ascii=False):
        raise ErroExecutor("saida_bloqueada")
    return resultado


def main(
    argv: list[str] | None = None, environ: Mapping[str, str] | None = None
) -> int:
    ambiente = os.environ if environ is None else environ
    parser = argparse.ArgumentParser(
        description="Executor confiável de segredos (VTX-289); nunca imprime o valor."
    )
    parser.add_argument("operacao", help="nome lógico da operação allowlisted")
    # Sem --registro: quem invoca não escolhe o registro. Aceitar um
    # registro arbitrário permitiria apontar para qualquer variável do
    # ambiente do executor e usar a prova HMAC como oráculo fora da
    # allowlist versionada e revisada.
    parser.add_argument(
        "--ambiente",
        default=ambiente.get("VTX_AMBIENTE"),
        help="ambiente do executor; deve coincidir com o registro",
    )
    parser.add_argument("--desafio", default=None, help="desafio não secreto")
    args = parser.parse_args(argv)

    parametros: dict[str, str] = {}
    if args.desafio is not None:
        parametros["desafio"] = args.desafio
    try:
        registro = carregar_registro(REGISTRO_PADRAO)
        resultado = executar(
            args.operacao, registro, args.ambiente, parametros, environ=ambiente
        )
    except ErroExecutor as erro:
        print(
            json.dumps(
                {"resultado": "negado", "codigo": erro.codigo},
                ensure_ascii=False,
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 2
    print(json.dumps(resultado, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
