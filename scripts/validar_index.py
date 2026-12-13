"""Valida o catálogo de roteamento e a cobertura da base knowledge."""

import json
import re
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "knowledge/roteamento.json"
REQUIRED = (
    "caminho", "gatilhos", "palavras_chave", "papel", "prompt", "stack",
    "pre_requisitos", "tamanho_estimado", "ultima_revisao",
    "exemplo_canonico", "quando_nao_usar",
)
LIST_FIELDS = ("gatilhos", "palavras_chave", "stack", "pre_requisitos")
TEXT_FIELDS = (
    "papel", "prompt", "tamanho_estimado", "ultima_revisao",
    "exemplo_canonico", "quando_nao_usar",
)
STOP = {
    "a", "o", "os", "as", "de", "da", "do", "das", "dos", "e", "em",
    "para", "por", "com", "um", "uma", "quero",
}


def tokens(value):
    value = unicodedata.normalize("NFKD", str(value).lower())
    value = "".join(char for char in value if not unicodedata.combining(char))
    return {
        token for token in re.findall(r"[a-z0-9.+#-]+", value)
        if token not in STOP and len(token) > 1
    }


def score(query, doc):
    if not isinstance(doc, dict):
        return 0
    terms = tokens(query)
    triggers = doc.get("gatilhos", [])
    keywords = doc.get("palavras_chave", [])
    if not isinstance(triggers, list):
        triggers = []
    if not isinstance(keywords, list):
        keywords = []
    trigger_terms = set().union(
        *(tokens(item) for item in triggers if isinstance(item, str))
    )
    keyword_terms = set().union(
        *(tokens(item) for item in keywords if isinstance(item, str))
    )
    return 4 * len(terms & trigger_terms) + 2 * len(terms & keyword_terms)


def _path(doc):
    return str(doc.get("caminho", "")) if isinstance(doc, dict) else ""


def buscar(query, docs, limite=3):
    ranked = sorted(docs, key=lambda doc: (-score(query, doc), _path(doc)))
    return [
        doc["caminho"] for doc in ranked[:limite]
        if score(query, doc) > 0
        and isinstance(doc.get("caminho"), str)
        and doc["caminho"].strip()
    ]


def validar(data, root=ROOT):
    errors = []
    if not isinstance(data, dict):
        return ["raiz do roteamento deve ser objeto"]
    docs = data.get("documentos", [])
    exclusions = data.get("fora_roteamento", [])
    intents = data.get("intencoes", [])
    if not isinstance(docs, list) or not docs:
        return ["documentos deve ser uma lista não vazia"]
    if not isinstance(exclusions, list):
        return ["fora_roteamento deve ser uma lista"]
    if not isinstance(intents, list):
        return ["intencoes deve ser uma lista"]

    seen = set()
    for index, doc in enumerate(docs):
        label = f"documentos[{index}]"
        if not isinstance(doc, dict):
            errors.append(f"{label}: documento deve ser objeto")
            continue
        path = doc.get("caminho")
        if not isinstance(path, str) or not path.strip():
            errors.append(f"{label}: caminho deve ser texto não vazio")
        else:
            label = path
            if path in seen:
                errors.append(f"{path}: caminho duplicado")
            seen.add(path)
        for field in REQUIRED:
            if field not in doc or doc[field] is None:
                errors.append(f"{label}: falta metadado {field}")
        for field in LIST_FIELDS:
            value = doc.get(field)
            if not isinstance(value, list) or not value:
                errors.append(f"{label}: {field} deve ser lista não vazia")
            elif any(not isinstance(item, str) or not item.strip() for item in value):
                errors.append(f"{label}: {field} deve conter apenas textos não vazios")
        for field in TEXT_FIELDS:
            value = doc.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}: {field} deve ser texto não vazio")
        size = doc.get("tamanho_estimado")
        if not isinstance(size, str) or size not in {"P", "M", "G"}:
            errors.append(f"{label}: tamanho_estimado deve ser P, M ou G")
        revision = doc.get("ultima_revisao")
        if isinstance(revision, str) and revision.strip():
            try:
                date.fromisoformat(revision)
            except ValueError:
                errors.append(f"{label}: ultima_revisao deve usar YYYY-MM-DD")
        prompt = doc.get("prompt")
        if isinstance(prompt, str) and prompt.strip():
            prompt_path = root / ".github" / "prompts" / f"{prompt}.prompt.md"
            if not prompt_path.is_file():
                errors.append(
                    f"{label}: prompt sem arquivo {prompt_path.relative_to(root)}"
                )
        role = doc.get("papel")
        if isinstance(role, str) and role.strip():
            if not (root / "agents" / f"{role}.md").is_file():
                errors.append(f"{label}: papel sem agente agents/{role}.md")

        for field in ("caminho", "exemplo_canonico"):
            value = doc.get(field)
            if not isinstance(value, str) or not value.strip():
                continue
            target = (root / value).resolve()
            try:
                target.relative_to(root.resolve())
            except ValueError:
                errors.append(f"{label}: {field} fora do repositório: {value}")
                continue
            if not target.exists():
                errors.append(f"{label}: {field} inexistente: {value}")

    excluded = {}
    for index, item in enumerate(exclusions):
        if not isinstance(item, dict):
            errors.append(f"fora_roteamento[{index}] deve ser objeto")
            continue
        path, reason = item.get("caminho"), item.get("motivo")
        if not isinstance(path, str) or not path.strip():
            errors.append(f"fora_roteamento[{index}]: caminho inválido")
            continue
        if not isinstance(reason, str) or not reason.strip():
            errors.append(f"{path}: exclusão precisa de justificativa")
        if path in excluded:
            errors.append(f"{path}: exclusão duplicada")
        excluded[path] = reason

    overlap = seen & set(excluded)
    for path in sorted(overlap):
        errors.append(f"{path}: não pode estar roteado e excluído")

    knowledge = root / "knowledge"
    actual = {
        p.relative_to(root).as_posix()
        for p in knowledge.rglob("*.md")
    } if knowledge.exists() else set()
    declared = seen | set(excluded)
    for path in sorted(actual - declared):
        errors.append(
            f"{path}: documento novo sem metadados nem justificativa de exclusão"
        )
    for path in sorted(declared - actual):
        errors.append(f"{path}: documento declarado mas inexistente")

    intent_coverage = set()
    for index, intent in enumerate(intents):
        if not isinstance(intent, dict):
            errors.append(f"intencoes[{index}] deve ser objeto")
            continue
        query, expected = intent.get("consulta"), intent.get("esperado")
        if not isinstance(query, str) or not query.strip():
            errors.append(f"intencoes[{index}]: consulta deve ser texto não vazio")
            continue
        if not isinstance(expected, str) or not expected.strip():
            errors.append(f"intencoes[{index}]: esperado deve ser texto não vazio")
            continue
        intent_coverage.add(expected)
        found = buscar(query, docs)
        if expected not in found:
            errors.append(
                f"intenção fora do top 3: {query} "
                f"(esperado {expected}; encontrados {found})"
            )
    for path in sorted(seen - intent_coverage):
        errors.append(f"{path}: documento roteável sem intenção simulada")

    return errors


def main():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    errors = validar(data)
    if errors:
        raise SystemExit("\n".join(errors))
    print(
        f"INDEX roteável ok: {len(data['documentos'])} documentos; "
        f"{len(data['intencoes'])} intenções; "
        f"{len(data['fora_roteamento'])} exclusões justificadas"
    )


if __name__ == "__main__":
    main()
