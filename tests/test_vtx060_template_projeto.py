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
from urllib.parse import unquote

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE = RAIZ / "templates/projeto"


def _links_relativos(texto: str) -> list[str]:
    alvos = []
    for bruto in re.findall(r"\]\(([^)]+)\)", texto):
        alvo = bruto.strip().strip("<>").split()[0].strip("<>")
        if alvo.startswith(("https://", "http://", "mailto:", "#")):
            continue
        alvos.append(unquote(alvo.split("#", 1)[0]))
    return alvos


class TestEntradaDoTemplate(unittest.TestCase):
    def test_readme_e_agents_apontam_instrucoes_de_uso(self):
        for nome in ("README.md", "AGENTS.md"):
            texto = (TEMPLATE / nome).read_text(encoding="utf-8")
            self.assertIn("](docs/instrucoes-de-uso.md)", texto, nome)

    def test_links_relativos_da_entrada_existem_no_template(self):
        for nome in ("README.md", "AGENTS.md"):
            texto = (TEMPLATE / nome).read_text(encoding="utf-8")
            for alvo in _links_relativos(texto):
                self.assertNotIn("..", Path(alvo).parts, f"{nome}: {alvo}")
                self.assertFalse(Path(alvo).is_absolute(), f"{nome}: {alvo}")
                self.assertTrue((TEMPLATE / alvo).exists(), f"{nome}: {alvo}")

    def test_readme_lista_artefatos_e_comando_local(self):
        texto = (TEMPLATE / "README.md").read_text(encoding="utf-8")
        self.assertIn("](docs/perfil-projeto.yaml)", texto)
        for termo in (
            "`docs/suporte.md`",
            "`docs/checklist-encerramento.md`",
            "`docs/memoria/` — memory bank criado pelo bootstrap",
            "python -m unittest discover -s tests",
            "ruff check src tests",
        ):
            self.assertIn(termo, texto)


PADROES_CREDENCIAL = (
    "*.[Pp][Ee][Mm]",
    "*.[Kk][Ee][Yy]",
    "*.[Pp]12",
    "*.[Pp][Ff][Xx]",
    "*.[Pp][Kk][Cc][Ss]12",
    "*.[Kk][Ee][Yy][Ss][Tt][Oo][Rr][Ee]",
    "*.[Jj][Kk][Ss]",
    "*.[Pp]8",
    "*.[Pp][Pp][Kk]",
    "*.[Kk][Ee][Yy][Tt][Aa][Bb]",
    "*.[Kk][Dd][Bb][Xx]",
    "[Ii][Dd]_[Rr][Ss][Aa]",
    "[Ii][Dd]_[Ee][Dd]25519",
    "[Ii][Dd]_[Ee][Dd]25519_[Ss][Kk]",
    "[Ii][Dd]_[Ee][Cc][Dd][Ss][Aa]",
    "[Ii][Dd]_[Ee][Cc][Dd][Ss][Aa]_[Ss][Kk]",
    "[Ii][Dd]_[Dd][Ss][Aa]",
    "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss].[Jj][Ss][Oo][Nn]",
    "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss].[Yy][Aa][Mm][Ll]",
    "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss].[Yy][Mm][Ll]",
    "[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll][Ss].[Tt][Oo][Mm][Ll]",
    "*[Ss][Ee][Rr][Vv][Ii][Cc][Ee]-[Aa][Cc][Cc][Oo][Uu][Nn][Tt]*.[Jj][Ss][Oo][Nn]",
    "*[Ss][Ee][Rr][Vv][Ii][Cc][Ee]-[Aa][Cc][Cc][Oo][Uu][Nn][Tt]*.[Yy][Aa][Mm][Ll]",
    "*[Ss][Ee][Rr][Vv][Ii][Cc][Ee]-[Aa][Cc][Cc][Oo][Uu][Nn][Tt]*.[Yy][Mm][Ll]",
    "[Ss][Ee][Cc][Rr][Ee][Tt][Ss].[Jj][Ss][Oo][Nn]",
    "[Ss][Ee][Cc][Rr][Ee][Tt][Ss].[Yy][Aa][Mm][Ll]",
    "[Ss][Ee][Cc][Rr][Ee][Tt][Ss].[Yy][Mm][Ll]",
    "[Ss][Ee][Cc][Rr][Ee][Tt][Ss].[Tt][Oo][Mm][Ll]",
    "[Aa][Uu][Tt][Hh].[Jj][Ss][Oo][Nn]",
    "[Tt][Oo][Kk][Ee][Nn].[Jj][Ss][Oo][Nn]",
    ".[Nn][Ee][Tt][Rr][Cc]",
    ".[Pp][Yy][Pp][Ii][Rr][Cc]",
    ".[Ee][Nn][Vv][Rr][Cc]",
    "[Kk][Uu][Bb][Ee][Cc][Oo][Nn][Ff][Ii][Gg]",
    "*.[Kk][Uu][Bb][Ee][Cc][Oo][Nn][Ff][Ii][Gg]",
    "[Tt][Ee][Rr][Rr][Aa][Ff][Oo][Rr][Mm].[Tt][Ff][Ss][Tt][Aa][Tt][Ee]*",
    "*.[Tt][Ff][Vv][Aa][Rr][Ss]",
    ".[Aa][Ww][Ss]/",
    ".[Ss][Ss][Hh]/",
    ".env",
    "!.env.example",
)


