"""Valida eventos JSONL já sanitizados contra o contrato VTX-293.

O comando é somente leitura e não sanitiza nem torna logs brutos seguros.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import jsonschema

RAIZ = Path(__file__).resolve().parents[1]
SCHEMA = RAIZ / "knowledge/seguranca/auditoria-de-acessos.schema.json"


def _caminho_erro(erro: jsonschema.ValidationError) -> str:
    partes = [str(parte) for parte in erro.absolute_path]
    return "$" if not partes else "$." + ".".join(partes)


def validar_arquivo(caminho: Path, schema_path: Path = SCHEMA) -> tuple[int, list[str]]:
    """Valida linhas JSON não vazias sem incluir valores dos eventos nos erros."""
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        validador = jsonschema.Draft202012Validator(
            schema, format_checker=jsonschema.FormatChecker()
        )
        linhas = caminho.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError, json.JSONDecodeError, jsonschema.SchemaError):
        return 0, ["não foi possível ler o arquivo ou o schema"]

    quantidade = 0
    erros: list[str] = []
    for numero, texto in enumerate(linhas, start=1):
        if not texto.strip():
            continue
        try:
            evento = json.loads(texto)
        except json.JSONDecodeError:
            erros.append(f"linha {numero}: JSON inválido")
            continue

        quantidade += 1
        for erro in sorted(validador.iter_errors(evento), key=_caminho_erro):
            erros.append(
                f"linha {numero}: {_caminho_erro(erro)} "
                f"não atende ao schema ({erro.validator})"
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
