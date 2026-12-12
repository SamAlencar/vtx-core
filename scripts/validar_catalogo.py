"""Valida o catálogo coringa em knowledge/ferramentas/recursos.yaml.

Recurso adotado precisa de licença, uso permitido, riscos, responsável e
data de revisão. Uso: python scripts/validar_catalogo.py
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
OBRIGATORIOS = ["id", "nome", "link", "licenca", "status", "uso_agentes",
                "riscos", "responsavel", "revisado_em"]


def validar(recursos):
    erros = []
    vistos = set()
    for r in recursos:
        rid = r.get("id", "?")
        if rid in vistos:
            erros.append(f"{rid}: id duplicado")
        vistos.add(rid)
        for campo in OBRIGATORIOS:
            if not r.get(campo):
                erros.append(f"{rid}: falta {campo}")
        licenca = str(r.get("licenca", "")).lower()
        sem_licenca = any(s in licenca for s in
                          ["não declarada", "sem licença", "desconhecida", "source-available"])
        if r.get("status") == "adotado" and sem_licenca:
            erros.append(f"{rid}: adotado sem licença declarada")
    return erros


def main():
    import yaml
    dados = yaml.safe_load((RAIZ / "knowledge/ferramentas/recursos.yaml").read_text())
    erros = validar(dados["recursos"])
    if erros:
        raise SystemExit("\n".join(erros))
    print(f"catálogo ok: {len(dados['recursos'])} recursos")


if __name__ == "__main__":
    main()
