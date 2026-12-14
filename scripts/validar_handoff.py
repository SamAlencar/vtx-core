"""Valida um artefato de handoff contra o schema versionado da VTX."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import jsonschema
import yaml

RAIZ = Path(__file__).resolve().parents[1]
SCHEMA_PATH = RAIZ / "knowledge/processos/handoff.schema.json"
CAMPOS_TEXTO_NAO_BRANCOS = ("dono", "artefato", "criterio_saida")


def carregar_schema() -> dict:
    """Carrega e verifica o próprio contrato antes de validar payloads."""
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def validar_documento(documento: object) -> list[str]:
    """Retorna erros de contrato; lista vazia significa payload válido."""
    erros = []
    if isinstance(documento, dict):
        for campo in CAMPOS_TEXTO_NAO_BRANCOS:
            valor = documento.get(campo)
            if isinstance(valor, str) and not valor.strip():
                erros.append(f"{campo}: deve conter ao menos um caractere não branco")

    validador = jsonschema.Draft202012Validator(carregar_schema())
    for erro in sorted(validador.iter_errors(documento), key=lambda item: list(map(str, item.absolute_path))):
        caminho = ".".join(str(parte) for parte in erro.absolute_path) or "$"
        erros.append(f"{caminho}: {erro.message}")
    return erros


def validar_arquivo(caminho: Path) -> list[str]:
    """Lê YAML com safe_load e aplica o contrato estrito."""
    try:
        documento = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    except yaml.YAMLError as erro:
        return [f"YAML inválido: {erro}"]
    return validar_documento(documento)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path, help="arquivo YAML de handoff")
    args = parser.parse_args()
    erros = validar_arquivo(args.arquivo)
    if erros:
        print("\n".join(erros), file=sys.stderr)
        return 1
    print(f"Handoff válido: {args.arquivo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
