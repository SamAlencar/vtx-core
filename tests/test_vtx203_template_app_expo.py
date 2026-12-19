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
