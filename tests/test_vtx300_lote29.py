"""Contrato da auditoria documental do lote 29 da VTX-300."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = ROOT / "docs/evidencias/vtx-300-lote-29-auditoria-curadoria-2026-12-15.md"

ORIGENS = {
    "knowledge/processos/pacote-de-contexto.md": "PR #177",
    "knowledge/processos/cartao-de-partida.md": "PR #254",
    "knowledge/processos/memoria-de-projeto.md": "PR #191",
    "knowledge/processos/versionamento-templates.md": "PR #179",
    "knowledge/processos/onboarding-agente.md": "PR #149",
    "knowledge/processos/orientacoes-agentes-ia.md": "PR #29",
    "knowledge/processos/topologia-de-agentes.md": "PR #29",
    "knowledge/processos/fluxos/agente-ia.md": "PR #27",
    "knowledge/processos/fluxos/mvp-poc.md": "PR #3",
    "knowledge/processos/fluxos/sistema-web-saas.md": "PR #3",
}


class TestVtx300Lote29(unittest.TestCase):
    def test_relatorio_registra_dez_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho, proveniencia in ORIGENS.items():
            with self.subTest(caminho=caminho):
                self.assertIn(f"`{caminho}`", texto)
                self.assertIn(proveniencia, texto)
        self.assertIn("Selecionados e inspecionados: **10/10**", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn(
            "Mantidos explicitamente em `curadoria: pendente`: **10/10**",
            texto,
        )
        self.assertIn("maturidade, proprietário, data e intervalo de revisão", texto)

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
        self.assertEqual(len(ORIGENS), 10)

        promovidos57 = {
            "knowledge/processos/cartao-de-partida.md",
            "knowledge/processos/topologia-de-agentes.md",
            # lote 58 retrospectivo
            "knowledge/processos/memoria-de-projeto.md",
            "knowledge/processos/versionamento-templates.md",
            "knowledge/processos/onboarding-agente.md",
            # lote 59 retrospectivo
            "knowledge/processos/pacote-de-contexto.md",
            # lote 60 retrospectivo
            "knowledge/processos/fluxos/agente-ia.md",
            # lote 61 retrospectivo
            "knowledge/processos/orientacoes-agentes-ia.md",
            "knowledge/processos/fluxos/mvp-poc.md",
            "knowledge/processos/fluxos/sistema-web-saas.md",
        }
        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho in promovidos57:  # lote 57 retrospectivo
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                self.assertEqual(item["uso"]["classe"], "desenvolvimento")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in promovidos57:
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

        self.assertEqual(len(catalogo["documentos"]), 135)
        self.assertEqual(
            sum(
                item.get("curadoria") == "pendente"
                for item in catalogo["documentos"]
            ),
            12,
        )
        self.assertEqual(
            sum("curadoria" not in item for item in catalogo["documentos"]),
            123,
        )

    def test_index_referencia_os_dez_documentos_e_relatorio(self):
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                self.assertIn(caminho.removeprefix("knowledge/"), indice)
        self.assertIn(
            "vtx-300-lote-29-auditoria-curadoria-2026-12-15.md", indice
        )


if __name__ == "__main__":
    unittest.main()
