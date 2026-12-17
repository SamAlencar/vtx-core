"""Contrato da auditoria documental do lote 30 da VTX-300."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = ROOT / "docs/evidencias/vtx-300-lote-30-auditoria-curadoria-2026-12-15.md"

ORIGENS = {
    "knowledge/processos/fluxos/site-landing-page.md": "PR #3",
    "knowledge/processos/fluxos/entrevista-cliente.md": "PR #3",
    "knowledge/processos/fluxos/api-integracoes.md": "PR #3",
    "knowledge/processos/fluxos/app-mobile.md": "PR #1",
    "knowledge/processos/engenharia-de-requisitos.md": "PR #216",
}


class TestVtx300Lote30(unittest.TestCase):
    def test_relatorio_registra_cinco_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho, proveniencia in ORIGENS.items():
            with self.subTest(caminho=caminho):
                self.assertIn(f"`{caminho}`", texto)
                self.assertIn(proveniencia, texto)
        self.assertIn("Selecionados e inspecionados: **5/5**", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn(
            "Mantidos explicitamente em `curadoria: pendente`: **5/5**",
            texto,
        )
        self.assertIn("maturidade, proprietário, data e intervalo de revisão", texto)

    def test_index_registra_os_cinco_documentos_e_o_relatorio(self):
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                self.assertIn(caminho.removeprefix("knowledge/"), indice)
        self.assertIn(
            "vtx-300-lote-30-auditoria-curadoria-2026-12-15.md", indice
        )

    def test_catalogo_preserva_pendencia_referencias_e_campos_ausentes(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in ORIGENS
        }
        self.assertEqual(set(registros), set(ORIGENS))
        self.assertEqual(len(ORIGENS), 5)

        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho in {"knowledge/processos/engenharia-de-requisitos.md", "knowledge/processos/fluxos/site-landing-page.md", "knowledge/processos/fluxos/app-mobile.md", "knowledge/processos/fluxos/entrevista-cliente.md", "knowledge/processos/fluxos/api-integracoes.md", "knowledge/processos/fluxo-entre-agentes.md"}:  # promovidos nos lotes 55/60
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                self.assertEqual(item["uso"]["classe"], "desenvolvimento")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in {"knowledge/processos/engenharia-de-requisitos.md", "knowledge/processos/fluxos/site-landing-page.md", "knowledge/processos/fluxos/app-mobile.md", "knowledge/processos/fluxos/entrevista-cliente.md", "knowledge/processos/fluxos/api-integracoes.md", "knowledge/processos/fluxo-entre-agentes.md"}:
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

        self.assertEqual(len(catalogo["documentos"]), 142)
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
