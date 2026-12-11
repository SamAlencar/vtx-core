"""VTX-058: regra por assunto (frontend/mobile e segurança) com globs, curta e com caminhos válidos."""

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
REGRA = RAIZ / ".cursor" / "rules" / "assuntos" / "frontend-seguranca.mdc"
LIMITE_LINHAS = 40

DEVE_CASAR = [
    "templates/web-next/app/page.tsx",
    "templates/site/app/contato/page.tsx",
    "templates/web-next/app/globals.css",
    "templates/web-next/next.config.ts",
    "templates/web-next/lib/auth.ts",
    "templates/api/src/http/auth.ts",
    "templates/web-next/lib/env.ts",
    "templates/web-next/.env.example",
    "templates/web-next/supabase/migrations/20261204010000_jobs_agente.sql",
    "app.json",
    "eas.json",
]
NAO_DEVE_CASAR = ["knowledge/INDEX.md", "backlog/projeto.yaml", "tests/test_backlog.py"]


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


class TestRegraFrontendSeguranca(unittest.TestCase):
    def setUp(self):
        self.assertTrue(REGRA.is_file(), "regra ausente")
        self.texto = REGRA.read_text(encoding="utf-8")

    def test_frontmatter_opt_in(self):
        self.assertTrue(self.texto.startswith("---\n"))
        self.assertIn("alwaysApply: false", self.texto)
        self.assertNotIn("alwaysApply: true", self.texto)
        self.assertIn("VTX-058", self.texto)

    def test_globs_cobrem_telas_app_e_arquivos_sensiveis(self):
        globs = _globs(self.texto)
        self.assertTrue(globs)
        for c in DEVE_CASAR:
            self.assertTrue(_casa(c, globs), c)
        for c in NAO_DEVE_CASAR:
            self.assertFalse(_casa(c, globs), c)

    def test_exemplos_de_template_existem(self):
        # fnmatch deixa * atravessar /: serve de fumaça, não reproduz o Cursor.
        for c in DEVE_CASAR:
            if c.startswith("templates/"):
                self.assertTrue((RAIZ / c).is_file(), c)

    def test_curta(self):
        self.assertLessEqual(len(self.texto.splitlines()), LIMITE_LINHAS)

    def test_caminhos_citados_existem(self):
        faltando = [c for c, p in caminhos_de(REGRA) if not p.exists()]
        self.assertEqual(faltando, [])

    def test_aponta_para_as_fontes(self):
        for f in (
            "knowledge/tecnologia/frontend-web.md",
            "knowledge/tecnologia/mobile.md",
            "knowledge/seguranca/desenvolvimento-seguro.md",
            "knowledge/seguranca/lgpd-compliance.md",
        ):
            self.assertIn(f, self.texto)


if __name__ == "__main__":
    unittest.main()
