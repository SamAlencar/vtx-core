"""Monta um pacote mínimo e determinístico de contexto por tarefa.

Uso: python scripts/pacote_contexto.py VTX-264
Somente leitura. O pacote contém apenas metadados controlados do backlog,
referências existentes e comandos de verificação explícitos.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

DOCS_POR_AREA = {
    "Processo": [
        "knowledge/processos/fluxo-entre-agentes.md",
        "knowledge/processos/capacidade-e-escalacao.md",
    ],
    "Automação": [
        "knowledge/processos/pacote-de-contexto.md",
        "knowledge/INDEX.md",
        "backlog/SCHEMA.md",
    ],
    "Base de Conhecimento": [
        "knowledge/INDEX.md",
    ],
    "Segurança": [
        "knowledge/seguranca/desenvolvimento-seguro.md",
    ],
    "Templates": [
        "knowledge/templates/projeto.md",
    ],
}
EXEMPLOS_POR_AREA = {
    "Processo": "knowledge/processos/cartao-de-partida.md",
    "Automação": "scripts/validar_backlog.py",
    "Base de Conhecimento": "knowledge/INDEX.md",
    "Segurança": "knowledge/seguranca/desenvolvimento-seguro.md",
    "Templates": "knowledge/templates/projeto.md",
}
RECURSOS_POR_AREA = {
    "Processo": [
        "knowledge/processos/capacidade-e-escalacao.md",
        "scripts/proxima_tarefa.py",
    ],
    "Automação": [
        "scripts/proxima_tarefa.py",
        "scripts/validar_backlog.py",
    ],
    "Base de Conhecimento": [
        "knowledge/INDEX.md",
        "scripts/verificar_links.py",
    ],
    "Segurança": [
        "knowledge/seguranca/desenvolvimento-seguro.md",
        "scripts/verificar_links.py",
    ],
    "Templates": [
        "knowledge/templates/projeto.md",
        "scripts/verificar_links.py",
    ],
}
BASE = [
    "AGENTS.md",
    "knowledge/processos/cartao-de-partida.md",
    "backlog/SCHEMA.md",
]
LIMITE_BYTES = 2000


def _nota(tarefa, campo):
    """Extrai um único campo estruturado das notas, sem expor o texto livre."""
    notas = str(tarefa.get("notas", "") or "")
    padrao = rf"(?:^|\s){re.escape(campo)}:\s*(.*?)(?=\s+(?:Aceite|Verificação):|$)"
    m = re.search(padrao, notas, re.IGNORECASE | re.DOTALL)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def _aceite(tarefa):
    aceite = _nota(tarefa, "Aceite")
    if not aceite:
        raise SystemExit(f"{tarefa['id']}: sem aceite explícito nas notas; pacote recusado")
    return aceite


def _verificacao(tarefa):
    verificacao = _nota(tarefa, "Verificação")
    if not verificacao:
        raise SystemExit(
            f"{tarefa['id']}: sem comando de verificação explícito nas notas; pacote recusado"
        )
    return verificacao


def _caminhos_unicos(caminhos):
    return list(dict.fromkeys(caminhos))


def pacote(tarefa_id, tarefas, responsavel=None):
    por_id = {t["id"]: t for t in tarefas}
    if tarefa_id not in por_id:
        raise SystemExit(f"tarefa não encontrada: {tarefa_id}")
    tarefa = por_id[tarefa_id]

    papel = responsavel or tarefa.get("responsavel")
    if not papel:
        raise SystemExit(f"{tarefa_id}: sem papel no diário; pacote recusado")
    papel = str(papel).removeprefix("agente-")
    arquivo_papel = f"agents/{papel}.md"
    if not (RAIZ / arquivo_papel).is_file():
        raise SystemExit(f"{tarefa_id}: papel sem arquivo {arquivo_papel}; pacote recusado")

    entregavel = str(tarefa.get("entregavel") or "").strip()
    if not entregavel:
        raise SystemExit(f"{tarefa_id}: sem entregável; pacote recusado")

    aceite = _aceite(tarefa)
    verificacao = _verificacao(tarefa)
    area = tarefa.get("area", "")
    exemplo = EXEMPLOS_POR_AREA.get(area)
    recursos = RECURSOS_POR_AREA.get(area, [])
    if not exemplo:
        raise SystemExit(f"{tarefa_id}: sem exemplo canônico para a área {area!r}")
    if not recursos:
        raise SystemExit(f"{tarefa_id}: sem recursos adotados para a área {area!r}")

    docs = _caminhos_unicos([
        *BASE,
        arquivo_papel,
        *DOCS_POR_AREA.get(area, []),
        exemplo,
        *recursos,
    ])
    for caminho in docs:
        if not (RAIZ / caminho).is_file():
            raise SystemExit(f"{tarefa_id}: referência inexistente no pacote: {caminho}")

    dependencias = tarefa.get("depende_de", []) or []
    ausentes = [dep for dep in dependencias if dep not in por_id]
    if ausentes:
        raise SystemExit(f"{tarefa_id}: dependências ausentes no backlog: {', '.join(ausentes)}")
    deps = ", ".join(
        f"{dep} ({por_id[dep].get('status', '?')})" for dep in dependencias
    ) or "nenhuma"

    linhas = [
        f"# Contexto: {tarefa['id']} — {tarefa.get('titulo', '')}",
        f"Papel: {papel} (leia {arquivo_papel})",
        f"Entregável: {entregavel}",
        f"Aceite: {aceite}",
        f"Dependências: {deps}",
        "Regras: AGENTS.md; cartão de partida; governança A0-A3; SOP entre agentes.",
        f"Exemplo parecido: {exemplo}",
        "Recursos adotados: " + ", ".join(recursos),
        f"Verificação: {verificacao}",
        "Riscos A2: produção, gasto, comunicação externa, dado pessoal, credencial ou permissão nova exigem parar e pedir aprovação.",
        "Leia nesta ordem:",
        *[f"- {caminho}" for caminho in docs],
        f"Orçamento: máximo de {LIMITE_BYTES} bytes UTF-8 (teto conservador de tokens).",
    ]
    saida = "\n".join(linhas)
    tamanho = len(saida.encode("utf-8"))
    if tamanho > LIMITE_BYTES:
        raise SystemExit(
            f"{tarefa_id}: pacote excede {LIMITE_BYTES} bytes UTF-8 ({tamanho}); reduza ou decomponha"
        )
    return saida


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    from backlog_lib import carregar

    projeto, dias = carregar(RAIZ / "backlog")
    responsavel = None
    for dia in dias:
        for entrada in dia.get("tarefas", []):
            if entrada.get("id") == argv[1] and entrada.get("responsavel"):
                responsavel = entrada["responsavel"]
    print(pacote(argv[1], projeto["tarefas"], responsavel))


if __name__ == "__main__":
    main(sys.argv)
