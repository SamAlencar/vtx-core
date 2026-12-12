"""VTX-239: prompt files invocáveis, com entradas, parada A2 e sem autorizar merge."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PROMPTS = RAIZ / ".github" / "prompts"
ESPERADOS = {
    "executar-tarefa",
    "revisar-pr",
    "registrar-diario",
    "auditar-repositorio",
    "buscar-repositorio",
}
LIMITE_LINHAS = 40


class TestVscodePrompts(unittest.TestCase):
    def test_conjunto_exato(self):
        nomes = {p.name.removesuffix(".prompt.md") for p in PROMPTS.glob("*.prompt.md")}
        self.assertEqual(nomes, ESPERADOS)

    def test_frontmatter_e_contrato(self):
        for nome in sorted(ESPERADOS):
            with self.subTest(prompt=nome):
                texto = (PROMPTS / f"{nome}.prompt.md").read_text(encoding="utf-8")
                self.assertTrue(texto.startswith("---\n"), nome)
                self.assertIn(f'name: "{nome}"', texto)
                self.assertRegex(texto, re.compile(r'^description: ".+"$', re.MULTILINE))
                self.assertRegex(texto, re.compile(r'^agent: "agent"$', re.MULTILINE))
                self.assertLessEqual(len(texto.splitlines()), LIMITE_LINHAS, nome)
                self.assertIn("Entradas:", texto, nome)
                self.assertIn("A2", texto, nome)
                self.assertIn("não autoriza merge", texto, nome)

    def test_ponteiros_para_processos(self):
        ponteiros = {
            "executar-tarefa": "knowledge/processos/fluxo-entre-agentes.md",
            "revisar-pr": "knowledge/processos/porta-para-producao.md",
            "registrar-diario": "backlog/SCHEMA.md",
            "auditar-repositorio": "AGENTS.md",
            "buscar-repositorio": "knowledge/processos/busca-de-repositorios.md",
        }
        for nome, caminho in ponteiros.items():
            texto = (PROMPTS / f"{nome}.prompt.md").read_text(encoding="utf-8")
            self.assertIn(caminho, texto, nome)
            self.assertTrue((RAIZ / caminho).is_file(), caminho)


if __name__ == "__main__":
    unittest.main()
