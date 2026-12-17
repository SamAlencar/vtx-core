"""VTX-060: fechamento do template de repositório de projeto.

O status efetivo já era ``concluído`` desde 2026-12-11 (PR #96 mesclado),
mas o mestre seguia ``a fazer`` e a entrada do template tinha lacunas de
uso por agentes: README/AGENTS não apontavam as instruções de uso, o
``.gitignore`` não ignorava chaves/credenciais comuns e o CI do esqueleto
não tinha teto de tempo nem cancelamento de execução superada.
"""

import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE = RAIZ / "templates/projeto"


def _links_relativos(texto: str) -> list[str]:
    return [
        alvo.split("#", 1)[0]
        for alvo in re.findall(r"\]\(([^)]+)\)", texto)
        if not alvo.startswith(("https://", "http://", "mailto:", "#"))
    ]


class TestEntradaDoTemplate(unittest.TestCase):
    def test_readme_e_agents_apontam_instrucoes_de_uso(self):
        for nome in ("README.md", "AGENTS.md"):
            texto = (TEMPLATE / nome).read_text(encoding="utf-8")
            self.assertIn("docs/instrucoes-de-uso.md", texto, nome)

    def test_links_relativos_da_entrada_existem_no_template(self):
        for nome in ("README.md", "AGENTS.md"):
            texto = (TEMPLATE / nome).read_text(encoding="utf-8")
            for alvo in _links_relativos(texto):
                self.assertTrue((TEMPLATE / alvo).exists(), f"{nome}: {alvo}")

    def test_readme_lista_artefatos_e_comando_local(self):
        texto = (TEMPLATE / "README.md").read_text(encoding="utf-8")
        for termo in (
            "docs/perfil-projeto.yaml",
            "docs/suporte.md",
            "docs/checklist-encerramento.md",
            "python -m unittest discover -s tests",
            "ruff check src tests",
        ):
            self.assertIn(termo, texto)


class TestGitignoreDoTemplate(unittest.TestCase):
    def test_ignora_chaves_e_credenciais_sem_reabrir(self):
        linhas = (TEMPLATE / ".gitignore").read_text(encoding="utf-8").splitlines()
        padroes = {linha.strip() for linha in linhas if linha.strip()}
        for padrao in (
            "*.[Pp][Ee][Mm]",
            "*.[Kk][Ee][Yy]",
            "*.[Pp]12",
            "id_rsa",
            "id_ed25519",
            "[Cc]redentials.[Jj][Ss][Oo][Nn]",
            "*[Ss]ervice-[Aa]ccount*.[Jj][Ss][Oo][Nn]",
            ".aws/",
            ".ssh/",
            ".env",
            "!.env.example",
        ):
            self.assertIn(padrao, padroes)
        negacoes = [p for p in padroes if p.startswith("!")]
        self.assertEqual(negacoes, ["!.env.example"])


class TestCiDoTemplate(unittest.TestCase):
    def test_ci_com_leitura_teto_e_cancelamento(self):
        texto = (TEMPLATE / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("permissions:\n  contents: read", texto)
        self.assertIn("timeout-minutes: 10", texto)
        self.assertIn("cancel-in-progress: true", texto)
        self.assertNotIn("contents: write", texto)


class TestVersaoEReconciliacao(unittest.TestCase):
    def test_versao_coerente_entre_version_inventario_e_changelog(self):
        versao = (TEMPLATE / "VERSION").read_text(encoding="utf-8").strip()
        inventario = json.loads(
            (RAIZ / "templates/INVENTARIO.json").read_text(encoding="utf-8")
        )
        self.assertEqual(inventario["templates"]["python"]["versao"], versao)
        changelog = (RAIZ / "templates/CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"esqueleto projeto {versao}", changelog)

    def test_mestre_diario_e_roadmap_reconciliados(self):
        mestre = (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        bloco = re.search(r"^- id: VTX-060\n(.*?)^- id: ", mestre, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(bloco)
        self.assertIn("status: concluído", bloco.group(1))
        diario = (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        self.assertEqual(diario.count("- id: VTX-060"), 1)
        entrada = diario.split("- id: VTX-060", 1)[1]
        self.assertIn('status: "concluído"', entrada.split("- id: ", 1)[0])
        roadmap = (RAIZ / "knowledge/ROADMAP.md").read_text(encoding="utf-8")
        self.assertNotIn("VTX-060", roadmap)


if __name__ == "__main__":
    unittest.main()
