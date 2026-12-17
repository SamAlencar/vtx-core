"""Contrato da auditoria documental da curadoria VTX-300, lote 34."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-34-auditoria-curadoria-2026-12-15.md"
)

ORIGENS = {
    "knowledge/ferramentas/backend/appwrite.md": "f7c94d9",
    "knowledge/ferramentas/backend/firebase.md": "36b5bb1",
    "knowledge/ferramentas/backend/supabase.md": "d721845",
    "knowledge/ferramentas/ci-cd/cloudflare.md": "6e178a8",
    "knowledge/ferramentas/ci-cd/docker.md": "6e178a8",
    "knowledge/ferramentas/ci-cd/github-actions.md": "d721845",
    "knowledge/ferramentas/design/figma.md": "4391123",
    "knowledge/ferramentas/hospedagem/vercel.md": "8b67e78",
    "knowledge/ferramentas/ia-dev/cursor.md": "16d411d",
}


class TestVtx300Lote34(unittest.TestCase):
    def test_relatorio_registra_nove_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho, origem in ORIGENS.items():
            with self.subTest(caminho=caminho):
                self.assertIn(f"`{caminho}`", texto)
                self.assertIn(origem, texto)
        self.assertIn("Selecionados e inspecionados: **9/9**", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn(
            "Mantidos explicitamente em `curadoria: pendente`: **9/9**",
            texto,
        )
        self.assertIn("maturidade, proprietário, data e intervalo de revisão", texto)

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
        self.assertEqual(len(catalogo["documentos"]), 144)

        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho in {"knowledge/ferramentas/ci-cd/github-actions.md", "knowledge/ferramentas/backend/appwrite.md", "knowledge/ferramentas/backend/firebase.md", "knowledge/ferramentas/backend/supabase.md", "knowledge/ferramentas/ci-cd/cloudflare.md", "knowledge/ferramentas/ci-cd/docker.md", "knowledge/ferramentas/design/figma.md", "knowledge/ferramentas/hospedagem/vercel.md", "knowledge/ferramentas/ia-dev/cursor.md", "knowledge/processos/fluxo-entre-agentes.md"}:  # lote 54 formal; lote 62 retrospectivo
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
