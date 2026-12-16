"""Contrato da auditoria documental da curadoria VTX-300, lote 35."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-35-auditoria-curadoria-2026-12-15.md"
)

ORIGENS = {
    "knowledge/ferramentas/mobile/expo.md": ("36b5bb1",),
    "knowledge/ferramentas/observabilidade/sentry.md": ("daf984f",),
    "knowledge/ferramentas/pagamentos/stripe-mercado-pago.md": ("daf984f",),
    "knowledge/organizacao/papeis-de-agentes.md": ("1980883",),
    "knowledge/processos/pesquisa-de-dominio.md": ("26563d0",),
    "knowledge/ferramentas/versoes-pinadas.md": (
        "02162b3",
        "ae6adbd",
        "8341b60",
    ),
}


class TestVtx300Lote35(unittest.TestCase):
    def test_relatorio_registra_seis_verificacoes_proveniencia_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho, origens in ORIGENS.items():
            with self.subTest(caminho=caminho):
                self.assertIn(f"`{caminho}`", texto)
                for origem in origens:
                    self.assertIn(origem, texto)
        self.assertIn("Selecionados e inspecionados: **6/6**", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn(
            "Mantidos explicitamente em `curadoria: pendente`: **6/6**",
            texto,
        )
        self.assertIn("maturidade, proprietário, data e intervalo de revisão", texto)
        self.assertIn("f897301", texto)
        self.assertIn("não altera este arquivo", texto)

    def test_catalogo_preserva_pendencia_classe_carga_e_referencias(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in ORIGENS
        }
        self.assertEqual(set(registros), set(ORIGENS))
        self.assertEqual(len(catalogo["documentos"]), 134)

        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho == "knowledge/ferramentas/versoes-pinadas.md":  # promovido no lote 55 com evidência formal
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
            30,
        )
        self.assertEqual(
            sum("curadoria" not in item for item in catalogo["documentos"]),
            104,
        )


if __name__ == "__main__":
    unittest.main()
