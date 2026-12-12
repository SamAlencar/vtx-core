"""Valida backlog/decisoes.yaml: decisão A2 completa ou recusa."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CAMPOS = ["id", "pedido_em", "respondido_em", "evidencia", "decisao"]


def validar(decisoes):
    erros = []
    for d in decisoes:
        for campo in CAMPOS:
            if not d.get(campo):
                erros.append(f"{d.get('id','?')}: falta {campo}")
    return erros


def main():
    import yaml
    dados = yaml.safe_load((RAIZ / "backlog/decisoes.yaml").read_text())
    erros = validar(dados.get("decisoes", []))
    if erros:
        raise SystemExit("\n".join(erros))
    print("decisões ok")


if __name__ == "__main__":
    main()
