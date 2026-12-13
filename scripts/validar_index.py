"""Valida metadados de roteamento e busca simulada do INDEX."""
import json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "knowledge/roteamento.json"
REQUIRED = ("gatilhos", "palavras_chave", "papel", "stack", "pre_requisitos", "tamanho_estimado", "ultima_revisao", "exemplo_canonico", "quando_nao_usar")
STOP = {"a","o","os","as","de","da","do","das","dos","e","em","para","por","com","um","uma","quero"}

def tokens(value):
    value = unicodedata.normalize("NFKD", str(value).lower())
    value = "".join(c for c in value if not unicodedata.combining(c))
    return {t for t in re.findall(r"[a-z0-9.+#-]+", value) if t not in STOP and len(t) > 1}

def score(query, doc):
    terms = tokens(query)
    triggers = set().union(*(tokens(x) for x in doc["gatilhos"]))
    keywords = set().union(*(tokens(x) for x in doc["palavras_chave"]))
    return 4 * len(terms & triggers) + 2 * len(terms & keywords)

def buscar(query, docs, limite=3):
    ranked = sorted(docs, key=lambda d: (-score(query, d), d["caminho"]))
    return [d["caminho"] for d in ranked[:limite] if score(query, d) > 0]

def validar(data):
    errors, seen = [], set()
    docs = data.get("documentos", [])
    for i, doc in enumerate(docs):
        path = doc.get("caminho", f"documentos[{i}]")
        if path in seen: errors.append(f"{path}: caminho duplicado")
        seen.add(path)
        for field in REQUIRED:
            value = doc.get(field)
            if not value or (isinstance(value, list) and not any(str(x).strip() for x in value)):
                errors.append(f"{path}: falta metadado {field}")
        if doc.get("tamanho_estimado") not in {"P","M","G"}:
            errors.append(f"{path}: tamanho_estimado deve ser P, M ou G")
        for field in ("caminho","exemplo_canonico"):
            if not (ROOT / str(doc.get(field,""))).exists():
                errors.append(f"{path}: {field} inexistente: {doc.get(field)}")
    if not docs: errors.append("roteamento sem documentos")
    for intent in data.get("intencoes", []):
        expected = intent.get("esperado")
        found = buscar(intent.get("consulta",""), docs)
        if expected not in found:
            errors.append(f"intenção fora do top 3: {intent.get('consulta')} (esperado {expected}; encontrados {found})")
    return errors

def main():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    errors = validar(data)
    if errors: raise SystemExit("\\n".join(errors))
    print(f"INDEX roteável ok: {len(data['documentos'])} documentos; {len(data.get('intencoes',[]))} intenções no top 3")

if __name__ == "__main__": main()
