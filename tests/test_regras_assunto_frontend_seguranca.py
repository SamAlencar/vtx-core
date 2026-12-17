"""VTX-058: regra por assunto (frontend/mobile e segurança) com globs, curta e com caminhos válidos."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

try:
    from test_agents_md import caminhos_de
except ModuleNotFoundError:
    from tests.test_agents_md import caminhos_de

RAIZ = Path(__file__).resolve().parents[1]
REGRA = RAIZ / ".cursor" / "rules" / "assuntos" / "frontend-seguranca.mdc"
ESPELHO = RAIZ / ".github" / "instructions" / "frontend-seguranca.instructions.md"
LIMITE_LINHAS = 40

DEVE_CASAR = [
    "templates/web-next/app/page.tsx",
    "templates/site/app/contato/page.tsx",
    "templates/web-next/app/globals.css",
    "templates/web-next/next.config.ts",
    "templates/site/tailwind.config.ts",
    "templates/web-next/postcss.config.mjs",
    "templates/web-next/lib/auth.ts",
    "templates/api/src/http/auth.ts",
    "templates/web-next/modulos/auth-supabase/src/conta.ts",
    "templates/web-next/lib/env.ts",
    "templates/web-next/.env.example",
    "templates/web-next/lib/supabase.ts",
    "templates/web-next/lib/supabase-admin.ts",
    "templates/web-next/supabase/functions/disparar-worker-agente/index.ts",
    "templates/api/supabase/config.toml",
    "templates/web-next/supabase/migrations/20261204010000_jobs_agente.sql",
    "templates/api/src/armazenamento/supabase-adapter.ts",
    "templates/web-next/src/agentes/jobs/jobs-supabase.ts",
    "templates/web-next/src/agentes/memoria/acoes-supabase.ts",
    "templates/web-next/src/agentes/memoria/sessao-supabase.ts",
    "templates/web-next/src/agentes/memoria/sessao.ts",
    "templates/web-next/app/api/agentes/jobs/route.ts",
    "app.json",
    "eas.json",
    # Sintéticos: fronteira de segurança e estilo sem arquivo real no template.
    "middleware.ts",
    "src/proxy.ts",
    "app/globals.scss",
    "src/env.ts",
    ".env.local.example",
    ".env.local",
    "src/auth.ts",
    "src/lib/session.ts",
    "lib/cookies.ts",
    "templates/web-next/tests/unit/env.test.ts",
    "templates/web-next/tests/unit/modulos-auth.test.ts",
    "templates/api/tests/apoio-auth.ts",
    "src/supabase.js",
    "src/supabase.mjs",
    "app/api/sintetico/route.js",
    "src/auth.mts",
    "app/globals.sass",
    "app/globals.less",
]
NAO_DEVE_CASAR = [
    "knowledge/INDEX.md",
    "knowledge/seguranca/desenvolvimento-seguro.md",
    "backlog/projeto.yaml",
    "tests/test_backlog.py",
    "templates/web-next/lib/http/problema.ts",
    "docs/evidencias/vtx-058-fechamento-frontend-seguranca-2026-12-17.md",
    "knowledge/ferramentas/backend/supabase.md",
    "templates/api/src/config.ts",
]


def _campo(texto: str, nome: str) -> str:
    m = re.search(rf"^{nome}:\s*\"?([^\"\n]+)\"?\s*$", texto, re.MULTILINE)
    return m.group(1) if m else ""


def _globs(texto: str) -> list[str]:
    return [g.strip() for g in _campo(texto, "globs").split(",") if g.strip()]


def _traduz_glob(glob: str) -> str:
    # Segmento a segmento: * não atravessa /, ** atravessa; **/ também casa zero diretórios.
    partes = []
    i = 0
    while i < len(glob):
        if glob.startswith("**/", i):
            partes.append("(?:.*/)?")
            i += 3
        elif glob.startswith("**", i):
            partes.append(".*")
            i += 2
        elif glob[i] == "*":
            partes.append("[^/]*")
            i += 1
        elif glob[i] == "?":
            partes.append("[^/]")
            i += 1
        else:
            partes.append(re.escape(glob[i]))
            i += 1
    return "^" + "".join(partes) + "$"


def _casa(caminho: str, globs: list[str]) -> bool:
    return any(re.match(_traduz_glob(g), caminho) for g in globs)


def _corpo(texto: str) -> str:
    partes = texto.split("---\n", 2)
    return partes[2].strip() if len(partes) == 3 else ""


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
        self.assertEqual(len(globs), len(set(globs)), "glob duplicado")
        for g in globs:
            self.assertTrue(g.startswith("**/"), g)
        for c in DEVE_CASAR:
            self.assertTrue(_casa(c, globs), c)
        for c in NAO_DEVE_CASAR:
            self.assertFalse(_casa(c, globs), c)

    def test_exemplos_de_template_existem(self):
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
            "knowledge/tecnologia/ux-ui-acessibilidade.md",
            "knowledge/processos/concepcao-ui-formularios.md",
            "knowledge/seguranca/desenvolvimento-seguro.md",
            "knowledge/seguranca/lgpd-compliance.md",
        ):
            self.assertIn(f, self.texto)

    def test_conteudo_critico_para_agentes(self):
        for trecho in (
            "Concepção antes do código",
            "aprovar MVP ou PRD não aprova a tela",
            "carregando, vazio, erro e sucesso",
            "httpOnly, Secure e SameSite",
            "proteção CSRF",
            "Token nunca em `localStorage`, `sessionStorage` nem `AsyncStorage`",
            "`service_role` só no servidor",
            "Chave anônima pública não é autorização",
            "open redirect",
            "sem esse teste negativo verde, não mescla",
            "analytics, log ou crash report",
            "passa pelo AppSec antes do merge",
        ):
            self.assertIn(trecho, self.texto, trecho)

    def test_espelho_copilot_em_paridade(self):
        self.assertTrue(ESPELHO.is_file(), "espelho ausente")
        espelho = ESPELHO.read_text(encoding="utf-8")
        self.assertEqual(_campo(espelho, "applyTo"), _campo(self.texto, "globs"))
        self.assertEqual(_corpo(espelho), _corpo(self.texto))
        self.assertLessEqual(len(espelho.splitlines()), LIMITE_LINHAS)

    def test_versao_do_cliente_em_paridade_de_globs(self):
        cliente = (
            RAIZ / "templates" / "projeto" / ".cursor" / "rules" / "assuntos"
            / "frontend-seguranca.mdc"
        ).read_text(encoding="utf-8")
        self.assertEqual(_campo(cliente, "globs"), _campo(self.texto, "globs"))
        self.assertIn("alwaysApply: false", cliente)
        for trecho in (
            "Concepção antes do código",
            "httpOnly, Secure e SameSite",
            "proteção CSRF",
            "Token nunca em `localStorage`, `sessionStorage` nem `AsyncStorage`",
            "`service_role` só no servidor",
            "Chave anônima pública não é autorização",
            "open redirect",
            "sem esse teste negativo verde, não mescla",
            "analytics, log ou crash report",
        ):
            self.assertIn(trecho, cliente, trecho)
        self.assertNotIn("knowledge/", cliente)
        espelho_cliente = (
            RAIZ / "templates" / "projeto" / ".github" / "instructions"
            / "frontend-seguranca.instructions.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(_campo(espelho_cliente, "applyTo"), _campo(self.texto, "globs"))
        # Só o ponteiro para a regra de testes muda de superfície.
        self.assertEqual(
            _corpo(espelho_cliente).replace(
                ".github/instructions/testes-api.instructions.md",
                ".cursor/rules/assuntos/testes-api.mdc",
            ),
            _corpo(cliente),
        )

    def test_reconciliacao_mestre_diario_roadmap(self):
        mestre = (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
        blocos = re.findall(
            r"^- id: VTX-058\n(.*?)(?=^- id: )", mestre, re.MULTILINE | re.DOTALL
        )
        self.assertEqual(len(blocos), 1, "VTX-058: um bloco no mestre")
        self.assertRegex(blocos[0], r"(?m)^  status: concluído$")
        diario = (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        entradas = re.findall(r"^  - id: VTX-058\n(.*?)(?=^  - id: |\Z)", diario, re.MULTILINE | re.DOTALL)
        self.assertEqual(len(entradas), 1, "diário de 2026-12-17: uma entrada VTX-058")
        self.assertRegex(entradas[0], r'(?m)^    status: "concluído"$')
        roadmap = (RAIZ / "knowledge" / "ROADMAP.md").read_text(encoding="utf-8")
        self.assertNotIn("VTX-058", roadmap)


if __name__ == "__main__":
    unittest.main()
