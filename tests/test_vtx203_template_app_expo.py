"""VTX-203: contrato do template de app Expo (preparação, parcial nomeada)."""

import json
import re
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE = RAIZ / "templates" / "app-expo"

OBRIGATORIOS = [
    ".cursor/rules/papeis/execucao.mdc",
    ".cursor/rules/papeis/planejamento.mdc",
    ".env.example",
    ".github/workflows/ci.yml",
    ".gitignore",
    ".nvmrc",
    "AGENTS.md",
    "CHANGELOG.md",
    "README.md",
    "VERSION",
    "app.json",
    "app/_layout.tsx",
    "app/index.tsx",
    "docs/adr/0000-modelo.md",
    "docs/arquitetura.md",
    "docs/checklist-encerramento.md",
    "docs/perfil-projeto.yaml",
    "docs/plano.md",
    "docs/produto/PRD.md",
    "docs/runbook.md",
    "docs/suporte.md",
    "eas.json",
    "eslint.config.mjs",
    "package-lock.json",
    "package.json",
    "src/componentes/CartaoExemplo.tsx",
    "src/exemplo.ts",
    "testes/plano.md",
    "tests/exemplo.test.ts",
    "tsconfig.json",
    "vitest.config.mts",
]

# Valor sintético em formato de credencial nunca entra como literal
# (VTX-206): os padrões são montados por concatenação.
PROIBIDOS = [
    "EXPO_" + "TOKEN",
    "-----BEGIN",
    "gh" + "p_",
    "sk" + "-",
]


def _texto(relativo: str) -> str:
    return (TEMPLATE / relativo).read_text(encoding="utf-8")


