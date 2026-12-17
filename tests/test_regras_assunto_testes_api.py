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
    "templates/web-next/app/api/health/route.ts",
    "templates/api/src/http/app.ts",
    "templates/api/tests/contrato.test.ts",
    # Lacunas reais fechadas em 2026-12-17: testes .mjs e o harness e2e da
    # skill ifc-web, http do template web, contrato e OpenAPI do template
    # de API não alcançavam a regra.
    ".cursor/skills/ifc-web/contrato.test.mjs",
    ".cursor/skills/ifc-web/e2e/executar.mjs",
    "templates/web-next/lib/http/problema.ts",
    "templates/api/src/contrato/schemas.ts",
    "templates/api/scripts/gerar-openapi.ts",
    "templates/api/openapi.json",
]
# Variantes sintéticas do mesmo mecanismo (revisão 2026-12-17): a simetria
# .test/.spec vale também para .cjs/.mts/.cts, e __tests__ é convenção
# comum de teste fora de tests/. Não precisam existir na árvore.
DEVE_CASAR_SINTETICO = [
    "src/contrato.test.mts",
    "src/contrato.test.cts",
    "src/contrato.spec.cjs",
    "src/contrato.spec.mts",
    "src/contrato.spec.cts",
    "src/__tests__/contrato.ts",
]
NAO_DEVE_CASAR = [
    "knowledge/INDEX.md",
    "templates/web-next/app/page.tsx",
    "backlog/projeto.yaml",
    "templates/api/README.md",
    "knowledge/tecnologia/design-de-apis.md",
    ".cursor/rules/assuntos/frontend-seguranca.mdc",
]
# Superfícies espelhadas da mesma regra: Cursor na raiz, versão do cliente
# (VTX-236) e espelhos Copilot (VTX-238). Glob divergente entre elas faz o
# agente receber a regra num editor e não no outro.
SUPERFICIES = [
    ".cursor/rules/assuntos/testes-api.mdc",
    "templates/projeto/.cursor/rules/assuntos/testes-api.mdc",
    ".github/instructions/testes-api.instructions.md",
    "templates/projeto/.github/instructions/testes-api.instructions.md",
]


def _globs(texto: str) -> list[str]:
    m = re.search(r"^(?:globs|applyTo):\s*\"?([^\"\n]+)\"?\s*$", texto, re.MULTILINE)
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
        for c in DEVE_CASAR + DEVE_CASAR_SINTETICO:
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

    def test_valor_sintetico_montado_em_tempo_de_execucao(self):
        # Lacuna observada na operação (VTX-206): "use dado fictício" sem
        # esta metade convida literal com formato de credencial, que o
        # scanner de segredos do histórico inteiro derruba em PR alheio.
        self.assertIn("tempo de execução", self.texto)
        self.assertIn("nunca como literal", self.texto)

    def test_superficies_espelhadas_com_os_mesmos_globs(self):
        esperado = _globs(self.texto)
        self.assertTrue(esperado)
        for rel in SUPERFICIES:
            with self.subTest(superficie=rel):
                texto = (RAIZ / rel).read_text(encoding="utf-8")
                self.assertEqual(_globs(texto), esperado, rel)
                # Uma única linha de globs/applyTo: uma segunda linha
                # divergente passaria despercebida pela leitura da primeira.
                self.assertEqual(
                    len(re.findall(r"^(?:globs|applyTo):", texto, re.MULTILINE)),
                    1,
                    rel,
                )
                self.assertIn(
                    "monte em tempo de execução qualquer valor sintético "
                    "com formato de credencial, nunca como literal",
                    texto,
                    rel,
                )
                self.assertLessEqual(len(texto.splitlines()), LIMITE_LINHAS, rel)

    def test_aponta_para_as_fontes(self):
        for f in (
            "knowledge/engenharia/testes-e-qualidade.md",
            "knowledge/tecnologia/design-de-apis.md",
            "knowledge/seguranca/desenvolvimento-seguro.md",
        ):
            self.assertIn(f, self.texto)


if __name__ == "__main__":
    unittest.main()
