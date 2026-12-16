"""VTX-276: verifica paridade entre manifests, lockfiles e catálogo de versões."""

import json
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ("api", "web-next", "site")
NPM_PIN = "npm@11.21.1"
PYTHON_PINS = {
    "pyyaml": "6.0.4",
    "ifcopenshell": "0.9.0.post1",
    "ifctester": "0.9.0",
    "jsonschema": "4.26.0",
    "ruff": "0.17.7",
    "mypy": "2.4.1",
    "types-jsonschema": "4.26.0.20261006",
    "coverage": "7.18.0",
}


class TestVersoesPinadas(unittest.TestCase):
    def test_templates_node_declararam_runtime_gerenciador_e_lockfile(self):
        for nome in TEMPLATES:
            with self.subTest(template=nome):
                pasta = ROOT / "templates" / nome
                pacote = json.loads(
                    (pasta / "package.json").read_text(encoding="utf-8")
                )
                lock = json.loads(
                    (pasta / "package-lock.json").read_text(encoding="utf-8")
                )
                self.assertEqual(pacote["engines"]["node"], "24.x")
                self.assertEqual(pacote["packageManager"], NPM_PIN)
                self.assertEqual(lock["lockfileVersion"], 3)
                raiz = lock["packages"][""]
                self.assertEqual(
                    raiz.get("dependencies", {}), pacote.get("dependencies", {})
                )
                self.assertEqual(
                    raiz.get("devDependencies", {}),
                    pacote.get("devDependencies", {}),
                )
                for dependencia in (
                    *pacote.get("dependencies", {}),
                    *pacote.get("devDependencies", {}),
                ):
                    with self.subTest(template=nome, dependencia=dependencia):
                        resolvida = lock["packages"].get(
                            f"node_modules/{dependencia}"
                        )
                        self.assertIsNotNone(resolvida)
                        self.assertTrue(resolvida.get("version"))

    def test_python_lockfile_congela_pins_diretos_e_hashes_transitivos(self):
        dados = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
        self.assertEqual(dados["project"]["requires-python"], ">=3.12")
        self.assertEqual(lock["requires-python"], dados["project"]["requires-python"])
        pacotes = {pacote["name"]: pacote for pacote in lock["package"]}
        for nome, versao in PYTHON_PINS.items():
            with self.subTest(dependencia=nome):
                self.assertEqual(pacotes[nome]["version"], versao)
        for pacote in lock["package"]:
            if pacote["source"].get("registry"):
                artefatos = [
                    artefato
                    for artefato in [pacote.get("sdist"), *pacote.get("wheels", [])]
                    if artefato is not None
                ]
                self.assertTrue(artefatos, pacote["name"])
                self.assertTrue(
                    all(
                        artefato.get("hash", "").startswith("sha256:")
                        for artefato in artefatos
                    ),
                    pacote["name"],
                )

    def test_backend_build_pep517_e_limite_parcial_documentado(self):
        dados = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
        requisitos = dados["build-system"]["requires"]
        self.assertEqual(requisitos, ["setuptools>=68"])
        self.assertEqual(dados["build-system"]["build-backend"], "setuptools.build_meta")
        pacotes = {pacote["name"] for pacote in lock["package"]}
        self.assertNotIn("setuptools", pacotes)
        self.assertIn(
            "não entram no uv.lock",
            (ROOT / "pyproject.toml").read_text(encoding="utf-8"),
        )
        documento = (ROOT / "knowledge/ferramentas/versoes-pinadas.md").read_text(
            encoding="utf-8"
        ).lower()
        for trecho in (
            "backend de build pep 517",
            "setuptools>=68",
            "ambiente isolado",
            "fora do uv.lock",
            "limite conhecido",
        ):
            self.assertIn(trecho, documento)

    def test_ci_python_e_dependabot_usam_uv_lockado(self):
        workflow = (ROOT / ".github/workflows/testes.yml").read_text(encoding="utf-8")
        qualidade = workflow.split("  qualidade:", maxsplit=1)[1].split(
            "  ci-required:", maxsplit=1
        )[0]
        self.assertIn("uv sync --locked --extra dev", qualidade)
        for script in (
            "scripts/validar_backlog.py",
            "scripts/gerar_roadmap.py",
            "scripts/verificar_links.py",
        ):
            self.assertIn(f"uv run --locked python {script}", qualidade)
        self.assertIn("pre-commit de gitleaks (parcial não lockado)", qualidade)
        self.assertIn("pip install pre-commit==4.7.0", qualidade)
        for linha in qualidade.splitlines():
            if "pip install " in linha:
                self.assertRegex(linha, r"pip install [^ ]+==[^ ]+$")
        self.assertNotIn("pip install pyyaml", qualidade)

        dependabot = (ROOT / ".github/dependabot.yml").read_text(encoding="utf-8")
        self.assertIn('package-ecosystem: "uv"', dependabot)
        self.assertNotIn('package-ecosystem: "pip"', dependabot)
        self.assertIn("python-minor-patch:", dependabot)
        self.assertIn("python-major:", dependabot)

    def test_nao_existe_template_expo_ou_react_native(self):
        templates = ROOT / "templates"
        self.assertFalse((templates / "expo").exists(), "não há template Expo")
        self.assertFalse((templates / "react-native").exists())

    def test_python_lockfile_nao_altera_manifesto_direto(self):
        dados = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        for requisito in (
            *dados["project"]["dependencies"],
            *dados["project"]["optional-dependencies"]["dev"],
        ):
            nome, versao = requisito.split("==", maxsplit=1)
            self.assertEqual(PYTHON_PINS[nome.replace("_", "-")], versao)

    def test_documento_lista_toda_dependencia_direta_dos_templates(self):
        # Comparação exata por seção de template: linha igual em outro
        # template não mascara ausência, e linha obsoleta ou duplicada
        # na tabela quebra o teste (drift nos dois sentidos).
        documento = (ROOT / "knowledge/ferramentas/versoes-pinadas.md").read_text(
            encoding="utf-8"
        )
        for nome in TEMPLATES:
            pasta = ROOT / "templates" / nome
            pacote = json.loads((pasta / "package.json").read_text(encoding="utf-8"))
            lock = json.loads(
                (pasta / "package-lock.json").read_text(encoding="utf-8")
            )
            esperado = []
            for tipo, chave in (
                ("runtime", "dependencies"),
                ("dev", "devDependencies"),
            ):
                for dependencia, faixa in pacote.get(chave, {}).items():
                    resolvida = lock["packages"][f"node_modules/{dependencia}"][
                        "version"
                    ]
                    esperado.append(
                        f"| {dependencia} | {tipo} | {faixa} | {resolvida} |"
                    )
            marcador = f"(`templates/{nome}`)"
            self.assertEqual(documento.count(marcador), 1, nome)
            secao = documento.split(marcador, maxsplit=1)[1]
            for fim in ("\n### ", "\n## "):
                if fim in secao:
                    secao = secao.split(fim, maxsplit=1)[0]
            linhas = [
                linha.strip()
                for linha in secao.splitlines()
                if linha.strip().startswith("| ")
                and not linha.strip().startswith("| Dependência")
                and not linha.strip().startswith("|---")
            ]
            with self.subTest(template=nome):
                self.assertEqual(sorted(linhas), sorted(esperado))
                self.assertEqual(len(linhas), len(set(linhas)))

    def test_documento_lista_pins_diretos_python_e_links_oficiais(self):
        documento = (ROOT / "knowledge/ferramentas/versoes-pinadas.md").read_text(
            encoding="utf-8"
        ).lower()
        dados = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        for requisito in (
            *dados["project"]["dependencies"],
            *dados["project"]["optional-dependencies"]["dev"],
        ):
            nome, versao = requisito.split("==", maxsplit=1)
            with self.subTest(dependencia=nome):
                self.assertIn(f"{nome} {versao}".lower(), documento)
        for link in (
            "https://nodejs.org/docs/latest/api/",
            "https://docs.npmjs.com/",
            "https://nextjs.org/docs",
            "https://react.dev/learn",
            "https://www.typescriptlang.org/docs/",
            "https://zod.dev/",
            "https://supabase.com/docs/reference/javascript",
            "https://playwright.dev/docs/intro",
            "https://vitest.dev/guide/",
            "https://docs.python.org/3/",
            "https://docs.ifcopenshell.org/",
            "https://docs.astral.sh/uv/",
            "https://pre-commit.com/",
        ):
            with self.subTest(link=link):
                self.assertIn(link, documento)

    def test_documento_reflete_baseline_e_limites_reais(self):
        texto = (ROOT / "knowledge/ferramentas/versoes-pinadas.md").read_text(
            encoding="utf-8"
        )
        for trecho in (
            "2026-12-15",
            "npm@11.21.1",
            "Node 24.x",
            "Next 15.5.29",
            "next | runtime | ^16.5.1 | 16.5.1",
            "react | runtime | ^19.3.1 | 19.3.1",
            "@supabase/supabase-js | runtime | ^2.120.0 | 2.120.0",
            "@playwright/test | dev | ^1.66.0 | 1.66.0",
            "vitest | dev | ^5.1.2 | 5.1.2",
            "IfcOpenShell 0.9.0.post1",
            "uv.lock",
            "https://nodejs.org/docs/latest/api/",
            "https://nextjs.org/docs",
            "https://docs.python.org/3/",
        ):
            self.assertIn(trecho.lower(), texto.lower())


if __name__ == "__main__":
    unittest.main()
