"""VTX-170: bootstrap gera a estrutura do template e o hello passa lint/testes/build."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "scripts" / "bootstrap_projeto.sh"

OBRIGATORIOS = [
    "README.md",
    "AGENTS.md",
    ".gitignore",
    ".env.example",
    ".cursor/rules/eficiencia-de-tokens.mdc",
    ".cursor/rules/economia-de-contexto.mdc",
    ".cursor/rules/papeis/planejamento.mdc",
    ".cursor/rules/papeis/execucao.mdc",
    ".github/workflows/ci.yml",
    "docs/produto/PRD.md",
    "docs/arquitetura.md",
    "docs/adr/0000-modelo.md",
    "docs/plano.md",
    "docs/instrucoes-de-uso.md",
    "docs/instrucoes-template.md",
    "docs/perfil-projeto.yaml",
    "backlog/projeto.yaml",
    "backlog/SCHEMA.md",
    "backlog/decisoes.yaml",
    "registro/aprovacoes.yaml",
    "registro/frequencia-acesso/esquema.json",
    "docs/evidencias/README.md",
    "docs/runbook.md",
    "testes/plano.md",
    "src/hello.py",
    "tests/test_hello.py",
]

# Caminhos exigidos em agents/*.md → equivalentes no repositório do cliente.
ARTEFATOS_AGENTES = {
    "docs/arquitetura.md": "docs/arquitetura.md",
    "docs/adr/": "docs/adr/0000-modelo.md",
    "docs/produto/PRD.md": "docs/produto/PRD.md",
    "testes/plano.md": "testes/plano.md",
    "docs/plano.md": "docs/plano.md",
    "docs/runbook.md": "docs/runbook.md",
    ".github/workflows/": ".github/workflows/ci.yml",
}


def _rodar(args, **kwargs):
    return subprocess.run(args, check=False, capture_output=True, text=True, **kwargs)


class TestBootstrapProjeto(unittest.TestCase):
    def test_script_existe_e_e_executavel(self):
        self.assertTrue(SCRIPT.is_file())
        self.assertTrue(os.access(SCRIPT, os.X_OK))

    def test_uso_sem_args_falha(self):
        r = _rodar(["bash", str(SCRIPT)])
        self.assertNotEqual(r.returncode, 0)

    def test_destino_nao_vazio_nao_e_sobrescrito(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "ocupado"
            dest.mkdir()
            (dest / "ja-existia.txt").write_text("não apague\n", encoding="utf-8")
            r = _rodar(["bash", str(SCRIPT), "demo", str(dest)])
            self.assertNotEqual(r.returncode, 0)
            self.assertTrue((dest / "ja-existia.txt").is_file())
            self.assertFalse((dest / "AGENTS.md").exists())

    def test_gera_estrutura_troca_nome_e_hello_verde(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo"
            r = _rodar(["bash", str(SCRIPT), "demo", str(dest)], cwd=str(RAIZ))
            self.assertEqual(r.returncode, 0, r.stderr)
            for rel in OBRIGATORIOS:
                self.assertTrue((dest / rel).exists(), f"faltou {rel}")
            for rotulo, rel in ARTEFATOS_AGENTES.items():
                self.assertTrue((dest / rel).exists(), f"artefato de agente ausente ({rotulo} → {rel})")
            readme = (dest / "README.md").read_text(encoding="utf-8")
            self.assertIn("demo", readme)
            self.assertNotIn("__NOME_DO_PROJETO__", readme)
            # Nada do placeholder deve restar.
            restantes = []
            for path in dest.rglob("*"):
                if path.is_file() and ".git" not in path.parts:
                    try:
                        texto = path.read_text(encoding="utf-8")
                    except UnicodeDecodeError:
                        continue
                    if "__NOME_DO_PROJETO__" in texto:
                        restantes.append(str(path.relative_to(dest)))
            self.assertEqual(restantes, [])
            lint = _rodar([sys.executable, "-m", "compileall", "-q", "src", "tests"], cwd=str(dest))
            self.assertEqual(lint.returncode, 0, lint.stderr)
            testes = _rodar([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=str(dest))
            self.assertEqual(testes.returncode, 0, testes.stdout + testes.stderr)
            build = _rodar([sys.executable, "-m", "compileall", "-q", "src"], cwd=str(dest))
            self.assertEqual(build.returncode, 0, build.stderr)
            agents = (dest / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("A0", agents)
            self.assertIn("A3", agents)
            self.assertNotIn("github.com/SamAlencar/vtx-core", agents)
            ci = (dest / ".github/workflows/ci.yml").read_text(encoding="utf-8")
            self.assertIn("permissions:", ci)
            self.assertIn("contents: read", ci)
            self.assertIn("ruff check src tests", ci)
            ruff = shutil.which("ruff")
            if ruff:
                # Roda o Lint real do CI do projeto gerado, fora do vtx-core.
                r_ruff = _rodar([ruff, "check", "src", "tests"], cwd=str(dest))
                self.assertEqual(r_ruff.returncode, 0, r_ruff.stdout + r_ruff.stderr)
            elif os.environ.get("CI"):
                self.fail("ruff ausente no CI: instale o extra dev")
            self.assertNotIn("compileall -q src tests", ci)
            # bootstrap deve copiar as regras atuais da raiz, não uma cópia velha.
            for nome in ("eficiencia-de-tokens.mdc", "economia-de-contexto.mdc"):
                self.assertEqual(
                    (RAIZ / ".cursor/rules" / nome).read_bytes(),
                    (dest / ".cursor/rules" / nome).read_bytes(),
                    nome,
                )


    def test_regras_de_tokens_sao_iguais_a_fonte(self):
        nomes = [
            "eficiencia-de-tokens.mdc",
            "economia-de-contexto.mdc",
        ]
        for nome in nomes:
            fonte = (RAIZ / ".cursor" / "rules" / nome).read_bytes()
            template = (RAIZ / "templates" / "projeto" / ".cursor" / "rules" / nome).read_bytes()
            self.assertEqual(fonte, template, nome)
            # VTX-188: fonte única em .cursor/rules/; o catálogo não guarda cópia.
            catalogo = RAIZ / "knowledge" / "templates" / "cursor" / nome
            self.assertFalse(catalogo.exists(), f"cópia redundante de {nome} no catálogo")

    def test_regras_por_papel_do_projeto_gerado_citam_caminhos_existentes(self):
        try:
            from test_agents_md import caminhos_de
        except ModuleNotFoundError:
            from tests.test_agents_md import caminhos_de

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo"
            r = _rodar(["bash", str(SCRIPT), "demo", str(dest)], cwd=str(RAIZ))
            self.assertEqual(r.returncode, 0, r.stderr)
            raiz = dest.resolve()
            papeis = sorted((dest / ".cursor/rules/papeis").glob("*.mdc"))
            self.assertTrue(papeis, "faltaram regras por papel no projeto gerado")
            falhas = []
            for path in papeis:
                texto = path.read_text(encoding="utf-8")
                # Não podem sobrar caminhos que só existem no vtx-core.
                for trecho in (
                    "templates/projeto/",
                    "knowledge/processos/",
                    "knowledge/INDEX.md",
                    "agents/",
                    "backlog/",
                ):
                    if trecho in texto:
                        falhas.append(
                            f"{path.relative_to(dest)}: cita caminho do vtx-core ({trecho})"
                        )
                for url, alvo in caminhos_de(path, raiz=raiz):
                    try:
                        alvo.relative_to(raiz)
                    except ValueError:
                        falhas.append(f"{path.relative_to(dest)}: {url} sai do projeto")
                        continue
                    if not alvo.exists():
                        falhas.append(
                            f"{path.relative_to(dest)}: caminho ausente {url}"
                        )
            self.assertEqual(falhas, [])

    def test_regras_de_tokens_do_projeto_gerado_citam_caminhos_existentes(self):
        try:
            from test_agents_md import caminhos_de
        except ModuleNotFoundError:
            from tests.test_agents_md import caminhos_de

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo"
            r = _rodar(["bash", str(SCRIPT), "demo", str(dest)], cwd=str(RAIZ))
            self.assertEqual(r.returncode, 0, r.stderr)
            raiz = dest.resolve()
            falhas = []
            for nome in ("eficiencia-de-tokens.mdc", "economia-de-contexto.mdc"):
                path = dest / ".cursor/rules" / nome
                self.assertTrue(path.is_file(), nome)
                for url, alvo in caminhos_de(path, raiz=raiz):
                    try:
                        alvo.relative_to(raiz)
                    except ValueError:
                        falhas.append(f"{nome}: {url} sai do projeto")
                        continue
                    if not alvo.exists():
                        falhas.append(f"{nome}: caminho ausente {url}")
            self.assertEqual(falhas, [])


    def test_memoria_do_projeto_em_todos_os_tipos(self):
        """VTX-189: todo tipo gera docs/memoria/ a partir da fonte única e o AGENTS.md aponta para ela."""
        try:
            from test_agents_md import caminhos_de
        except ModuleNotFoundError:
            from tests.test_agents_md import caminhos_de

        fonte = RAIZ / "knowledge/templates/memoria-projeto"
        modelos = ("padroes.md", "decisions.md", "troubleshooting.md", "contexto-ativo.md", "observacoes.md")
        for tipo in ("python", "web", "site", "api", "app-expo"):
            with self.subTest(tipo=tipo), tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "demo"
                r = _rodar(["bash", str(SCRIPT), "--tipo", tipo, "demo", str(dest)], cwd=str(RAIZ))
                self.assertEqual(r.returncode, 0, r.stderr)
                memoria = dest / "docs/memoria"
                hoje = date.today().isoformat()
                for nome in modelos:
                    gerado = (memoria / nome).read_text(encoding="utf-8")
                    modelo = (fonte / nome).read_text(encoding="utf-8")
                    esperado = (
                        modelo
                        .replace("- Responsável: <papel responsável>", "- Responsável: responsável técnico do projeto")
                        .replace("- Revisado em: AAAA-MM-DD", f"- Revisado em: {hoje}")
                        .replace("- Atualizado em: AAAA-MM-DD", f"- Atualizado em: {hoje}")
                        .replace("- Data: AAAA-MM-DD", f"- Data: {hoje}")
                        .replace("- Desde: AAAA-MM-DD", f"- Desde: {hoje}")
                    )
                    self.assertEqual(gerado, esperado, nome)
                self.assertTrue((memoria / "README.md").is_file())
                self.assertIn("`docs/memoria/`", (dest / "AGENTS.md").read_text(encoding="utf-8"))
                raiz = dest.resolve()
                for doc in (memoria / "README.md", dest / "AGENTS.md"):
                    for url, alvo in caminhos_de(doc, raiz=raiz):
                        # No AGENTS.md só o ponteiro da memória; o CODEBASE_MAP é "crie quando o código existir".
                        if doc.name == "AGENTS.md" and not url.startswith("docs/memoria"):
                            continue
                        self.assertTrue(alvo.is_relative_to(raiz), f"{doc.name}: {url} sai do projeto")
                        self.assertTrue(alvo.exists(), f"{doc.name}: caminho ausente {url}")

    def test_pre_commit_gitleaks_em_todos_os_tipos(self):
        """VTX-190: todo tipo gera .pre-commit-config.yaml igual ao da raiz (gitleaks na versão do CI)."""
        fonte = (RAIZ / ".pre-commit-config.yaml").read_bytes()
        template = (RAIZ / "templates/projeto/.pre-commit-config.yaml").read_bytes()
        self.assertEqual(template, fonte, "template deve carregar o hook da mesma fonte/versionamento")
        self.assertIn(b"v8.30.1", fonte)
        ci = (RAIZ / ".github/workflows/testes.yml").read_text(encoding="utf-8")
        self.assertIn('GITLEAKS_VERSION: "8.30.1"', ci)
        for tipo in ("python", "web", "site", "api", "app-expo"):
            with self.subTest(tipo=tipo), tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "demo"
                r = _rodar(["bash", str(SCRIPT), "--tipo", tipo, "demo", str(dest)], cwd=str(RAIZ))
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual((dest / ".pre-commit-config.yaml").read_bytes(), fonte)
                readme = (dest / "README.md").read_text(encoding="utf-8")
                self.assertIn("pre-commit install", readme)
                self.assertIn("gitleaks", readme)

    def test_regras_assuntos_stacks_em_todos_os_tipos(self):
        """VTX-236: todo tipo recebe assuntos/stacks (versão do cliente) e os caminhos citados existem."""
        try:
            from test_agents_md import caminhos_de
        except ModuleNotFoundError:
            from tests.test_agents_md import caminhos_de

        regras = [
            ".cursor/rules/assuntos/testes-api.mdc",
            ".cursor/rules/assuntos/frontend-seguranca.mdc",
            ".cursor/rules/stacks/comum.mdc",
            ".cursor/rules/stacks/typescript.mdc",
            ".cursor/rules/stacks/react.mdc",
            ".cursor/rules/stacks/react-native.mdc",
            ".cursor/rules/stacks/python.mdc",
        ]
        for tipo in ("python", "web", "site", "api", "app-expo"):
            with self.subTest(tipo=tipo), tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "demo"
                r = _rodar(["bash", str(SCRIPT), "--tipo", tipo, "demo", str(dest)], cwd=str(RAIZ))
                self.assertEqual(r.returncode, 0, r.stderr)
                raiz = dest.resolve()
                falhas = []
                for rel in regras:
                    path = dest / rel
                    self.assertTrue(path.is_file(), f"{tipo}: faltou {rel}")
                    fonte = RAIZ / "templates" / "projeto" / rel
                    self.assertEqual(path.read_bytes(), fonte.read_bytes(), f"{tipo}: {rel}")
                    texto = path.read_text(encoding="utf-8")
                    for trecho in ("knowledge/", "templates/", "backlog/", "agents/"):
                        if trecho in texto:
                            falhas.append(f"{tipo} {rel}: cita caminho do vtx-core ({trecho})")
                    for url, alvo in caminhos_de(path, raiz=raiz):
                        if not alvo.is_relative_to(raiz):
                            falhas.append(f"{tipo} {rel}: {url} sai do projeto")
                        elif not alvo.exists():
                            falhas.append(f"{tipo} {rel}: caminho ausente {url}")
                self.assertEqual(falhas, [])
                sincronizar = RAIZ / "scripts" / "sincronizar_regras.py"
                verificar = _rodar(
                    [sys.executable, str(sincronizar), "--verificar", str(dest)]
                )
                self.assertEqual(verificar.returncode, 0, verificar.stdout + verificar.stderr)

    def test_versao_do_conjunto_compartilhado_em_todos_os_esqueletos(self):
        """Todo bootstrap registra a versão aplicada do conjunto compartilhado."""
        esperada = (RAIZ / "templates" / "VERSION").read_text(encoding="utf-8").strip()
        for tipo in ("python", "web", "site", "api", "app-expo"):
            with self.subTest(tipo=tipo), tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "demo"
                r = _rodar(
                    ["bash", str(SCRIPT), "--tipo", tipo, "demo", str(dest)],
                    cwd=str(RAIZ),
                )
                self.assertEqual(r.returncode, 0, r.stderr)
                marcador = dest / ".vtx" / "template-version"
                self.assertTrue(marcador.is_file(), f"{tipo}: marcador ausente")
                self.assertEqual(marcador.read_text(encoding="utf-8").strip(), esperada)

    def test_site_template_alinha_next_eslint_readme_e_lock(self):
        """O esqueleto site mantém Next e eslint-config-next na mesma major."""
        raiz = RAIZ / "templates" / "site"
        package = json.loads((raiz / "package.json").read_text(encoding="utf-8"))
        lock = json.loads((raiz / "package-lock.json").read_text(encoding="utf-8"))
        readme = (raiz / "README.md").read_text(encoding="utf-8")
        eslint = (raiz / "eslint.config.mjs").read_text(encoding="utf-8")

        next_spec = package["dependencies"]["next"]
        eslint_spec = package["devDependencies"]["eslint-config-next"]
        self.assertEqual(next_spec.split(".", 1)[0].lstrip("^~"), "16")
        self.assertEqual(eslint_spec.split(".", 1)[0].lstrip("^~"), "16")
        self.assertEqual(lock["packages"][""]["dependencies"]["next"], next_spec)
        self.assertEqual(
            lock["packages"][""]["devDependencies"]["eslint-config-next"],
            eslint_spec,
        )
        self.assertIn("Next.js 16", readme)
        self.assertIn('import nextVitals from "eslint-config-next/core-web-vitals";', eslint)
        self.assertIn('import nextTs from "eslint-config-next/typescript";', eslint)
        self.assertNotIn("FlatCompat", eslint)

    def test_gera_app_expo_com_preview_modelo_sem_projeto_real(self):
        """VTX-203: --tipo app-expo gera o esqueleto Expo (preview só modelo)."""
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo-app"
            r = _rodar(
                ["bash", str(SCRIPT), "--tipo", "app-expo", "Demo_App.v2", str(dest)],
                cwd=str(RAIZ),
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("(app-expo)", r.stdout)
            for rel in (
                "app.json",
                "eas.json",
                "app/index.tsx",
                "app/_layout.tsx",
                "src/componentes/CartaoExemplo.tsx",
                "tests/exemplo.test.ts",
                ".github/workflows/ci.yml",
            ):
                self.assertTrue((dest / rel).is_file(), rel)
            pkg = json.loads((dest / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["name"], "demo_app.v2")
            for script in ("lint", "typecheck", "test"):
                self.assertIn(script, pkg["scripts"])
            lock = json.loads((dest / "package-lock.json").read_text(encoding="utf-8"))
            self.assertEqual(lock["name"], "demo_app.v2")
            self.assertEqual(lock["packages"][""]["name"], "demo_app.v2")
            app = json.loads((dest / "app.json").read_text(encoding="utf-8"))["expo"]
            self.assertEqual(app["name"], "Demo_App.v2")
            self.assertEqual(app["slug"], "demo-app-v2")
            self.assertEqual(app["scheme"], "demo-app-v2")
            self.assertNotIn("eas", app.get("extra", {}))
            eas = json.loads((dest / "eas.json").read_text(encoding="utf-8"))
            self.assertEqual(set(eas["build"]), {"preview"})

    def test_tipo_app_expo_rejeita_nome_que_o_npm_recusa(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo"
            r = _rodar(
                ["bash", str(SCRIPT), "--tipo", "app-expo", "_demo", str(dest)],
                cwd=str(RAIZ),
            )
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("app-expo", r.stderr)

    def test_tipo_invalido_falha(self):
        r = _rodar(["bash", str(SCRIPT), "--tipo", "cobol", "demo", "/tmp/x"], cwd=str(RAIZ))
        self.assertNotEqual(r.returncode, 0)

    def test_tipo_web_rejeita_nome_que_o_npm_recusa(self):
        for nome in (".oculto", "_interno"):
            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "x"
                r = _rodar(["bash", str(SCRIPT), "--tipo", "web", nome, str(dest)], cwd=str(RAIZ))
                self.assertEqual(r.returncode, 2, nome)

    def test_gera_projeto_web_com_ci_de_menor_privilegio(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo-web"
            r = _rodar(["bash", str(SCRIPT), "--tipo", "web", "demo-web", str(dest)], cwd=str(RAIZ))
            self.assertEqual(r.returncode, 0, r.stderr)
            for rel in (
                "package.json",
                "package-lock.json",
                "app/page.tsx",
                "lib/env.ts",
                "lib/supabase.ts",
                "tests/unit/env.test.ts",
                ".github/workflows/ci.yml",
                "docs/runbook.md",
                "docs/postmortems/0000-modelo.md",
                "AGENTS.md",
                "DESIGN.md",
                ".env.example",
                ".cursor/rules/papeis/planejamento.mdc",
                ".cursor/rules/stack.mdc",
                ".cursor/rules/api.mdc",
                ".cursor/rules/agentes.mdc",
                "src/dominio/AGENTS.md",
                "src/agentes/AGENTS.md",
                "src/agentes/memoria/index.ts",
                "evals/README.md",
                "tests/fronteiras/violacao.ts",
                "tests/fronteiras/sdk-fora-harness.ts",
            ):
                self.assertTrue((dest / rel).is_file(), rel)
            agents_web = (dest / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("DESIGN.md", agents_web)
            for rel in ("src/dominio/AGENTS.md", "src/agentes/AGENTS.md"):
                texto = (dest / rel).read_text(encoding="utf-8")
                self.assertIn("Pode", texto)
                self.assertIn("Não pode", texto)
            self.assertFalse((dest / "node_modules").exists())
            self.assertFalse((dest / ".next").exists())
            readme = (dest / "README.md").read_text(encoding="utf-8")
            self.assertIn("demo-web", readme)
            self.assertNotIn("__NOME_DO_PROJETO__", readme)
            pkg = (dest / "package.json").read_text(encoding="utf-8")
            self.assertIn('"name": "demo-web"', pkg)
            self.assertNotIn("projeto-cliente", pkg)
            lock = json.loads((dest / "package-lock.json").read_text(encoding="utf-8"))
            self.assertEqual(lock["name"], "demo-web")
            self.assertEqual(lock["packages"][""]["name"], "demo-web")
            for script in ("lint", "typecheck", "test", "build"):
                self.assertIn(f'"{script}"', pkg)
            ci = (dest / ".github/workflows/ci.yml").read_text(encoding="utf-8")
            self.assertIn("permissions:", ci)
            self.assertIn("contents: read", ci)
            self.assertIn("gitleaks", ci)
            self.assertIn("8.30.1", ci)
            self.assertIn("sha256sum", ci)
            self.assertIn("branches: [main]", ci)
            self.assertIn("npm ci", ci)
            self.assertIn("npm run lint", ci)
            self.assertIn("npm run typecheck", ci)
            self.assertIn("npm test", ci)
            self.assertIn("npm run build", ci)
            runbook = (dest / "docs/runbook.md").read_text(encoding="utf-8")
            self.assertIn("Cloudflare Pages", runbook)
            self.assertIn("uso comercial", runbook)
            self.assertIn("Vercel", runbook)
            agents = (dest / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("A0", agents)
            self.assertNotIn("github.com/SamAlencar/vtx-core", agents)
            # bootstrap deve copiar as regras atuais da raiz
            for nome in ("eficiencia-de-tokens.mdc", "economia-de-contexto.mdc"):
                self.assertEqual(
                    (RAIZ / ".cursor/rules" / nome).read_bytes(),
                    (dest / ".cursor/rules" / nome).read_bytes(),
                    nome,
                )

    def test_tipo_api_rejeita_nome_que_o_npm_recusa(self):
        for nome in (".oculto", "_interno"):
            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "x"
                r = _rodar(["bash", str(SCRIPT), "--tipo", "api", nome, str(dest)], cwd=str(RAIZ))
                self.assertEqual(r.returncode, 2, nome)

    def test_gera_api_com_openapi_contrato_e_ci(self):
        """VTX-202: --tipo api gera o template de API (OpenAPI do Zod, contrato, CI)."""
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Demo-Api"
            r = _rodar(["bash", str(SCRIPT), "--tipo", "api", "Demo-Api", str(dest)], cwd=str(RAIZ))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("(api)", r.stdout)
            for rel in (
                "package.json",
                "package-lock.json",
                ".nvmrc",
                "openapi.json",
                "src/contrato/schemas.ts",
                "src/contrato/rotas.ts",
                "src/contrato/openapi.ts",
                "src/http/app.ts",
                "src/servidor.ts",
                "scripts/gerar-openapi.ts",
                "tests/contrato.test.ts",
                "tests/itens.test.ts",
                ".env.example",
                ".cursor/rules/eficiencia-de-tokens.mdc",
                ".cursor/rules/papeis/execucao.mdc",
                *ARTEFATOS_AGENTES.values(),
            ):
                self.assertTrue((dest / rel).is_file(), rel)
            for sujeira in ("node_modules", "dist", "coverage"):
                self.assertFalse((dest / sujeira).exists(), sujeira)
            self.assertEqual((dest / ".nvmrc").read_text(encoding="utf-8").strip(), "24")
            pkg = json.loads((dest / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["name"], "demo-api")
            self.assertEqual(pkg["engines"]["node"], "24.x")
            self.assertIn("zod", pkg["dependencies"])
            self.assertIn("zod-openapi", pkg["dependencies"])
            for script in ("lint", "typecheck", "test", "build", "openapi:gerar", "openapi:check"):
                self.assertIn(script, pkg["scripts"])
            lock = json.loads((dest / "package-lock.json").read_text(encoding="utf-8"))
            self.assertEqual(lock["name"], "demo-api")
            self.assertEqual(lock["packages"][""]["name"], "demo-api")
            doc = json.loads((dest / "openapi.json").read_text(encoding="utf-8"))
            self.assertEqual(doc["openapi"], "3.1.0")
            self.assertEqual(doc["info"]["title"], "Demo-Api")
            self.assertEqual(
                (dest / "src/contrato/openapi.ts").read_text(encoding="utf-8").count('"Demo-Api"'), 1
            )
            ci = (dest / ".github/workflows/ci.yml").read_text(encoding="utf-8")
            for trecho in (
                "permissions:",
                "contents: read",
                "8.30.1",
                "sha256sum",
                'node-version: "24"',
                "npm ci",
                "npm run lint",
                "npm run typecheck",
                "npm test",
                "npm run openapi:check",
                "npm run build",
                "npm audit --omit=dev",
            ):
                self.assertIn(trecho, ci)
            for path in dest.rglob("*"):
                if path.is_file() and ".git" not in path.parts:
                    try:
                        texto = path.read_text(encoding="utf-8")
                    except UnicodeDecodeError:
                        continue
                    self.assertNotIn("__NOME_DO_PROJETO__", texto, str(path))
            agents = (dest / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("A2", agents)
            self.assertIn("openapi.json", agents)
            self.assertNotIn("github.com/SamAlencar/vtx-core", agents)

    def test_regras_por_papel_da_api_citam_caminhos_existentes(self):
        try:
            from test_agents_md import caminhos_de
        except ModuleNotFoundError:
            from tests.test_agents_md import caminhos_de

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo"
            r = _rodar(["bash", str(SCRIPT), "--tipo", "api", "demo", str(dest)], cwd=str(RAIZ))
            self.assertEqual(r.returncode, 0, r.stderr)
            raiz = dest.resolve()
            falhas = []
            for path in [dest / "AGENTS.md", *sorted((dest / ".cursor/rules").rglob("*.mdc"))]:
                for url, alvo in caminhos_de(path, raiz=raiz):
                    try:
                        alvo.relative_to(raiz)
                    except ValueError:
                        falhas.append(f"{path.relative_to(dest)}: {url} sai do projeto")
                        continue
                    if not alvo.exists():
                        falhas.append(f"{path.relative_to(dest)}: caminho ausente {url}")
            self.assertEqual(falhas, [])

    def test_tipo_site_rejeita_nome_que_o_npm_recusa(self):
        for nome in (".oculto", "_interno"):
            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "x"
                r = _rodar(["bash", str(SCRIPT), "--tipo", "site", nome, str(dest)], cwd=str(RAIZ))
                self.assertEqual(r.returncode, 2, nome)

    def test_gera_site_com_lighthouse_privacidade_e_contato(self):
        """VTX-201: --tipo site gera o template de site/landing."""
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Demo-Site"
            r = _rodar(["bash", str(SCRIPT), "--tipo", "site", "Demo-Site", str(dest)], cwd=str(RAIZ))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("(site)", r.stdout)
            for rel in (
                "package.json",
                "package-lock.json",
                ".nvmrc",
                "next.config.ts",
                "lighthouserc.json",
                "app/page.tsx",
                "app/contato/page.tsx",
                "app/contato/formulario.tsx",
                "app/privacidade/page.tsx",
                "app/robots.ts",
                "app/sitemap.ts",
                "lib/contato.ts",
                "tests/unit/contato.test.ts",
                ".github/workflows/ci.yml",
                ".env.example",
                ".cursor/rules/eficiencia-de-tokens.mdc",
                ".cursor/rules/papeis/execucao.mdc",
                *ARTEFATOS_AGENTES.values(),
            ):
                self.assertTrue((dest / rel).is_file(), rel)
            for sujeira in ("node_modules", ".next", "out", ".lighthouseci"):
                self.assertFalse((dest / sujeira).exists(), sujeira)
            self.assertEqual((dest / ".nvmrc").read_text(encoding="utf-8").strip(), "24")
            pkg = json.loads((dest / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["name"], "demo-site")
            self.assertIn("@lhci/cli", pkg["devDependencies"])
            for script in ("lint", "typecheck", "test", "build", "lighthouse"):
                self.assertIn(script, pkg["scripts"])
            lock = json.loads((dest / "package-lock.json").read_text(encoding="utf-8"))
            self.assertEqual(lock["name"], "demo-site")
            self.assertEqual(lock["packages"][""]["name"], "demo-site")
            self.assertIn('output: "export"', (dest / "next.config.ts").read_text(encoding="utf-8"))
            lhrc = json.loads((dest / "lighthouserc.json").read_text(encoding="utf-8"))["ci"]
            self.assertEqual(lhrc["upload"]["target"], "filesystem")
            for cat in ("performance", "accessibility", "best-practices", "seo"):
                regra = lhrc["assert"]["assertions"][f"categories:{cat}"]
                self.assertEqual(regra[0], "error", cat)
                self.assertGreaterEqual(regra[1]["minScore"], 0.9, cat)
            privacidade = (dest / "app/privacidade/page.tsx").read_text(encoding="utf-8")
            self.assertIn("LGPD", privacidade)
            formulario = (dest / "app/contato/formulario.tsx").read_text(encoding="utf-8")
            self.assertIn('name="aceite"', formulario)
            self.assertIn("/privacidade/", formulario)
            ci = (dest / ".github/workflows/ci.yml").read_text(encoding="utf-8")
            for trecho in (
                "permissions:",
                "contents: read",
                "8.30.1",
                "sha256sum",
                'node-version: "24"',
                "npm ci",
                "npm run lint",
                "npm run typecheck",
                "npm test",
                "npm run build",
                "npm run lighthouse",
            ):
                self.assertIn(trecho, ci)
            self.assertNotIn("temporary-public-storage", ci + json.dumps(lhrc))
            for path in dest.rglob("*"):
                if path.is_file() and ".git" not in path.parts:
                    try:
                        texto = path.read_text(encoding="utf-8")
                    except UnicodeDecodeError:
                        continue
                    self.assertNotIn("__NOME_DO_PROJETO__", texto, str(path))
            self.assertIn("Demo-Site", (dest / "README.md").read_text(encoding="utf-8"))
            agents = (dest / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("A2", agents)
            self.assertNotIn("github.com/SamAlencar/vtx-core", agents)

    def test_regras_por_papel_do_site_citam_caminhos_existentes(self):
        try:
            from test_agents_md import caminhos_de
        except ModuleNotFoundError:
            from tests.test_agents_md import caminhos_de

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "demo"
            r = _rodar(["bash", str(SCRIPT), "--tipo", "site", "demo", str(dest)], cwd=str(RAIZ))
            self.assertEqual(r.returncode, 0, r.stderr)
            raiz = dest.resolve()
            falhas = []
            for path in [dest / "AGENTS.md", *sorted((dest / ".cursor/rules").rglob("*.mdc"))]:
                for url, alvo in caminhos_de(path, raiz=raiz):
                    try:
                        alvo.relative_to(raiz)
                    except ValueError:
                        falhas.append(f"{path.relative_to(dest)}: {url} sai do projeto")
                        continue
                    if not alvo.exists():
                        falhas.append(f"{path.relative_to(dest)}: caminho ausente {url}")
            self.assertEqual(falhas, [])


if __name__ == "__main__":
    unittest.main()
