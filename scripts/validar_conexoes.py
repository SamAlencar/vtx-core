"""Valida os manifestos declarativos de conexões por projeto."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "projects/CONEXOES.schema.json"
MANIFESTOS = (
    ROOT / "projects/vtx-core/conexoes.yaml",
    ROOT / "projects/plataforma-projetos/conexoes.yaml",
)


def validar_manifesto(
    manifesto: Any,
    ferramentas_validas: set[str],
    projeto_esperado: str | None = None,
) -> list[str]:
    """Valida estrutura, referência ao catálogo e IDs locais."""
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    erros: list[str] = []
    validator = jsonschema.Draft202012Validator(schema)
    for erro in sorted(validator.iter_errors(manifesto), key=lambda item: str(list(item.path))):
        caminho = ".".join(str(parte) for parte in erro.absolute_path) or "$"
        erros.append(f"{caminho}: {erro.message}")
    if erros:
        return erros

    if projeto_esperado and manifesto["projeto_id"] != projeto_esperado:
        erros.append(
            f"projeto_id deve ser {projeto_esperado!r}, "
            f"recebido {manifesto['projeto_id']!r}"
        )
    vistos: set[str] = set()
    for conexao in manifesto["conexoes"]:
        identificador = conexao["id"]
        if identificador in vistos:
            erros.append(f"{identificador}: id de conexão duplicado")
        vistos.add(identificador)
        ferramenta = conexao["ferramenta_id"]
        if ferramenta not in ferramentas_validas:
            erros.append(f"{identificador}: ferramenta_id fora do catálogo: {ferramenta}")
    return erros


def carregar_ferramentas() -> set[str]:
    catalogo = yaml.safe_load(
        (ROOT / "knowledge/ferramentas/recursos.yaml").read_text(encoding="utf-8")
    )
    return {item["id"] for item in catalogo["recursos"]}


def main() -> int:
    ferramentas = carregar_ferramentas()
    falhas: list[str] = []
    for caminho in MANIFESTOS:
        manifesto = yaml.safe_load(caminho.read_text(encoding="utf-8"))
        erros = validar_manifesto(
            manifesto,
            ferramentas,
            projeto_esperado=caminho.parent.name,
        )
        falhas.extend(f"{caminho.relative_to(ROOT)}: {erro}" for erro in erros)
    if falhas:
        print("\n".join(falhas))
        return 1
    print(f"{len(MANIFESTOS)} manifestos de conexões válidos; catálogo F12 conferido.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
