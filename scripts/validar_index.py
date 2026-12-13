"""Valida metadados de roteamento e busca simulada do INDEX."""

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "knowledge/roteamento.json"
REQUIRED = (
    "gatilhos",
    "palavras_chave",
    "papel",
    "stack",
    "pre_requisitos",
    "tamanho_estimado",
    "ultima_revisao",
    "exemplo_canonico",
    "quando_nao_usar",
)
STOP = {"a", "o", "os", "as", "de", "da", "do", "das", "dos", "e", "em", "para", "por", "com", "um", "uma", "quero"}


def tokens(value):
    value = unicodedata.normalize("NFKD", str(value).lower())
    value = "".join(char for char in value if not unicodedata.combining(char))
    return {
        token
        for token in re.findall(r"[a-z0-9.+#-]+", value)
        if token not in STOP and len(token) > 1
    }


def score(query, doc):
    terms = tokens(query)
    triggers = set().union(*(tokens(item) for item in doc.get("gatilhos", [])))
    keywords = set().union(*(tokens(item) for item in doc.get("palavras_chave", [])))
    return 4 * len(terms & triggers) + 2 * len(terms & keywords)


def buscar(query, docs, limite=3):
    ranked = sorted(
        docs,
        key=lambda doc: (-score(query, doc), doc.get("caminho", "")),
    )
    return [
        doc["caminho"]
        for doc in ranked[:limite]
        if score(query, doc) > 0
    ]


def validar(data):
    errors = []
    seen = set()
    docs = data.get("documentos", [])

    for index, doc in enumerate(docs):
        path = doc.get("caminho", f"documentos[{index}]")
        if path in seen:
            errors.append(f"{path}: caminho duplicado")
        seen.add(path)

        for field in REQUIRED:
            value = doc.get(field)
            if not value or (
                isinstance(value, list)
                and not any(str(item).strip() for item in value)
            ):
                errors.append(f"{path}: falta metadado {field}")

        if doc.get("tamanho_estimado") not in {"P", "M", "G"}:
            errors.append(f"{path}: tamanho_estimado deve ser P, M ou G")

        for field in ("caminho", "exemplo_canonico"):
            target = ROOT / str(doc.get(field, ""))
            if not target.exists():
                errors.append(
                    f"{path}: {field} inexistente: {doc.get(field)}"
                )

    if not docs:
        errors.append("roteamento sem documentos")

    for intent in data.get("intencoes", []):
        expected = intent.get("esperado")
        found = buscar(intent.get("consulta", ""), docs)
        if expected not in found:
            errors.append(
                f"intenção fora do top 3: {intent.get('consulta')} "
                f"(esperado {expected}; encontrados {found})"
            )

    return errors


def main():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    errors = validar(data)
    if errors:
        raise SystemExit("\n".join(errors))
    print(
        f"INDEX roteável ok: {len(data['documentos'])} documentos; "
        f"{len(data.get('intencoes', []))} intenções no top 3"
    )


if __name__ == "__main__":
    main()
