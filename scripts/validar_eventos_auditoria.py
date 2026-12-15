"""Valida eventos JSONL já sanitizados contra o contrato VTX-293.

O comando é somente leitura e não sanitiza nem torna logs brutos seguros.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema

RAIZ = Path(__file__).resolve().parents[1]
SCHEMA = RAIZ / "knowledge/seguranca/auditoria-de-acessos.schema.json"
MAX_ARQUIVO_BYTES = 10 * 1024 * 1024
MAX_LINHA_BYTES = 256 * 1024
MAX_DIAGNOSTICOS = 100


class JSONDuplicadoError(ValueError):
    """Indica chave repetida em objeto JSON."""


def _objeto_sem_chaves_duplicadas(pares: list[tuple[str, Any]]) -> dict[str, Any]:
    objeto: dict[str, Any] = {}
    for chave, valor in pares:
        if chave in objeto:
            raise JSONDuplicadoError
        objeto[chave] = valor
    return objeto


def _caminho_erro(
    erro: jsonschema.ValidationError, campos_conhecidos: set[str]
) -> str:
    """Formata o caminho sem ecoar nomes arbitrários vindos da entrada."""
    partes: list[str] = []
    for parte in erro.absolute_path:
        if isinstance(parte, str):
            partes.append(
                parte if parte in campos_conhecidos else "[campo-nao-reconhecido]"
            )
        else:
            partes.append(str(parte))
    if erro.validator == "additionalProperties":
        partes.append("[campo-nao-reconhecido]")
    return "$" if not partes else "$." + ".".join(partes)


def validar_arquivo(caminho: Path, schema_path: Path = SCHEMA) -> tuple[int, list[str]]:
    """Valida JSONL limitado em tamanho sem incluir valores dos eventos nos erros."""
    try:
        with caminho.open("rb") as arquivo:
            conteudo = arquivo.read(MAX_ARQUIVO_BYTES + 1)
        if len(conteudo) > MAX_ARQUIVO_BYTES:
            return 0, ["arquivo excede o limite de tamanho permitido"]
        texto = conteudo.decode("utf-8")
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        validador = jsonschema.Draft202012Validator(
            schema, format_checker=jsonschema.FormatChecker()
        )
        campos_conhecidos = set(schema.get("properties", {}))
        linhas = texto.splitlines()
    except (OSError, UnicodeError, json.JSONDecodeError, jsonschema.SchemaError):
        return 0, ["não foi possível ler o arquivo ou o schema"]

    quantidade = 0
    erros: list[str] = []
    for numero, linha in enumerate(linhas, start=1):
        if len(erros) >= MAX_DIAGNOSTICOS:
            erros.append(
                f"demais diagnósticos omitidos após {MAX_DIAGNOSTICOS} ocorrências"
            )
            break
        if len(linha.encode("utf-8")) > MAX_LINHA_BYTES:
            erros.append(f"linha {numero}: excede o limite de tamanho permitido")
            continue
        if not linha.strip():
            continue
        try:
            evento = json.loads(
                linha, object_pairs_hook=_objeto_sem_chaves_duplicadas
            )
        except RecursionError:
            erros.append(
                f"linha {numero}: JSON excede a profundidade de processamento"
            )
            continue
        except (json.JSONDecodeError, JSONDuplicadoError):
            erros.append(f"linha {numero}: JSON inválido ou com chave duplicada")
            continue

        quantidade += 1
        if not isinstance(evento, dict):
            erros.append(f"linha {numero}: $ deve ser um objeto JSON")
            continue

        try:
            erros_validacao = sorted(
                validador.iter_errors(evento),
                key=lambda item: _caminho_erro(item, campos_conhecidos),
            )
            for erro in erros_validacao:
                caminho_erro = _caminho_erro(erro, campos_conhecidos)
                erros.append(
                    f"linha {numero}: {caminho_erro} "
                    f"não atende ao schema ({erro.validator})"
                )
        except RecursionError:
            erros.append(
                f"linha {numero}: estrutura excede a profundidade de validação"
            )
    return quantidade, erros


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Valida eventos JSONL previamente sanitizados da VTX-293."
    )
    parser.add_argument("arquivo", type=Path, help="arquivo JSONL local já sanitizado")
    args = parser.parse_args(argv)

    quantidade, erros = validar_arquivo(args.arquivo)
    if erros:
        for erro in erros:
            print(erro, file=sys.stderr)
        return 1

    print(f"OK: {quantidade} evento(s) validado(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
