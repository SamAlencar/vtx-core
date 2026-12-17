"""Contrato da auditoria documental da curadoria VTX-300, lote 33."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-33-auditoria-curadoria-2026-12-15.md"
)

ORIGENS = {
    "knowledge/engenharia/padroes-de-codigo.md": "26563d0",
    "knowledge/engenharia/padroes-de-projeto-ddd.md": "3a1b182",
    "knowledge/engenharia/testes-e-qualidade.md": "1ba8e88",
    "knowledge/engenharia/git-e-ci-cd.md": "1ba8e88",
    "knowledge/tecnologia/design-de-apis.md": "3d88030",
    "knowledge/tecnologia/modelagem-de-dados.md": "3d88030",
    "knowledge/tecnologia/frontend-web.md": "07dd88f",
    "knowledge/tecnologia/mobile.md": "07dd88f",
    "knowledge/tecnologia/ux-ui-acessibilidade.md": "cd16906",
    "knowledge/design/principios-de-ux.md": "ec1179b",
}


class TestVtx300Lote33(unittest.TestCase):
    def test_relatorio_registra_dez_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho, origem in ORIGENS.items():
            with self.subTest(caminho=caminho):
                self.assertIn(chr(96) + caminho + chr(96), texto)
                self.assertIn(origem, texto)
        self.assertIn("Selecionados e inspecionados: **10/10**", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn(
            "Mantidos explicitamente em "
            + chr(96)
            + "curadoria: pendente"
            + chr(96)
            + ": **10/10**",
            texto,
        )
        self.assertIn("maturidade, proprietário, data e intervalo de revisão", texto)

    def test_catalogo_preserva_pendencia_e_referencias(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in ORIGENS
        }
        self.assertEqual(set(registros), set(ORIGENS))
        self.assertEqual(len(catalogo["documentos"]), 144)

        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho in {"knowledge/engenharia/padroes-de-projeto-ddd.md", "knowledge/engenharia/git-e-ci-cd.md", "knowledge/tecnologia/design-de-apis.md", "knowledge/engenharia/padroes-de-codigo.md", "knowledge/engenharia/testes-e-qualidade.md", "knowledge/tecnologia/modelagem-de-dados.md", "knowledge/tecnologia/frontend-web.md", "knowledge/tecnologia/mobile.md", "knowledge/tecnologia/ux-ui-acessibilidade.md", "knowledge/design/principios-de-ux.md", "knowledge/processos/fluxo-entre-agentes.md"}:  # promovidos nos lotes 54/55/59/60
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                self.assertEqual(item["uso"]["classe"], "desenvolvimento")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                self.assertTrue((ROOT / caminho).is_file())
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)

        self.assertEqual(
            sum(item.get("curadoria") == "pendente" for item in catalogo["documentos"]),
            10,
        )
        self.assertEqual(
            sum("curadoria" not in item for item in catalogo["documentos"]),
            134,
        )


if __name__ == "__main__":
    unittest.main()
