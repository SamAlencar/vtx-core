"""VTX-237: mapa Cursor x Copilot existe, cita caminhos reais e a F9 cobre os dois editores."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MAPA = RAIZ / "knowledge" / "templates" / "vscode" / "README.md"
INDEX = RAIZ / "knowledge" / "INDEX.md"
MESTRE = RAIZ / "backlog" / "projeto.yaml"

# Caminhos que já existem e o mapa precisa citar; os de .github/ e .vscode/
# são alvo das VTX-238 a VTX-242 e ainda não existem nesta tarefa.
EXISTENTES = (
    "AGENTS.md",
    ".cursor/rules/assuntos/",
    ".cursor/rules/stacks/",
    ".cursor/rules/papeis/",
    ".cursor/skills/",
    "agents/<papel>.md",
)
ALVOS = (
    ".github/copilot-instructions.md",
    ".github/instructions/",
    ".github/prompts/",
    ".github/skills/",
    ".github/agents/",
    ".github/hooks/",
    ".vscode/mcp.json",
)


class TestVscodeMapa(unittest.TestCase):
    def test_mapa_existe_e_cobre_as_tarefas(self):
        texto = MAPA.read_text(encoding="utf-8")
        for alvo in ALVOS:
            self.assertIn(alvo, texto, alvo)
        for tarefa in (f"VTX-{n}" for n in range(237, 245)):
            self.assertIn(tarefa, texto, tarefa)
        self.assertIn("fonte única", texto.lower())

    def test_caminhos_existentes_citados(self):
        texto = MAPA.read_text(encoding="utf-8")
        for caminho in EXISTENTES:
            self.assertIn(caminho, texto, caminho)
            real = caminho.replace("<papel>", "orquestrador")
            self.assertTrue((RAIZ / real).exists(), real)

    def test_index_e_fase_f9(self):
        self.assertIn("templates/vscode/README.md", INDEX.read_text(encoding="utf-8"))
        mestre = MESTRE.read_text(encoding="utf-8")
        self.assertRegex(
            mestre,
            re.compile(r"- id: F9\n  nome: Integração com Cursor e VS Code e operação"),
        )


if __name__ == "__main__":
    unittest.main()
