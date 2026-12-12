"""VTX-240: skills portadas como invólucro e agentes com ferramentas mínimas."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SKILLS = {
    "brainstorming",
    "diagramas",
    "ifc-python",
    "ifc-web",
    "verification-before-completion",
    "writing-plans",
}
AGENTES = {
    "orquestrador": {"read", "search", "edit"},
    "revisor": {"read", "search"},
    "produto": {"read", "search", "edit"},
    "arquiteto": {"read", "search", "edit"},
    "dev-backend": {"read", "search", "edit", "execute"},
    "dev-frontend-mobile": {"read", "search", "edit", "execute"},
    "qa": {"read", "search", "execute"},
    "devops-sre": {"read", "search", "edit", "execute"},
}
LIMITE_LINHAS = 30


class TestVscodeSkillsAgentes(unittest.TestCase):
    def test_skills_conjunto_e_involucro(self):
        nomes = {p.parent.name for p in (RAIZ / ".github" / "skills").glob("*/SKILL.md")}
        self.assertEqual(nomes, SKILLS)
        for nome in sorted(SKILLS):
            with self.subTest(skill=nome):
                texto = (RAIZ / ".github" / "skills" / nome / "SKILL.md").read_text(
                    encoding="utf-8"
                )
                self.assertIn(f'name: "{nome}"', texto)
                self.assertRegex(texto, re.compile(r'^description: ".+"$', re.MULTILINE))
                fonte = f".cursor/skills/{nome}/SKILL.md"
                self.assertIn(fonte, texto)
                self.assertTrue((RAIZ / fonte).is_file(), fonte)
                self.assertLessEqual(len(texto.splitlines()), LIMITE_LINHAS, nome)

    def test_agentes_ferramentas_minimas(self):
        nomes = {
            p.name.removesuffix(".agent.md")
            for p in (RAIZ / ".github" / "agents").glob("*.agent.md")
        }
        self.assertEqual(nomes, set(AGENTES))
        for nome, ferramentas in AGENTES.items():
            with self.subTest(agente=nome):
                texto = (RAIZ / ".github" / "agents" / f"{nome}.agent.md").read_text(
                    encoding="utf-8"
                )
                self.assertIn(f'name: "{nome}"', texto)
                m = re.search(r"^tools: \[(.+)\]$", texto, re.MULTILINE)
                self.assertIsNotNone(m, nome)
                declaradas = {t.strip().strip('"') for t in m.group(1).split(",")}
                self.assertEqual(declaradas, ferramentas, nome)
                self.assertIn("quem produz não aprova", texto, nome)
                self.assertLessEqual(len(texto.splitlines()), LIMITE_LINHAS, nome)

    def test_mapa_registra_portado_e_fora(self):
        mapa = (RAIZ / "knowledge" / "templates" / "vscode" / "README.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Portado na VTX-240", mapa)
        for nome in SKILLS | set(AGENTES):
            self.assertIn(f"`{nome}`", mapa, nome)


if __name__ == "__main__":
    unittest.main()
