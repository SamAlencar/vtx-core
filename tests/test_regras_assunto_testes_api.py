"""VTX-057: regra por assunto (testes e APIs) com globs, curta e com caminhos válidos."""

from __future__ import annotations

import fnmatch
import re
import unittest
from pathlib import Path

try:
    from test_agents_md import caminhos_de
except ModuleNotFoundError:
    from tests.test_agents_md import caminhos_de

RAIZ = Path(__file__).resolve().parents[1]
REGRA = RAIZ / ".cursor" / "rules" / "assuntos" / "testes-api.mdc"
LIMITE_LINHAS = 40

# Arquivos reais do repositório que a regra precisa alcançar (conferido no teste).
DEVE_CASAR = [
    "tests/test_backlog.py",
    "templates/web-next/tests/unit/api-health.test.ts",
    "templates/web-next/app/api/exemplo/route.ts",
    "templates/api/src/http/app.ts",
    "templates/api/tests/contrato.test.ts",
]
NAO_DEVE_CASAR = [
    "knowledge/INDEX.md",
    "templates/web-next/app/page.tsx",
    "backlog/projeto.yaml",
]


def _globs(texto: str) -> list[str]:
    m = re.search(r"^globs:\s*\"?([^\"\n]+)\"?\s*$", texto, re.MULTILINE)
    return [g.strip() for g in m.group(1).split(",") if g.strip()] if m else []


def _casa(caminho: str, globs: list[str]) -> bool:
    for g in globs:
        if fnmatch.fnmatch(caminho, g) or (
            g.startswith("**/") and fnmatch.fnmatch(caminho, g[3:])
        ):
            return True
    return False


class TestRegraTestesApi(unittest.TestCase):
    def setUp(self):
        self.assertTrue(REGRA.is_file(), "regra ausente")
        self.texto = REGRA.read_text(encoding="utf-8")

    def test_frontmatter_opt_in(self):
        self.assertTrue(self.texto.startswith("---\n"))
        self.assertIn("alwaysApply: false", self.texto)
        self.assertNotIn("alwaysApply: true", self.texto)
        self.assertIn("VTX-057", self.texto)

    def test_globs_cobrem_testes_e_rotas(self):
        globs = _globs(self.texto)
        self.assertTrue(globs)
        for c in DEVE_CASAR:
            self.assertTrue(_casa(c, globs), c)
        for c in NAO_DEVE_CASAR:
            self.assertFalse(_casa(c, globs), c)

    def test_exemplos_positivos_existem(self):
        # fnmatch deixa * atravessar /: serve de fumaça, não reproduz o Cursor.
        for c in DEVE_CASAR:
            self.assertTrue((RAIZ / c).is_file(), c)

    def test_curta(self):
        self.assertLessEqual(len(self.texto.splitlines()), LIMITE_LINHAS)

    def test_caminhos_citados_existem(self):
        faltando = [c for c, p in caminhos_de(REGRA) if not p.exists()]
        self.assertEqual(faltando, [])

    def test_aponta_para_as_fontes(self):
        for f in (
            "knowledge/engenharia/testes-e-qualidade.md",
            "knowledge/tecnologia/design-de-apis.md",
            "knowledge/seguranca/desenvolvimento-seguro.md",
        ):
            self.assertIn(f, self.texto)


if __name__ == "__main__":
    unittest.main()
