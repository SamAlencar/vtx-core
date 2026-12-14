"""Consulta o status declarativo das conexões, sem executar integrações.

O verificador lê somente os manifestos locais e o catálogo F12. Não resolve
segredo_ref, não acessa variáveis de ambiente, não faz chamadas de rede e não
altera arquivos. "ativa" é apenas o valor declarado no manifesto; não indica
saúde, autenticação ou disponibilidade do serviço remoto.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
MANIFESTOS = (
    ROOT / "projects/vtx-core/conexoes.yaml",
    ROOT / "projects/plataforma-projetos/conexoes.yaml",
)

sys.path.insert(0, str(ROOT / "scripts"))
from validar_conexoes import carregar_ferramentas, validar_manifesto  # noqa: E402

STATUS = ("planejada", "ativa", "desativada")


def resumir_manifesto(manifesto: dict[str, Any]) -> list[str]:
    """Retorna linhas seguras com metadados declarativos, sem segredo_ref."""
    conexoes = manifesto["conexoes"]
    projeto = manifesto["projeto_id"]
    if not conexoes:
        return [f"{projeto}: nenhuma conexão declarada."]
    linhas = [
        f"{projeto}: {item['id']} | {item['tipo']} | "
        f"{item['ambiente']} | status declarado: {item['status']}"
        for item in sorted(conexoes, key=lambda item: item["id"])
    ]
    contagem = {status: sum(item["status"] == status for item in conexoes) for status in STATUS}
    linhas.append(
        f"{projeto}: total={len(conexoes)}; "
        + "; ".join(f"{status}={contagem[status]}" for status in STATUS)
    )
    return linhas


def verificar_arquivo(caminho: Path, ferramentas: set[str]) -> tuple[bool, list[str]]:
    """Valida e resume um manifesto; falhas não ecoam conteúdo potencialmente sensível."""
    try:
        manifesto = yaml.safe_load(caminho.read_text(encoding="utf-8"))
        erros = validar_manifesto(
            manifesto,
            ferramentas,
            projeto_esperado=caminho.parent.name,
        )
    except (OSError, yaml.YAMLError, TypeError, KeyError):
        return False, [f"{caminho.relative_to(ROOT)}: leitura ou estrutura inválida."]
    if erros:
        return False, [f"{caminho.relative_to(ROOT)}: manifesto inválido ({len(erros)} erro(s)); detalhes omitidos."]
    return True, resumir_manifesto(manifesto)


def main() -> int:
    ferramentas = carregar_ferramentas()
    falhas = 0
    print("Status declarativo das conexões (somente leitura).")
    print("Não verifica conectividade, autenticação ou saúde de serviços.")
    for caminho in MANIFESTOS:
        valido, linhas = verificar_arquivo(caminho, ferramentas)
        print("\n".join(linhas))
        falhas += not valido
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
