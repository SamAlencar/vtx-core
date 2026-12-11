"""VTX-138: regras por stack (a partir do ECC) opt-in, curtas e sem contradizer o padrão VTX."""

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
PASTA = RAIZ / ".cursor" / "rules" / "stacks"
README = RAIZ / "knowledge" / "templates" / "cursor" / "README.md"
LIMITE_LINHAS = 40

# Exemplo real que cada regra precisa alcançar (fnmatch é só fumaça: * atravessa /).
EXEMPLOS: dict[str, str | None] = {
    "comum.mdc": "templates/api/src/http/app.ts",
    "typescript.mdc": "templates/api/src/config.ts",
    "react.mdc": "templates/web-next/app/page.tsx",
    # Ainda não há app Expo no repositório; o template virá em templates/app-expo/ (VTX-203).
    "react-native.mdc": None,
    "python.mdc": "scripts/backlog_lib.py",
}
NAO_DEVE_CASAR = ["knowledge/INDEX.md", "backlog/projeto.yaml"]


def _globs(texto: str) -> list[str]:
    m = re.search(r"^globs:\s*\"?([^\"\n]+)\"?\s*$", texto, re.MULTILINE)
    return [g.strip() for g in m.group(1).split(",") if g.strip()] if m else []


def _casa(caminho: str, globs: list[str]) -> bool:
    return any(
        fnmatch.fnmatch(caminho, g)
        or (g.startswith("**/") and fnmatch.fnmatch(caminho, g[3:]))
        for g in globs
    )


class TestRegrasStack(unittest.TestCase):
    def test_cinco_regras_opt_in_curtas(self):
        for nome in EXEMPLOS:
            p = PASTA / nome
            self.assertTrue(p.is_file(), nome)
            t = p.read_text(encoding="utf-8")
            self.assertTrue(t.startswith("---\n"), nome)
            self.assertIn("alwaysApply: false", t)
            self.assertNotIn("alwaysApply: true", t)
            self.assertIn("VTX-138", t)
            self.assertLessEqual(len(t.splitlines()), LIMITE_LINHAS, nome)

    def test_globs(self):
        for nome, exemplo in EXEMPLOS.items():
            globs = _globs((PASTA / nome).read_text(encoding="utf-8"))
            self.assertTrue(globs, nome)
            if exemplo is not None:
                self.assertTrue((RAIZ / exemplo).is_file(), exemplo)
                self.assertTrue(_casa(exemplo, globs), f"{nome}: {exemplo}")
            for c in NAO_DEVE_CASAR:
                self.assertFalse(_casa(c, globs), f"{nome}: {c}")
        rn = _globs((PASTA / "react-native.mdc").read_text(encoding="utf-8"))
        self.assertTrue(_casa("eas.json", rn))
        self.assertFalse(_casa("templates/web-next/app/page.tsx", rn))

    def test_caminhos_citados_existem(self):
        for nome in EXEMPLOS:
            faltando = [c for c, p in caminhos_de(PASTA / nome) if not p.exists()]
            self.assertEqual(faltando, [], nome)

    def test_nao_traz_o_que_a_vtx_nao_usa(self):
        for nome in EXEMPLOS:
            t = (PASTA / nome).read_text(encoding="utf-8").lower()
            for proibido in ("success: boolean", "black", "isort", "haiku", "sonnet"):
                self.assertNotIn(proibido, t, f"{nome}: {proibido}")

    def test_readme_atribui_o_ecc_com_pin(self):
        t = README.read_text(encoding="utf-8")
        self.assertIn("affaan-m/ECC", t)
        self.assertIn("90606c8", t)
        self.assertIn("MIT", t)
        for nome in EXEMPLOS:
            self.assertIn(nome, t)
        self.assertEqual(sorted(README.parent.glob("*.mdc")), [])


if __name__ == "__main__":
    unittest.main()
