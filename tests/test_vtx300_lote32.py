"""Contrato da auditoria documental da curadoria VTX-300, lote 32."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-32-auditoria-curadoria-2026-12-15.md"
)

ORIGENS = {
    "knowledge/templates/memoria-projeto/observacoes.md": "PR #191",
    "knowledge/templates/memoria-projeto/padroes.md": "PR #191",
    "knowledge/templates/memoria-projeto/troubleshooting.md": "PR #191",
    "knowledge/engenharia/mapa-de-codebase.md": "PR #13",
    "knowledge/engenharia/arquitetura-de-software.md": "PR #13",
    "knowledge/ferramentas/bibliotecas-e-recursos.md": "PR #13",
    "knowledge/ferramentas/README.md": "PR #3",
    "knowledge/templates/projeto.md": "PR #101",
    "knowledge/engenharia/evals-de-ambiente.md": "PR #126",
    "knowledge/engenharia/golden-paths.md": "PR #126",
}


class TestVtx300Lote32(unittest.TestCase):
    def test_relatorio_registra_dez_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho, proveniencia in ORIGENS.items():
            with self.subTest(caminho=caminho):
                self.assertIn(chr(96) + caminho + chr(96), texto)
                self.assertIn(proveniencia, texto)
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
        self.assertEqual(len(catalogo["documentos"]), 142)

        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho in {
                    "knowledge/engenharia/arquitetura-de-software.md",  # lote 55
                    "knowledge/templates/projeto.md",  # lote 58 retrospectivo
                    "knowledge/engenharia/evals-de-ambiente.md",  # lote 58
                    "knowledge/templates/memoria-projeto/observacoes.md",  # lote 59
                    "knowledge/templates/memoria-projeto/padroes.md",  # lote 59
                    "knowledge/templates/memoria-projeto/troubleshooting.md",  # lote 59
                    "knowledge/engenharia/mapa-de-codebase.md",  # lote 61
                    "knowledge/ferramentas/bibliotecas-e-recursos.md",  # lote 61
                    "knowledge/ferramentas/README.md",  # lote 62
                }:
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
            11,
        )
        self.assertEqual(
            sum("curadoria" not in item for item in catalogo["documentos"]),
            131,
        )


if __name__ == "__main__":
    unittest.main()