class TestTemplateAppExpo(unittest.TestCase):
    def test_arquivos_obrigatorios_e_inventario(self):
        for relativo in OBRIGATORIOS:
            self.assertTrue((TEMPLATE / relativo).is_file(), relativo)
        inventario = json.loads(
            (RAIZ / "templates" / "INVENTARIO.json").read_text(encoding="utf-8")
        )
        item = inventario["templates"]["app-expo"]
        self.assertEqual(item["diretorio"], "app-expo")
        self.assertEqual(item["versao"], _texto("VERSION").strip())
        reais = {
            p.relative_to(TEMPLATE).as_posix()
            for p in TEMPLATE.rglob("*")
            if p.is_file()
        }
        self.assertEqual(set(item["arquivos_versionados_individualmente"]), reais)
        self.assertEqual(item["arquivos_geridos"], [])

    def test_package_scripts_e_versoes_fixadas(self):
        pacote = json.loads(_texto("package.json"))
        self.assertEqual(pacote["main"], "expo-router/entry")
        for script in ("start", "lint", "typecheck", "test"):
            self.assertIn(script, pacote["scripts"])
        dependencias = {**pacote["dependencies"], **pacote["devDependencies"]}
        for nome, versao in dependencias.items():
            self.assertNotIn(versao, ("latest", "*"), nome)
            self.assertRegex(versao, r"^[~^]?\d+\.\d+\.\d+$", nome)
        self.assertTrue(pacote["dependencies"]["expo"].startswith("~58."))
        self.assertEqual(pacote["dependencies"]["react-native"], "0.88.2")
        lock = json.loads(_texto("package-lock.json"))
        self.assertEqual(lock["name"], pacote["name"])
        self.assertEqual(lock["packages"][""]["name"], pacote["name"])

    def test_app_json_sem_projeto_real(self):
        app = json.loads(_texto("app.json"))["expo"]
        self.assertEqual(app["name"], "__NOME_DO_PROJETO__")
        self.assertIn("expo-router", app["plugins"])
        self.assertEqual(app["runtimeVersion"], {"policy": "fingerprint"})
        self.assertNotIn("eas", app.get("extra", {}))
        self.assertNotIn("updates", app)

    def test_eas_so_preview_como_modelo(self):
        eas = json.loads(_texto("eas.json"))
        self.assertEqual(set(eas), {"build"})
        self.assertEqual(set(eas["build"]), {"preview"})
        preview = eas["build"]["preview"]
        self.assertEqual(preview["distribution"], "internal")
        self.assertEqual(preview["android"]["buildType"], "apk")
        bruto = _texto("eas.json") + _texto("app.json")
        for proibido in [*PROIBIDOS, "project" + "Id"]:
            self.assertNotIn(proibido, bruto)

    def test_sem_segredo_nem_placeholder_perigoso(self):
        for caminho in TEMPLATE.rglob("*"):
            if not caminho.is_file() or caminho.name == "package-lock.json":
                continue
            conteudo = caminho.read_text(encoding="utf-8")
            for proibido in PROIBIDOS:
                self.assertNotIn(
                    proibido, conteudo, f"{caminho.relative_to(TEMPLATE)}: {proibido}"
                )
        env = _texto(".env.example")
        self.assertIn("EXPO_PUBLIC_", env)
        self.assertIn("públic", env)
        for linha in env.splitlines():
            if linha.startswith("EXPO_PUBLIC_"):
                self.fail(f"variável pública ativa no exemplo: {linha}")

    def test_ci_do_template_e_do_vtx_core(self):
        ci = _texto(".github/workflows/ci.yml")
        for trecho in ("npm ci", "npm run lint", "npm run typecheck", "npm test"):
            self.assertIn(trecho, ci)
        self.assertNotIn("eas build", ci)
        testes = (RAIZ / ".github" / "workflows" / "testes.yml").read_text(
            encoding="utf-8"
        )
        for trecho in ("app-expo:", "app-expo-gerado:", "templates/app-expo"):
            self.assertIn(trecho, testes)
        bootstrap = (RAIZ / "scripts" / "bootstrap_projeto.sh").read_text(
            encoding="utf-8"
        )
        self.assertIn("app-expo) SRC_REL=\"templates/app-expo\"", bootstrap)

    def test_readme_passo_a_passo_e_limites(self):
        readme = _texto("README.md")
        for trecho in (
            "--tipo app-expo",
            "Build de preview (EAS)",
            "aprovação",
            "Limites deste esqueleto",
            "pre-commit install",
            "gitleaks",
        ):
            self.assertIn(trecho, readme)

    def test_gitignore_ignora_credenciais_de_assinatura(self):
        # Build de preview EAS com credenciais locais gera estes arquivos
        # na raiz do projeto gerado; sem padrão no .gitignore, um
        # "git add ." commita a credencial de assinatura (fail-open).
        padroes = {
            linha.strip()
            for linha in _texto(".gitignore").splitlines()
            if linha.strip() and not linha.lstrip().startswith("#")
        }
        for padrao in (
            "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss].[Jj][Ss][Oo][Nn]",
            "*.[Jj][Kk][Ss]",
            "*.[Kk][Ee][Yy][Ss][Tt][Oo][Rr][Ee]",
            "*.[Pp]8",
            "*.[Pp]12",
            "*.[Pp][Ff][Xx]",
            "*.[Pp][Kk][Cc][Ss]12",
            "*.[Mm][Oo][Bb][Ii][Ll][Ee][Pp][Rr][Oo][Vv][Ii][Ss][Ii][Oo][Nn]",
            "*.[Pp][Rr][Oo][Vv][Ii][Ss][Ii][Oo][Nn][Pp][Rr][Oo][Ff][Ii][Ll][Ee]",
            "[Gg][Oo][Oo][Gg][Ll][Ee]-[Ss][Ee][Rr][Vv][Ii][Cc][Ee][Ss]"
            ".[Jj][Ss][Oo][Nn]",
            "[Gg][Oo][Oo][Gg][Ll][Ee][Ss][Ee][Rr][Vv][Ii][Cc][Ee]"
            "-[Ii][Nn][Ff][Oo].[Pp][Ll][Ii][Ss][Tt]",
            "*[Ss][Ee][Rr][Vv][Ii][Cc][Ee]-[Aa][Cc][Cc][Oo][Uu][Nn][Tt]*"
            ".[Jj][Ss][Oo][Nn]",
            # Segundo endurecimento (watchdog 00:35 de 2026-12-19):
            # mesma classe em outra grafia (Firebase Admin SDK, conta
            # de serviço com sublinhado/sem separador, chave privada
            # genérica, credentials/secrets em YAML/TOML, auth/token,
            # .netrc/.envrc, propriedades de assinatura Android, chave
            # SSH e backup de editor), sondada com git check-ignore.
            "*[Ff][Ii][Rr][Ee][Bb][Aa][Ss][Ee]-[Aa][Dd][Mm][Ii][Nn][Ss][Dd][Kk]*.[Jj][Ss][Oo][Nn]",
            "*[Ss][Ee][Rr][Vv][Ii][Cc][Ee]_[Aa][Cc][Cc][Oo][Uu][Nn][Tt]*.[Jj][Ss][Oo][Nn]",
            "*[Ss][Ee][Rr][Vv][Ii][Cc][Ee][Aa][Cc][Cc][Oo][Uu][Nn][Tt]*.[Jj][Ss][Oo][Nn]",
            "*.[Kk][Ee][Yy]",
            "*.[Pp][Ee][Mm]",
            "*.[Pp][Pp][Kk]",
            "*.[Kk][Dd][Bb][Xx]",
            "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss].[Yy][Aa][Mm][Ll]",
            "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss].[Yy][Mm][Ll]",
            "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss].[Tt][Oo][Mm][Ll]",
            "[Ss][Ee][Cc][Rr][Ee][Tt][Ss].[Jj][Ss][Oo][Nn]",
            "[Ss][Ee][Cc][Rr][Ee][Tt][Ss].[Yy][Aa][Mm][Ll]",
            "[Ss][Ee][Cc][Rr][Ee][Tt][Ss].[Yy][Mm][Ll]",
            "[Ss][Ee][Cc][Rr][Ee][Tt][Ss].[Tt][Oo][Mm][Ll]",
            "[Aa][Uu][Tt][Hh].[Jj][Ss][Oo][Nn]",
            "[Tt][Oo][Kk][Ee][Nn].[Jj][Ss][Oo][Nn]",
            ".[Nn][Ee][Tt][Rr][Cc]",
            ".[Ee][Nn][Vv][Rr][Cc]",
            "[Kk][Ee][Yy][Ss][Tt][Oo][Rr][Ee].[Pp][Rr][Oo][Pp][Ee][Rr][Tt][Ii][Ee][Ss]",
            "[Kk][Ee][Yy].[Pp][Rr][Oo][Pp][Ee][Rr][Tt][Ii][Ee][Ss]",
            "[Ss][Ii][Gg][Nn][Ii][Nn][Gg].[Pp][Rr][Oo][Pp][Ee][Rr][Tt][Ii][Ee][Ss]",
            "[Ll][Oo][Cc][Aa][Ll].[Pp][Rr][Oo][Pp][Ee][Rr][Tt][Ii][Ee][Ss]",
            "[Ii][Dd]_[Rr][Ss][Aa]*",
            "[Ii][Dd]_[Ee][Dd]25519*",
            "[Ii][Dd]_[Ee][Cc][Dd][Ss][Aa]*",
            "[Ii][Dd]_[Dd][Ss][Aa]*",
            "*.[Bb][Aa][Kk]",
            "*~",
            # Revisao independente watchdog 00:35: qualificador
            # antes/depois da mesma classe e grafias restantes.
            "*[Ff][Ii][Rr][Ee][Bb][Aa][Ss][Ee]*[Aa][Dd][Mm][Ii][Nn]*.[Jj][Ss][Oo][Nn]",
            "*[Ss][Ee][Rr][Vv][Ii][Cc][Ee].[Aa][Cc][Cc][Oo][Uu][Nn][Tt]*.[Jj][Ss][Oo][Nn]",
            "*[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss]*.[Jj][Ss][Oo][Nn]",
            "*[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss]*.[Yy][Aa][Mm][Ll]",
            "*[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss]*.[Yy][Mm][Ll]",
            "*[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss]*.[Tt][Oo][Mm][Ll]",
            "*[Ss][Ee][Cc][Rr][Ee][Tt][Ss]*.[Jj][Ss][Oo][Nn]",
            "*[Ss][Ee][Cc][Rr][Ee][Tt][Ss]*.[Yy][Aa][Mm][Ll]",
            "*[Ss][Ee][Cc][Rr][Ee][Tt][Ss]*.[Yy][Mm][Ll]",
            "*[Ss][Ee][Cc][Rr][Ee][Tt][Ss]*.[Tt][Oo][Mm][Ll]",
            "*[Aa][Uu][Tt][Hh]*.[Jj][Ss][Oo][Nn]",
            "*[Aa][Uu][Tt][Hh]*.[Yy][Aa][Mm][Ll]",
            "*[Aa][Uu][Tt][Hh]*.[Yy][Mm][Ll]",
            "*[Aa][Uu][Tt][Hh]*.[Tt][Oo][Mm][Ll]",
            "*[Tt][Oo][Kk][Ee][Nn]*.[Jj][Ss][Oo][Nn]",
            "*[Tt][Oo][Kk][Ee][Nn]*.[Yy][Aa][Mm][Ll]",
            "*[Tt][Oo][Kk][Ee][Nn]*.[Yy][Mm][Ll]",
            "*[Tt][Oo][Kk][Ee][Nn]*.[Tt][Oo][Mm][Ll]",
            "*[Aa][Pp][Ii]*[Kk][Ee][Yy]*.[Jj][Ss][Oo][Nn]",
            "*[Cc][Ll][Ii][Ee][Nn][Tt]-[Ss][Ee][Cc][Rr][Ee][Tt]*.[Jj][Ss][Oo][Nn]",
            "*[Pp][Rr][Ii][Vv][Aa][Tt][Ee]-[Kk][Ee][Yy]*.[Jj][Ss][Oo][Nn]",
            "*[Cc][Ll][Ii][Ee][Nn][Tt]_[Ss][Ee][Cc][Rr][Ee][Tt]*.[Jj][Ss][Oo][Nn]",
            "*[Pp][Rr][Ii][Vv][Aa][Tt][Ee]_[Kk][Ee][Yy]*.[Jj][Ss][Oo][Nn]",
            "[Gg][Oo][Oo][Gg][Ll][Ee]-[Ss][Ee][Rr][Vv][Ii][Cc][Ee][Ss]*.[Jj][Ss][Oo][Nn]",
            "[Gg][Oo][Oo][Gg][Ll][Ee][Ss][Ee][Rr][Vv][Ii][Cc][Ee]-[Ii][Nn][Ff][Oo]*.[Pp][Ll][Ii][Ss][Tt]",
            "*[Kk][Ee][Yy][Ss][Tt][Oo][Rr][Ee]*.[Pp][Rr][Oo][Pp][Ee][Rr][Tt][Ii][Ee][Ss]",
            "*[Ss][Ii][Gg][Nn][Ii][Nn][Gg]*.[Pp][Rr][Oo][Pp][Ee][Rr][Tt][Ii][Ee][Ss]",
            "*.[Jj][Cc][Ee][Kk][Ss]",
            "*.[Bb][Kk][Ss]",
            "*.[Kk][Ee][Yy][Tt][Aa][Bb]",
            "*.[Oo][Rr][Ii][Gg]",
            "*.[Ss][Ww][Pp]",
            "*.[Ss][Ww][Oo]",
            "_[Nn][Ee][Tt][Rr][Cc]",
            ".[Nn][Pp][Mm][Rr][Cc]",
            ".[Pp][Yy][Pp][Ii][Rr][Cc]",
            ".[Gg][Ii][Tt]-[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss]",
            ".[Hh][Tt][Pp][Aa][Ss][Ss][Ww][Dd]",
            "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss]",
            "[Ss][Ee][Cc][Rr][Ee][Tt][Ss]",
            ".[Ee][Nn][Vv][Rr][Cc].*",
            # Revisao complementar watchdog 01:05: singular, sinonimo
            # em portugues, extensao/formato/backup restantes.
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[jJ][sS][oO][nN]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[yY][aA][mM][lL]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[yY][mM][lL]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[tT][oO][mM][lL]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[tT][xX][tT]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[iI][nN][iI]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[eE][nN][vV]",
            "*[sS][eE][cC][rR][eE][tT]*.[jJ][sS][oO][nN]",
            "*[sS][eE][cC][rR][eE][tT]*.[yY][aA][mM][lL]",
            "*[sS][eE][cC][rR][eE][tT]*.[yY][mM][lL]",
            "*[sS][eE][cC][rR][eE][tT]*.[tT][oO][mM][lL]",
            "*[sS][eE][cC][rR][eE][tT]*.[tT][xX][tT]",
            "*[sS][eE][cC][rR][eE][tT]*.[iI][nN][iI]",
            "*[sS][eE][cC][rR][eE][tT]*.[eE][nN][vV]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[jJ][sS][oO][nN]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[yY][aA][mM][lL]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[yY][mM][lL]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[tT][oO][mM][lL]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[tT][xX][tT]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[iI][nN][iI]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[eE][nN][vV]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[jJ][sS][oO][nN]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[yY][aA][mM][lL]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[yY][mM][lL]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[tT][oO][mM][lL]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[tT][xX][tT]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[iI][nN][iI]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[eE][nN][vV]",
            "*[sS][eE][nN][hH][aA]*.[jJ][sS][oO][nN]",
            "*[sS][eE][nN][hH][aA]*.[yY][aA][mM][lL]",
            "*[sS][eE][nN][hH][aA]*.[yY][mM][lL]",
            "*[sS][eE][nN][hH][aA]*.[tT][oO][mM][lL]",
            "*[sS][eE][nN][hH][aA]*.[tT][xX][tT]",
            "*[sS][eE][nN][hH][aA]*.[iI][nN][iI]",
            "*[sS][eE][nN][hH][aA]*.[eE][nN][vV]",
            "*[aA][uU][tT][hH]*.[tT][xX][tT]",
            "*[aA][uU][tT][hH]*.[iI][nN][iI]",
            "*[aA][uU][tT][hH]*.[eE][nN][vV]",
            "*[tT][oO][kK][eE][nN]*.[tT][xX][tT]",
            "*[tT][oO][kK][eE][nN]*.[iI][nN][iI]",
            "*[tT][oO][kK][eE][nN]*.[eE][nN][vV]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[yY][aA][mM][lL]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[yY][mM][lL]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[tT][oO][mM][lL]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[tT][xX][tT]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[iI][nN][iI]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[eE][nN][vV]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[yY][aA][mM][lL]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[yY][mM][lL]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[tT][oO][mM][lL]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[tT][xX][tT]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[iI][nN][iI]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[eE][nN][vV]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[yY][aA][mM][lL]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[yY][mM][lL]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[tT][oO][mM][lL]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[tT][xX][tT]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[iI][nN][iI]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[eE][nN][vV]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[jJ][sS][oO][nN]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[yY][aA][mM][lL]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[yY][mM][lL]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[tT][oO][mM][lL]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[tT][xX][tT]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[iI][nN][iI]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[eE][nN][vV]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[yY][aA][mM][lL]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[yY][mM][lL]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[tT][oO][mM][lL]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[tT][xX][tT]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[yY][aA][mM][lL]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[yY][mM][lL]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[tT][oO][mM][lL]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[tT][xX][tT]",
            "[gG][oO][oO][gG][lL][eE]-[sS][eE][rR][vV][iI][cC][eE][sS]*.[yY][aA][mM][lL]",
            "[gG][oO][oO][gG][lL][eE]-[sS][eE][rR][vV][iI][cC][eE][sS]*.[yY][mM][lL]",
            "[gG][oO][oO][gG][lL][eE]-[sS][eE][rR][vV][iI][cC][eE][sS]*.[pP][lL][iI][sS][tT]",
            "[gG][oO][oO][gG][lL][eE]-[sS][eE][rR][vV][iI][cC][eE][sS]*.[tT][xX][tT]",
            "*.[oO][lL][dD]",
            "*.[sS][aA][vV][eE]",
            "*.[tT][mM][pP]",
            "*.[bB][aA][cC][kK][uU][pP]",
            "*.[cC][oO][pP][yY]",
            "*.[dD][eE][rR]",
            "*.[pP]7[bB]",
            "*.[pP][kK][cC][sS]8",
            "*.[tT][rR][uU][sS][tT][sS][tT][oO][rR][eE]",
            "*.[wW][aA][lL][lL][eE][tT]",
            "*.[kK][dD][bB]",
            "*.[oO][vV][pP][nN]",
            "*.[gG][pP][gG]",
            "*.[aA][sS][cC]",
            "*.[pP][gG][pP]",
            "[dD][eE][pP][lL][oO][yY]_[kK][eE][yY]*",
            "[pP][rR][iI][vV][aA][tT][eE]_[kK][eE][yY]*",
            "[sS][sS][hH]_[kK][eE][yY]*",
            "[iI][dD]_[xX][mM][sS][sS]*",
            ".[yY][aA][rR][nN][rR][cC]*",
            ".[aA][uU][tT][hH][iI][nN][fF][oO]*",
            "[nN][eE][tT][rR][cC]",
            "*[lL][oO][cC][aA][lL]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[jJ][sS][oO][nN]",
            # Produtor watchdog 09:50: password/passwd, classe x
            # .properties/.xml/.conf/.cfg, access/signing/encryption-key,
            # compactado da classe, *.env, *.log, sentry, AuthKey_*.
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[xX][mM][lL]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[cC][oO][nN][fF]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[cC][fF][gG]",
            "*[sS][eE][cC][rR][eE][tT]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[sS][eE][cC][rR][eE][tT]*.[xX][mM][lL]",
            "*[sS][eE][cC][rR][eE][tT]*.[cC][oO][nN][fF]",
            "*[sS][eE][cC][rR][eE][tT]*.[cC][fF][gG]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[xX][mM][lL]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[cC][oO][nN][fF]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[cC][fF][gG]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[xX][mM][lL]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[cC][oO][nN][fF]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[cC][fF][gG]",
            "*[sS][eE][nN][hH][aA]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[sS][eE][nN][hH][aA]*.[xX][mM][lL]",
            "*[sS][eE][nN][hH][aA]*.[cC][oO][nN][fF]",
            "*[sS][eE][nN][hH][aA]*.[cC][fF][gG]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[xX][mM][lL]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[cC][oO][nN][fF]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[cC][fF][gG]",
            "*[pP][aA][sS][sS][wW][dD]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[pP][aA][sS][sS][wW][dD]*.[xX][mM][lL]",
            "*[pP][aA][sS][sS][wW][dD]*.[cC][oO][nN][fF]",
            "*[pP][aA][sS][sS][wW][dD]*.[cC][fF][gG]",
            "*[aA][uU][tT][hH]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[aA][uU][tT][hH]*.[xX][mM][lL]",
            "*[aA][uU][tT][hH]*.[cC][oO][nN][fF]",
            "*[aA][uU][tT][hH]*.[cC][fF][gG]",
            "*[tT][oO][kK][eE][nN]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[tT][oO][kK][eE][nN]*.[xX][mM][lL]",
            "*[tT][oO][kK][eE][nN]*.[cC][oO][nN][fF]",
            "*[tT][oO][kK][eE][nN]*.[cC][fF][gG]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[xX][mM][lL]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[cC][oO][nN][fF]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[cC][fF][gG]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[xX][mM][lL]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[cC][oO][nN][fF]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[cC][fF][gG]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[xX][mM][lL]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[cC][oO][nN][fF]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[cC][fF][gG]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[xX][mM][lL]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[cC][oO][nN][fF]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[cC][fF][gG]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[xX][mM][lL]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[cC][oO][nN][fF]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[cC][fF][gG]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[xX][mM][lL]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[cC][oO][nN][fF]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[cC][fF][gG]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[xX][mM][lL]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[cC][oO][nN][fF]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[cC][fF][gG]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[xX][mM][lL]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[cC][oO][nN][fF]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[cC][fF][gG]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[xX][mM][lL]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[cC][oO][nN][fF]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[cC][fF][gG]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[xX][mM][lL]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[cC][oO][nN][fF]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[cC][fF][gG]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[jJ][sS][oO][nN]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[yY][aA][mM][lL]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[yY][mM][lL]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[tT][oO][mM][lL]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[tT][xX][tT]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[iI][nN][iI]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[eE][nN][vV]",
            "*[pP][aA][sS][sS][wW][dD]*.[jJ][sS][oO][nN]",
            "*[pP][aA][sS][sS][wW][dD]*.[yY][aA][mM][lL]",
            "*[pP][aA][sS][sS][wW][dD]*.[yY][mM][lL]",
            "*[pP][aA][sS][sS][wW][dD]*.[tT][oO][mM][lL]",
            "*[pP][aA][sS][sS][wW][dD]*.[tT][xX][tT]",
            "*[pP][aA][sS][sS][wW][dD]*.[iI][nN][iI]",
            "*[pP][aA][sS][sS][wW][dD]*.[eE][nN][vV]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[jJ][sS][oO][nN]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[yY][aA][mM][lL]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[yY][mM][lL]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[tT][oO][mM][lL]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[tT][xX][tT]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[iI][nN][iI]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[eE][nN][vV]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[jJ][sS][oO][nN]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[yY][aA][mM][lL]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[yY][mM][lL]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[tT][oO][mM][lL]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[tT][xX][tT]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[iI][nN][iI]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[eE][nN][vV]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[jJ][sS][oO][nN]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[yY][aA][mM][lL]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[yY][mM][lL]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[tT][oO][mM][lL]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[tT][xX][tT]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[iI][nN][iI]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[eE][nN][vV]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[jJ][sS][oO][nN]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[yY][aA][mM][lL]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[yY][mM][lL]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[tT][oO][mM][lL]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[tT][xX][tT]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[iI][nN][iI]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[eE][nN][vV]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[zZ][iI][pP]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[gG][zZ]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[tT][aA][rR]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[tT][gG][zZ]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.7[zZ]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[rR][aA][rR]",
            "*[sS][eE][cC][rR][eE][tT]*.[zZ][iI][pP]",
            "*[sS][eE][cC][rR][eE][tT]*.[gG][zZ]",
            "*[sS][eE][cC][rR][eE][tT]*.[tT][aA][rR]",
            "*[sS][eE][cC][rR][eE][tT]*.[tT][gG][zZ]",
            "*[sS][eE][cC][rR][eE][tT]*.7[zZ]",
            "*[sS][eE][cC][rR][eE][tT]*.[rR][aA][rR]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[zZ][iI][pP]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[gG][zZ]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[tT][aA][rR]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[tT][gG][zZ]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.7[zZ]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[rR][aA][rR]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[zZ][iI][pP]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[gG][zZ]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[tT][aA][rR]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[tT][gG][zZ]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.7[zZ]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[rR][aA][rR]",
            "*[sS][eE][nN][hH][aA]*.[zZ][iI][pP]",
            "*[sS][eE][nN][hH][aA]*.[gG][zZ]",
            "*[sS][eE][nN][hH][aA]*.[tT][aA][rR]",
            "*[sS][eE][nN][hH][aA]*.[tT][gG][zZ]",
            "*[sS][eE][nN][hH][aA]*.7[zZ]",
            "*[sS][eE][nN][hH][aA]*.[rR][aA][rR]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[zZ][iI][pP]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[gG][zZ]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[tT][aA][rR]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[tT][gG][zZ]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.7[zZ]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[rR][aA][rR]",
            "*[aA][uU][tT][hH]*.[zZ][iI][pP]",
            "*[aA][uU][tT][hH]*.[gG][zZ]",
            "*[aA][uU][tT][hH]*.[tT][aA][rR]",
            "*[aA][uU][tT][hH]*.[tT][gG][zZ]",
            "*[aA][uU][tT][hH]*.7[zZ]",
            "*[aA][uU][tT][hH]*.[rR][aA][rR]",
            "*[tT][oO][kK][eE][nN]*.[zZ][iI][pP]",
            "*[tT][oO][kK][eE][nN]*.[gG][zZ]",
            "*[tT][oO][kK][eE][nN]*.[tT][aA][rR]",
            "*[tT][oO][kK][eE][nN]*.[tT][gG][zZ]",
            "*[tT][oO][kK][eE][nN]*.7[zZ]",
            "*[tT][oO][kK][eE][nN]*.[rR][aA][rR]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[zZ][iI][pP]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[gG][zZ]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[tT][aA][rR]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[tT][gG][zZ]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.7[zZ]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[rR][aA][rR]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[zZ][iI][pP]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[gG][zZ]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[tT][aA][rR]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[tT][gG][zZ]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.7[zZ]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[rR][aA][rR]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[zZ][iI][pP]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[gG][zZ]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[tT][aA][rR]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[tT][gG][zZ]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.7[zZ]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[rR][aA][rR]",
            "*.[eE][nN][vV]",
            "*.[lL][oO][gG]",
            ".[sS][eE][nN][tT][rR][yY][cC][lL][iI][rR][cC]*",
            "*[sS][eE][nN][tT][rR][yY]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "[aA][uU][tT][hH][kK][eE][yY]_*",
            "[pP][aA][sS][sS][wW][oO][rR][dD]",
            "[pP][aA][sS][sS][wW][dD]",
            "[eE][nN][vV]",
            "*-[pP][aA][sS][sS][wW][oO][rR][dD]",
            "*_[pP][aA][sS][sS][wW][oO][rR][dD]",
            "*-[pP][aA][sS][sS][wW][dD]",
            "*_[pP][aA][sS][sS][wW][dD]",
            "*-[sS][eE][nN][hH][aA]",
            "*_[sS][eE][nN][hH][aA]",
            "*-[sS][eE][gG][rR][eE][dD][oO]",
            "*_[sS][eE][gG][rR][eE][dD][oO]",
            "*-[sS][eE][gG][rR][eE][dD][oO][sS]",
            "*_[sS][eE][gG][rR][eE][dD][oO][sS]",
            "*-[cC][rR][eE][dD][eE][nN][cC][iI][aA][lL]",
            "*_[cC][rR][eE][dD][eE][nN][cC][iI][aA][lL]",
            "*-[cC][rR][eE][dD][eE][nN][cC][iI][aA][iI][sS]",
            "*_[cC][rR][eE][dD][eE][nN][cC][iI][aA][iI][sS]",
            "*-[sS][eE][cC][rR][eE][tT]",
            "*_[sS][eE][cC][rR][eE][tT]",
            "*-[sS][eE][cC][rR][eE][tT][sS]",
            "*_[sS][eE][cC][rR][eE][tT][sS]",
            "*-[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]",
            "*_[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]",
            "*-[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL][sS]",
            "*_[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL][sS]",
            "*-[tT][oO][kK][eE][nN]",
            "*_[tT][oO][kK][eE][nN]",
            "*-[kK][eE][yY][sS][tT][oO][rR][eE]",
            "*_[kK][eE][yY][sS][tT][oO][rR][eE]",
            # Revisao independente (watchdog 09:50 de 2026-12-19):
            # mesma classe em csv/plist/json5/jsonc/tfvars/pickle,
            # master-key, backup numerado, cer/csr, keystore sem
            # extensao, dotfile da classe e AuthKey sem sublinhado.
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[cC][sS][vV]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[pP][lL][iI][sS][tT]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[jJ][sS][oO][nN]5",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[jJ][sS][oO][nN][cC]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[tT][fF][vV][aA][rR][sS]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[pP][iI][cC][kK][lL][eE]",
            "*[sS][eE][cC][rR][eE][tT]*.[cC][sS][vV]",
            "*[sS][eE][cC][rR][eE][tT]*.[pP][lL][iI][sS][tT]",
            "*[sS][eE][cC][rR][eE][tT]*.[jJ][sS][oO][nN]5",
            "*[sS][eE][cC][rR][eE][tT]*.[jJ][sS][oO][nN][cC]",
            "*[sS][eE][cC][rR][eE][tT]*.[tT][fF][vV][aA][rR][sS]",
            "*[sS][eE][cC][rR][eE][tT]*.[pP][iI][cC][kK][lL][eE]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[cC][sS][vV]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[pP][lL][iI][sS][tT]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[jJ][sS][oO][nN]5",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[jJ][sS][oO][nN][cC]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[tT][fF][vV][aA][rR][sS]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[pP][iI][cC][kK][lL][eE]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[cC][sS][vV]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[pP][lL][iI][sS][tT]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[jJ][sS][oO][nN]5",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[jJ][sS][oO][nN][cC]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[tT][fF][vV][aA][rR][sS]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[pP][iI][cC][kK][lL][eE]",
            "*[sS][eE][nN][hH][aA]*.[cC][sS][vV]",
            "*[sS][eE][nN][hH][aA]*.[pP][lL][iI][sS][tT]",
            "*[sS][eE][nN][hH][aA]*.[jJ][sS][oO][nN]5",
            "*[sS][eE][nN][hH][aA]*.[jJ][sS][oO][nN][cC]",
            "*[sS][eE][nN][hH][aA]*.[tT][fF][vV][aA][rR][sS]",
            "*[sS][eE][nN][hH][aA]*.[pP][iI][cC][kK][lL][eE]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[cC][sS][vV]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[pP][lL][iI][sS][tT]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[jJ][sS][oO][nN]5",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[jJ][sS][oO][nN][cC]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[tT][fF][vV][aA][rR][sS]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[pP][iI][cC][kK][lL][eE]",
            "*[pP][aA][sS][sS][wW][dD]*.[cC][sS][vV]",
            "*[pP][aA][sS][sS][wW][dD]*.[pP][lL][iI][sS][tT]",
            "*[pP][aA][sS][sS][wW][dD]*.[jJ][sS][oO][nN]5",
            "*[pP][aA][sS][sS][wW][dD]*.[jJ][sS][oO][nN][cC]",
            "*[pP][aA][sS][sS][wW][dD]*.[tT][fF][vV][aA][rR][sS]",
            "*[pP][aA][sS][sS][wW][dD]*.[pP][iI][cC][kK][lL][eE]",
            "*[aA][uU][tT][hH]*.[cC][sS][vV]",
            "*[aA][uU][tT][hH]*.[pP][lL][iI][sS][tT]",
            "*[aA][uU][tT][hH]*.[jJ][sS][oO][nN]5",
            "*[aA][uU][tT][hH]*.[jJ][sS][oO][nN][cC]",
            "*[aA][uU][tT][hH]*.[tT][fF][vV][aA][rR][sS]",
            "*[aA][uU][tT][hH]*.[pP][iI][cC][kK][lL][eE]",
            "*[tT][oO][kK][eE][nN]*.[cC][sS][vV]",
            "*[tT][oO][kK][eE][nN]*.[pP][lL][iI][sS][tT]",
            "*[tT][oO][kK][eE][nN]*.[jJ][sS][oO][nN]5",
            "*[tT][oO][kK][eE][nN]*.[jJ][sS][oO][nN][cC]",
            "*[tT][oO][kK][eE][nN]*.[tT][fF][vV][aA][rR][sS]",
            "*[tT][oO][kK][eE][nN]*.[pP][iI][cC][kK][lL][eE]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[cC][sS][vV]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[pP][lL][iI][sS][tT]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[jJ][sS][oO][nN]5",
            "*[aA][pP][iI]*[kK][eE][yY]*.[jJ][sS][oO][nN][cC]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[tT][fF][vV][aA][rR][sS]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[pP][iI][cC][kK][lL][eE]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[cC][sS][vV]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[pP][lL][iI][sS][tT]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[jJ][sS][oO][nN]5",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[jJ][sS][oO][nN][cC]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[tT][fF][vV][aA][rR][sS]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[pP][iI][cC][kK][lL][eE]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[cC][sS][vV]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[pP][lL][iI][sS][tT]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[jJ][sS][oO][nN]5",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[jJ][sS][oO][nN][cC]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[tT][fF][vV][aA][rR][sS]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[pP][iI][cC][kK][lL][eE]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[cC][sS][vV]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[pP][lL][iI][sS][tT]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[jJ][sS][oO][nN]5",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[jJ][sS][oO][nN][cC]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[tT][fF][vV][aA][rR][sS]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[pP][iI][cC][kK][lL][eE]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[cC][sS][vV]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[pP][lL][iI][sS][tT]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[jJ][sS][oO][nN]5",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[jJ][sS][oO][nN][cC]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[tT][fF][vV][aA][rR][sS]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[pP][iI][cC][kK][lL][eE]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[cC][sS][vV]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[pP][lL][iI][sS][tT]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[jJ][sS][oO][nN]5",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[jJ][sS][oO][nN][cC]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[tT][fF][vV][aA][rR][sS]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[pP][iI][cC][kK][lL][eE]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[cC][sS][vV]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[pP][lL][iI][sS][tT]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[jJ][sS][oO][nN]5",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[jJ][sS][oO][nN][cC]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[tT][fF][vV][aA][rR][sS]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[pP][iI][cC][kK][lL][eE]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[cC][sS][vV]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[pP][lL][iI][sS][tT]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[jJ][sS][oO][nN]5",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[jJ][sS][oO][nN][cC]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[tT][fF][vV][aA][rR][sS]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[pP][iI][cC][kK][lL][eE]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[cC][sS][vV]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[pP][lL][iI][sS][tT]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[jJ][sS][oO][nN]5",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[jJ][sS][oO][nN][cC]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[tT][fF][vV][aA][rR][sS]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[pP][iI][cC][kK][lL][eE]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[cC][sS][vV]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[pP][lL][iI][sS][tT]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[jJ][sS][oO][nN]5",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[jJ][sS][oO][nN][cC]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[tT][fF][vV][aA][rR][sS]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[pP][iI][cC][kK][lL][eE]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[cC][sS][vV]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[pP][lL][iI][sS][tT]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[jJ][sS][oO][nN]5",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[jJ][sS][oO][nN][cC]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[tT][fF][vV][aA][rR][sS]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[pP][iI][cC][kK][lL][eE]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[jJ][sS][oO][nN]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[yY][aA][mM][lL]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[yY][mM][lL]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[tT][oO][mM][lL]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[tT][xX][tT]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[iI][nN][iI]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[eE][nN][vV]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[pP][rR][oO][pP][eE][rR][tT][iI][eE][sS]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[xX][mM][lL]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[cC][oO][nN][fF]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[cC][fF][gG]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[zZ][iI][pP]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[gG][zZ]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[tT][aA][rR]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[tT][gG][zZ]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.7[zZ]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[rR][aA][rR]",
            "*[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]*.[0-9]",
            "*[sS][eE][cC][rR][eE][tT]*.[0-9]",
            "*[cC][rR][eE][dD][eE][nN][cC][iI][aA]*.[0-9]",
            "*[sS][eE][gG][rR][eE][dD][oO]*.[0-9]",
            "*[sS][eE][nN][hH][aA]*.[0-9]",
            "*[pP][aA][sS][sS][wW][oO][rR][dD]*.[0-9]",
            "*[pP][aA][sS][sS][wW][dD]*.[0-9]",
            "*[aA][uU][tT][hH]*.[0-9]",
            "*[tT][oO][kK][eE][nN]*.[0-9]",
            "*[aA][pP][iI]*[kK][eE][yY]*.[0-9]",
            "*[cC][lL][iI][eE][nN][tT]*[sS][eE][cC][rR][eE][tT]*.[0-9]",
            "*[pP][rR][iI][vV][aA][tT][eE]*[kK][eE][yY]*.[0-9]",
            "*[cC][hH][aA][vV][eE]*[pP][rR][iI][vV][aA][dD][aA]*.[0-9]",
            "*[sS][eE][rR][vV][iI][cC][eE]*[aA][cC][cC][oO][uU][nN][tT]*.[0-9]",
            "*[fF][iI][rR][eE][bB][aA][sS][eE]*[aA][dD][mM][iI][nN]*.[0-9]",
            "*[aA][cC][cC][eE][sS][sS]*[kK][eE][yY]*.[0-9]",
            "*[sS][iI][gG][nN][iI][nN][gG]*[kK][eE][yY]*.[0-9]",
            "*[eE][nN][cC][rR][yY][pP][tT][iI][oO][nN]*[kK][eE][yY]*.[0-9]",
            "*[cC][hH][aA][vV][eE]*[aA][cC][eE][sS][sS][oO]*.[0-9]",
            "*[mM][aA][sS][tT][eE][rR]*[kK][eE][yY]*.[0-9]",
            "*.[cC][eE][rR]",
            "*.[cC][sS][rR]",
            "*[kK][eE][yY][sS][tT][oO][rR][eE]",
            ".[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL][sS]",
            ".[cC][rR][eE][dD][eE][nN][tT][iI][aA][lL]",
            ".[sS][eE][cC][rR][eE][tT][sS]",
            ".[sS][eE][cC][rR][eE][tT]",
            ".[tT][oO][kK][eE][nN]",
            ".[pP][aA][sS][sS][wW][oO][rR][dD]",
            ".[pP][aA][sS][sS][wW][dD]",
            ".[aA][uU][tT][hH]",
            "[aA][uU][tT][hH][kK][eE][yY][A-Z0-9]*",
        ):
            self.assertIn(padrao, padroes)
        # Nenhuma negação reabre credencial depois da trava: a única
        # negação permitida é o exemplo público sem valor.
        self.assertEqual(
            [linha for linha in padroes if linha.startswith("!")],
            ["!.env.example"],
        )
        self.assertIn("credentials.json", _texto("README.md"))

    def test_parcial_nomeada_no_backlog_e_diario(self):
        mestre = yaml.safe_load(
            (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
        )
        tarefa = next(t for t in mestre["tarefas"] if t["id"] == "VTX-203")
        self.assertEqual(tarefa["status"], "em andamento")
        self.assertEqual(tarefa["entregavel"], "templates/app-expo/")
        self.assertIn("parcial nomeada", tarefa["notas"].casefold())
        diario = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-203"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "em andamento")
        notas = entradas[0]["notas"].casefold()
        self.assertIn("parcial nomeada", notas)
        self.assertIn("samuel", notas)
        evidencia = (
            RAIZ / "docs" / "evidencias" / "vtx-203-template-app-expo-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Declaração de reuso", evidencia)
        self.assertRegex(evidencia, re.compile(r"não concluída", re.IGNORECASE))


if __name__ == "__main__":
    unittest.main()