class TestGitignoreDoTemplate(unittest.TestCase):
    def test_ignora_chaves_e_credenciais_sem_reabrir(self):
        linhas = (TEMPLATE / ".gitignore").read_text(encoding="utf-8").splitlines()
        padroes = {
            linha.strip()
            for linha in linhas
            if linha.strip() and not linha.strip().startswith("#")
        }
        for padrao in PADROES_CREDENCIAL:
            self.assertIn(padrao, padroes)
        negacoes = [p for p in padroes if p.startswith("!")]
        self.assertEqual(negacoes, ["!.env.example"])


class TestCiDoTemplate(unittest.TestCase):
    def test_ci_com_leitura_teto_e_cancelamento(self):
        texto = (TEMPLATE / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        linhas = [
            linha for linha in texto.splitlines()
            if linha.strip() and not linha.strip().startswith("#")
        ]
        corpo = "\n".join(linhas)
        self.assertIn("permissions:\n  contents: read", corpo)
        self.assertEqual(
            [linha.strip() for linha in linhas
             if linha.strip().startswith("timeout-minutes:")],
            ["timeout-minutes: 10"],
        )
        self.assertEqual(
            [linha.strip() for linha in linhas
             if linha.strip().startswith("cancel-in-progress:")],
            ["cancel-in-progress: true"],
        )
        self.assertIn("group: ci-${{ github.ref }}", corpo)
        self.assertNotRegex(corpo, r"contents:\s*['\"]?write")
        self.assertNotIn("write-all", corpo)
        self.assertNotIn("pull_request_target", corpo)


class TestVersaoEReconciliacao(unittest.TestCase):
    def test_versao_coerente_entre_version_inventario_e_changelog(self):
        versao = (TEMPLATE / "VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(versao, r"^\d+\.\d+\.\d+$")
        inventario = json.loads(
            (RAIZ / "templates/INVENTARIO.json").read_text(encoding="utf-8")
        )
        self.assertEqual(inventario["templates"]["python"]["versao"], versao)
        changelog = (RAIZ / "templates/CHANGELOG.md").read_text(encoding="utf-8")
        self.assertRegex(
            changelog, rf"(?m)^## .* — esqueleto projeto {re.escape(versao)} \(",
            )
        evidencia = (
            RAIZ / "docs/evidencias/vtx-060-fechamento-template-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("## Declaração de reuso", evidencia)

    def test_mestre_diario_e_roadmap_reconciliados(self):
        mestre = (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        self.assertEqual(mestre.count("- id: VTX-060"), 1)
        bloco = re.search(
            r"^- id: VTX-060\n(.*?)^- id: ", mestre, re.MULTILINE | re.DOTALL
        )
        self.assertIsNotNone(bloco)
        self.assertRegex(bloco.group(1), r"(?m)^  status: concluído$")
        diario = (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        self.assertEqual(diario.count("- id: VTX-060"), 1)
        entrada = diario.split("- id: VTX-060", 1)[1].split("- id: ", 1)[0]
        self.assertRegex(entrada, r'(?m)^    status: "concluído"$')
        roadmap = (RAIZ / "knowledge/ROADMAP.md").read_text(encoding="utf-8")
        self.assertNotIn("VTX-060", roadmap)


if __name__ == "__main__":
    unittest.main()
