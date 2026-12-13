"""VTX-267: valida evidências locais das simulações search-first."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = ROOT / "docs/auditorias/vtx-267-simulacoes-search-first.md"
PROTOCOLO = ROOT / "knowledge/processos/busca-de-repositorios.md"
PROMPT = ROOT / ".github/prompts/buscar-repositorio.prompt.md"


class TestBuscaRepositorios(unittest.TestCase):
    def test_tres_simulacoes_tem_decisao_e_evidencia(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for trecho in (
            "## 1. Biblioteca comum",
            "templates/api/package.json",
            "zod-openapi",
            "## 2. Skill ou MCP",
            ".cursor/skills/diagramas/SKILL.md",
            "7a12007",
            "## 3. Candidato sem licença",
            "vercel-agent-skills",
            "não adotar",
            "nenhum repositório externo foi clonado, instalado ou executado",
        ):
            self.assertIn(trecho.lower(), texto.lower())
        self.assertEqual(texto.count("## "), 4)

    def test_protocolo_e_prompt_apontam_para_a_evidencia(self):
        protocolo = PROTOCOLO.read_text(encoding="utf-8")
        prompt = PROMPT.read_text(encoding="utf-8")
        self.assertIn("vtx-267-simulacoes-search-first.md", protocolo)
        self.assertIn("knowledge/processos/busca-de-repositorios.md", prompt)
        self.assertIn("A2", protocolo)
        self.assertIn("A2", prompt)


if __name__ == "__main__":
    unittest.main()
