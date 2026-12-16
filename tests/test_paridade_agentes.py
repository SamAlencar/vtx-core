"""VTX-299: paridade funcional dos agentes entre runtimes (Cursor x Copilot).

Matriz por papel entre a fonte canônica ``agents/*.md`` e os adaptadores
Cursor (``.cursor/rules/papeis/``) e Copilot (``.github/agents/`` +
``.github/instructions/papel-*.instructions.md``), comparando
responsabilidades, limites A0-A3, entradas/saídas e critérios de conclusão
sem exigir igualdade textual: o adaptador é superfície curta que aponta para
a fonte canônica e repete só o requisito essencial do papel.

Quando um adaptador omite requisito essencial, a falha nomeia adaptador,
papel e requisito. Diferenças específicas de runtime ficam documentadas na
matriz de ``knowledge/templates/vscode/README.md`` (seção VTX-299) e são
assertadas aqui para não virarem divergência silenciosa.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
README = RAIZ / "knowledge" / "templates" / "vscode" / "README.md"

# papel -> requisitos essenciais: marcadores (minúsculos) que a fonte
# canônica e cada adaptador precisam carregar, por dimensão do aceite.
# Entradas/saídas e conclusão detalhadas vivem na fonte canônica; o
# adaptador carrega a saída/conclusão resumida e o ponteiro para a fonte.
MATRIZ = {
    "orquestrador": {
        "canonico": ["responsabilidades", "entradas", "saídas", "definition of done"],
        "responsabilidade": ["fatiamento"],
        "limite": ["não implementa feature", "sem merge de código", "sem deploy"],
        "saida_conclusao": ["backlog", "handoff"],
        "cursor_regra": "planejamento",
        "ferramentas": {"read", "search", "edit"},
    },
    "produto": {
        "canonico": ["responsabilidades", "entradas", "saídas", "definition of done"],
        "responsabilidade": ["prd"],
        "limite": ["não inventa requisito"],
        "saida_conclusao": ["aceite testável"],
        "cursor_regra": "planejamento",
        "ferramentas": {"read", "search", "edit"},
    },
    "arquiteto": {
        "canonico": ["responsabilidades", "entradas", "saídas", "definition of done"],
        "responsabilidade": ["arquitetura", "adr"],
        "limite": ["a1", "a2"],
        "saida_conclusao": ["adr"],
        "cursor_regra": "planejamento",
        "ferramentas": {"read", "search", "edit"},
    },
    "dev-backend": {
        "canonico": ["responsabilidades", "entradas", "saídas", "definition of done"],
        "responsabilidade": ["api"],
        "limite": ["não aprova o próprio pr"],
        "saida_conclusao": ["ci verde"],
        "cursor_regra": "execucao",
        "ferramentas": {"read", "search", "edit", "execute"},
    },
    "dev-frontend-mobile": {
        "canonico": ["responsabilidades", "entradas", "saídas", "definition of done"],
        "responsabilidade": ["interface"],
        "limite": ["não aprova o próprio pr"],
        "saida_conclusao": ["ci verde"],
        "cursor_regra": "execucao",
        "ferramentas": {"read", "search", "edit", "execute"},
    },
    "qa": {
        "canonico": ["responsabilidades", "entradas", "saídas", "definition of done"],
        "responsabilidade": ["plano de testes"],
        "limite": ["não implementa feature", "não faz deploy"],
        "saida_conclusao": ["aprova ou reprova"],
        "cursor_regra": "execucao",
        "ferramentas": {"read", "search", "execute"},
    },
    "revisor": {
        "canonico": ["responsabilidades", "entradas", "saídas", "definition of done"],
        "responsabilidade": ["revisa pr"],
        "limite": ["não escreve código", "não aprova o próprio"],
        "saida_conclusao": ["veredito", "head exata"],
        "cursor_regra": "execucao",
        "ferramentas": {"read", "search"},
    },
    "devops-sre": {
        "canonico": ["responsabilidades", "entradas", "saídas", "definition of done"],
        "responsabilidade": ["runbook", "rollback"],
        "limite": ["a2", "segredo"],
        "saida_conclusao": ["rollback testado"],
        "cursor_regra": "execucao",
        "ferramentas": {"read", "search", "edit", "execute"},
    },
}

# Requisitos comuns a todo adaptador Copilot (governança e fluxo por ponteiro,
# A2/A3 explícitos; A0/A1 definidos na fonte apontada, sem repetição).
COMUM_COPILOT = [
    "agents/{papel}.md",
    "agents.md",
    "fluxo-entre-agentes.md",
    "governanca-e-aprovacoes.md",
    "quem produz não aprova",
    "a2 para",
    "a3 nunca",
    "head exata",
]
# Requisitos comuns às regras de papel do Cursor e às instruções espelho.
COMUM_REGRA = [
    "agents/<papel>.md",
    "fluxo-entre-agentes.md",
    "governanca-e-aprovacoes.md",
    "quem produz não aprova",
    "a2",
]


def omissoes(adaptador: str, papel: str, texto: str, requisitos: list[str]) -> list[str]:
    """Nomeia cada requisito essencial ausente: adaptador/papel/requisito."""
    baixo = texto.lower()
    return [
        f"{adaptador}/{papel}: omite requisito essencial {req!r}"
        for req in requisitos
        if req not in baixo
    ]


def _ler(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8")


class TestParidadeAgentes(unittest.TestCase):
    def test_cobertura_papeis_canonico_e_adaptadores(self):
        canonico = {p.stem for p in (RAIZ / "agents").glob("*.md")} - {"README"}
        self.assertEqual(
            canonico,
            set(MATRIZ) | {"especialistas"},
            f"papel canônico fora da matriz VTX-299: {sorted(canonico)}",
        )
        copilot = {
            p.name.removesuffix(".agent.md")
            for p in (RAIZ / ".github" / "agents").glob("*.agent.md")
        }
        self.assertEqual(
            copilot,
            set(MATRIZ),
            "adaptador Copilot sem papel na matriz ou papel sem adaptador: "
            f"{sorted(copilot ^ set(MATRIZ))}",
        )
        regras_cursor = _ler(RAIZ / ".cursor" / "rules" / "papeis" / "planejamento.mdc")
        regras_cursor += _ler(RAIZ / ".cursor" / "rules" / "papeis" / "execucao.mdc")
        for papel in MATRIZ:
            with self.subTest(papel=papel):
                self.assertIn(
                    f"agents/{papel}.md",
                    regras_cursor,
                    f"cursor/{papel}: nenhuma regra de papel cobre o papel",
                )

    def test_fonte_canonica_completa_por_papel(self):
        falhas: list[str] = []
        for papel, req in MATRIZ.items():
            texto = _ler(RAIZ / "agents" / f"{papel}.md")
            falhas += omissoes("canonico", papel, texto, req["canonico"])
            falhas += omissoes("canonico", papel, texto, ["limites"])
        self.assertEqual(falhas, [], "\n".join(falhas))

    def test_adaptador_copilot_sem_omissao_essencial(self):
        falhas: list[str] = []
        for papel, req in MATRIZ.items():
            texto = _ler(RAIZ / ".github" / "agents" / f"{papel}.agent.md")
            requisitos = (
                req["responsabilidade"]
                + req["limite"]
                + req["saida_conclusao"]
                + [c.format(papel=papel) for c in COMUM_COPILOT]
            )
            falhas += omissoes("copilot", papel, texto, requisitos)
            m = re.search(r"^tools: \[(.+)\]$", texto, re.MULTILINE)
            self.assertIsNotNone(m, f"copilot/{papel}: sem tools declaradas")
            declaradas = {t.strip().strip('"') for t in m.group(1).split(",")}
            self.assertEqual(
                declaradas,
                req["ferramentas"],
                f"copilot/{papel}: ferramentas fora do mínimo do papel",
            )
        self.assertEqual(falhas, [], "\n".join(falhas))

    def test_adaptador_cursor_sem_omissao_essencial(self):
        falhas: list[str] = []
        for regra in ("planejamento", "execucao"):
            texto = _ler(RAIZ / ".cursor" / "rules" / "papeis" / f"{regra}.mdc")
            espelho = _ler(
                RAIZ / ".github" / "instructions" / f"papel-{regra}.instructions.md"
            )
            falhas += omissoes(f"cursor-{regra}", "comum", texto, COMUM_REGRA)
            falhas += omissoes(f"copilot-papel-{regra}", "comum", espelho, COMUM_REGRA)
            for papel, req in MATRIZ.items():
                if req["cursor_regra"] != regra:
                    continue
                requisitos = req["responsabilidade"] + req["limite"] + req["saida_conclusao"]
                falhas += omissoes(f"cursor-{regra}", papel, texto, requisitos)
                falhas += omissoes(f"copilot-papel-{regra}", papel, espelho, requisitos)
        self.assertEqual(falhas, [], "\n".join(falhas))

    def test_limites_a0_a3_definidos_e_apontados(self):
        governanca = _ler(RAIZ / "knowledge" / "processos" / "governanca-e-aprovacoes.md")
        for nivel in ("| A0 |", "| A1 |", "| A2 |", "| A3 |"):
            self.assertIn(nivel, governanca, f"governança sem nível {nivel}")
        # A1 explícito onde o papel decide e registra (arquiteto/planejamento);
        # A0/A1 dos demais papéis valem pelo ponteiro à governança (matriz).
        planejamento = _ler(RAIZ / ".cursor" / "rules" / "papeis" / "planejamento.mdc")
        self.assertIn("A1", planejamento)
        readme = _ler(README)
        for nivel in ("A0", "A1", "A2", "A3"):
            self.assertIn(nivel, readme, f"matriz VTX-299 sem nível {nivel}")

    def test_especialistas_diferenca_documentada(self):
        # Sem agente Copilot próprio por desenho (sob demanda); Cursor cobre
        # pela regra de execução; motivo registrado na matriz do README.
        self.assertFalse((RAIZ / ".github" / "agents" / "especialistas.agent.md").exists())
        execucao = _ler(RAIZ / ".cursor" / "rules" / "papeis" / "execucao.mdc")
        self.assertIn("agents/especialistas.md", execucao)
        readme = _ler(README)
        self.assertIn("especialistas", readme)
        self.assertIn("sob demanda", readme)

    def test_matriz_e_diferencas_documentadas_no_readme(self):
        readme = _ler(README)
        self.assertIn("VTX-299", readme)
        for papel in list(MATRIZ) + ["especialistas"]:
            self.assertIn(f"`{papel}`", readme, f"matriz VTX-299 sem papel {papel}")
        for diferenca in (
            "ferramentas mínimas",
            "sem restrição de ferramentas",
            "VTX-279",
        ):
            self.assertIn(diferenca, readme, f"diferença não documentada: {diferenca}")

    def test_omissao_sintetica_nomeia_adaptador_e_papel(self):
        # Controle negativo: remover requisito essencial nomeia quem omitiu.
        texto = _ler(RAIZ / ".github" / "agents" / "qa.agent.md")
        mutilado = texto.replace("Não implementa feature", "Implementa")
        falhas = omissoes("copilot", "qa", mutilado, MATRIZ["qa"]["limite"])
        self.assertEqual(
            falhas,
            ["copilot/qa: omite requisito essencial 'não implementa feature'"],
        )
        self.assertEqual(omissoes("copilot", "qa", texto, MATRIZ["qa"]["limite"]), [])


if __name__ == "__main__":
    unittest.main()
