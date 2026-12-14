"""VTX-267: valida as evidências locais das simulações search-first."""

import json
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
            "rejeitar o candidato",
            "nenhum repositório externo foi clonado, instalado ou executado",
        ):
            self.assertIn(trecho.lower(), texto.lower())
        self.assertEqual(texto.count("## "), 4)

    def test_fontes_locais_citadas_existam_e_sejam_coerentes(self):
        caminhos = (
            "templates/api/package.json",
            "templates/api/src/contrato/schemas.ts",
            "knowledge/tecnologia/design-de-apis.md",
            ".cursor/skills/diagramas/SKILL.md",
            ".cursor/skills/diagramas/LICENSE",
            ".cursor/skills/diagramas/NOTICE.md",
            "templates/web-next",
            "knowledge/tecnologia/frontend-web.md",
            "knowledge/ferramentas/recursos.yaml",
        )
        for caminho in caminhos:
            with self.subTest(caminho=caminho):
                self.assertTrue((ROOT / caminho).exists(), caminho)

        package = json.loads(
            (ROOT / "templates/api/package.json").read_text(encoding="utf-8")
        )
        self.assertIn("zod", package["dependencies"])
        self.assertIn("zod-openapi", package["dependencies"])
        skill = (ROOT / ".cursor/skills/diagramas/SKILL.md").read_text(
            encoding="utf-8"
        )
        license_text = (ROOT / ".cursor/skills/diagramas/LICENSE").read_text(
            encoding="utf-8"
        )
        notice = (ROOT / ".cursor/skills/diagramas/NOTICE.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("7a12007", skill)
        self.assertIn("MIT License", license_text)
        self.assertIn("7a12007", notice)

        recursos = (ROOT / "knowledge/ferramentas/recursos.yaml").read_text(
            encoding="utf-8"
        )
        inicio = recursos.index("- id: vercel-agent-skills")
        registro = recursos[inicio : recursos.find("\n  - id:", inicio + 1)]
        self.assertIn("não declarada", registro)
        self.assertIn("não copiar", registro.lower())

    def test_protocolo_e_prompt_apontam_para_a_evidencia(self):
        protocolo = PROTOCOLO.read_text(encoding="utf-8")
        prompt = PROMPT.read_text(encoding="utf-8")
        self.assertIn("vtx-267-simulacoes-search-first.md", protocolo)
        self.assertIn("knowledge/processos/busca-de-repositorios.md", prompt)
        self.assertIn("A2", protocolo)
        self.assertIn("A2", prompt)
        self.assertIn("vtx-267-simulacoes-search-first.md", prompt)


if __name__ == "__main__":
    unittest.main()
