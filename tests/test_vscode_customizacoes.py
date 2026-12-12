"""VTX-243: paridade Cursor x Copilot guardada no CI (job unittest existente).

Falha nomeando o arquivo quando: regra nova no Cursor sem equivalente no
VS Code (ou o contrário), applyTo divergente do glob, frontmatter inválido,
JSON quebrado ou segredo versionado.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REGRAS = {
    "assuntos/testes-api": "testes-api",
    "assuntos/frontend-seguranca": "frontend-seguranca",
    "stacks/comum": "stack-comum",
    "stacks/typescript": "stack-typescript",
    "stacks/react": "stack-react",
    "stacks/react-native": "stack-react-native",
    "stacks/python": "stack-python",
    "papeis/planejamento": "papel-planejamento",
    "papeis/execucao": "papel-execucao",
}
SEGREDO = re.compile(r"(ghp_|github_pat_|sk-[A-Za-z0-9]|AKIA|-----BEGIN)")


def _campo(texto: str, nome: str) -> str:
    m = re.search(rf'^{nome}:\s*"?([^"\n]+)"?\s*$', texto, re.MULTILINE)
    return m.group(1) if m else ""


class TestVscodeCustomizacoes(unittest.TestCase):
    def test_cobertura_regras(self):
        cursor = {
            f"{p.parent.name}/{p.stem}"
            for pasta in ("assuntos", "stacks", "papeis")
            for p in (RAIZ / ".cursor" / "rules" / pasta).glob("*.mdc")
        }
        self.assertEqual(
            cursor,
            set(REGRAS),
            f"regra Cursor sem mapa de paridade: {sorted(cursor ^ set(REGRAS))}",
        )
        copilot = {
            p.name.removesuffix(".instructions.md")
            for p in (RAIZ / ".github" / "instructions").glob("*.instructions.md")
        }
        self.assertEqual(
            copilot,
            set(REGRAS.values()),
            f"instrução Copilot sem equivalente Cursor: {sorted(copilot ^ set(REGRAS.values()))}",
        )
        cliente = {
            p.name.removesuffix(".instructions.md")
            for p in (RAIZ / "templates/projeto/.github/instructions").glob(
                "*.instructions.md"
            )
        }
        self.assertEqual(cliente, copilot, "cliente divergente da raiz nas instruções")

    def test_apply_to_igual_glob_raiz_e_cliente(self):
        for regra, instrucao in REGRAS.items():
            with self.subTest(instrucao=instrucao):
                glob_raiz = _campo(
                    (RAIZ / ".cursor" / "rules" / f"{regra}.mdc").read_text(
                        encoding="utf-8"
                    ),
                    "globs",
                )
                apply_raiz = _campo(
                    (
                        RAIZ / ".github" / "instructions" / f"{instrucao}.instructions.md"
                    ).read_text(encoding="utf-8"),
                    "applyTo",
                )
                self.assertTrue(glob_raiz, f"{regra}.mdc: sem globs")
                self.assertTrue(apply_raiz, f"{instrucao}.instructions.md: sem applyTo")
                self.assertEqual(
                    apply_raiz, glob_raiz, f"{instrucao}.instructions.md: applyTo != globs"
                )
                glob_cliente = _campo(
                    (
                        RAIZ
                        / "templates/projeto/.cursor/rules"
                        / f"{regra}.mdc"
                    ).read_text(encoding="utf-8"),
                    "globs",
                )
                apply_cliente = _campo(
                    (
                        RAIZ
                        / "templates/projeto/.github/instructions"
                        / f"{instrucao}.instructions.md"
                    ).read_text(encoding="utf-8"),
                    "applyTo",
                )
                self.assertTrue(glob_cliente, f"cliente {regra}.mdc: sem globs")
                self.assertTrue(apply_cliente, f"cliente {instrucao}: sem applyTo")
                self.assertEqual(
                    apply_cliente,
                    glob_cliente,
                    f"cliente {instrucao}.instructions.md: applyTo != globs",
                )

    def test_frontmatter_skills_prompts_agentes(self):
        for base in (RAIZ / ".github", RAIZ / "templates/projeto/.github"):
            self.assertTrue(list((base / "skills").glob("*/SKILL.md")), str(base))
            self.assertTrue(list((base / "prompts").glob("*.prompt.md")), str(base))
            self.assertTrue(list((base / "agents").glob("*.agent.md")), str(base))
            for skill in (base / "skills").glob("*/SKILL.md"):
                texto = skill.read_text(encoding="utf-8")
                self.assertEqual(_campo(texto, "name"), skill.parent.name, str(skill))
                self.assertTrue(_campo(texto, "description"), str(skill))
            for prompt in (base / "prompts").glob("*.prompt.md"):
                texto = prompt.read_text(encoding="utf-8")
                self.assertTrue(_campo(texto, "description"), str(prompt))
            for agente in (base / "agents").glob("*.agent.md"):
                texto = agente.read_text(encoding="utf-8")
                self.assertTrue(_campo(texto, "description"), str(agente))
                self.assertIn("tools:", texto, str(agente))

    def test_json_valido_e_sem_segredo(self):
        for caminho in (
            RAIZ / ".github/hooks/guardrails.json",
            RAIZ / ".vscode/mcp.json",
            RAIZ / "templates/projeto/.github/hooks/guardrails.json",
            RAIZ / "templates/projeto/.vscode/mcp.json",
        ):
            texto = caminho.read_text(encoding="utf-8")
            json.loads(texto)
            self.assertIsNone(SEGREDO.search(texto), str(caminho))

    def test_global_existe_nos_dois_lados(self):
        self.assertTrue((RAIZ / ".github/copilot-instructions.md").is_file())
        self.assertTrue(
            (RAIZ / "templates/projeto/.github/copilot-instructions.md").is_file()
        )
        # Nome errado já entrou uma vez (VTX-238): o Copilot não carrega
        # muse-instructions.md, só copilot-instructions.md.
        self.assertFalse((RAIZ / ".github/muse-instructions.md").exists())


if __name__ == "__main__":
    unittest.main()
