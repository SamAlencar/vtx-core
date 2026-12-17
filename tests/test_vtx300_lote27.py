"""Contrato da auditoria documental do lote 27 da VTX-300."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = ROOT / "docs/evidencias/vtx-300-lote-27-auditoria-curadoria-2026-12-15.md"

ORIGENS = {
    "knowledge/seguranca/lgpd-compliance.md": "PR #63",
    "knowledge/gestao/gestao-de-projetos.md": "PR #64",
    "knowledge/gestao/estimativas.md": "PR #65",
    "knowledge/processos/scrum-kanban-agentes.md": "PR #217",
    "knowledge/seguranca/lgpd-por-projeto.md": "PR #148",
    "knowledge/operacao/contas-e-acessos.md": "PR #246",
    "knowledge/engenharia/ia/medicao-tokens-byok.md": "PR #347",
    "knowledge/seguranca/sandbox-codigo-ia.md": "VTX-147",
    "knowledge/seguranca/desenvolvimento-seguro.md": "PR #22",
    "knowledge/ferramentas/radar.md": "Princípios e política de radar",
}


class TestVtx300Lote27(unittest.TestCase):
    def test_relatorio_registra_dez_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                self.assertIn(f"`{caminho}`", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn("Mantidos explicitamente em `curadoria: pendente`: **10/10**", texto)
        self.assertIn("maturidade, proprietário e datas de revisão", texto)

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

        for caminho, origem in ORIGENS.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                # Lote 53 promoveu LGPD por projeto (VTX-291) e medição/BYOK
                # (VTX-149) com evidência formal; demais seguem pendentes.
                if caminho in {
                    "knowledge/seguranca/lgpd-por-projeto.md",
                    "knowledge/engenharia/ia/medicao-tokens-byok.md",
                    "knowledge/gestao/estimativas.md",
                    "knowledge/operacao/contas-e-acessos.md",
                    "knowledge/processos/scrum-kanban-agentes.md",  # lote 55
                    "knowledge/seguranca/desenvolvimento-seguro.md",  # lote 57
                    "knowledge/gestao/gestao-de-projetos.md",  # lote 59
                    "knowledge/ferramentas/radar.md",  # lote 63
                    "knowledge/seguranca/lgpd-compliance.md",  # lote 65
                }:
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                    self.assertEqual(item["proprietario"], "agente-orquestrador")
                    self.assertIn(item["revisado_em"], ("2026-12-16", "2026-12-17"))
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(origem, item["evidencia"])
                self.assertEqual(item["uso"]["classe"], "operacional")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if "curadoria" in item:
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

        self.assertEqual(len(catalogo["documentos"]), 144)
        self.assertEqual(
            sum(item.get("curadoria") == "pendente" for item in catalogo["documentos"]),
            10,
        )
        self.assertEqual(
            sum("curadoria" not in item for item in catalogo["documentos"]), 134
        )

    def test_index_referencia_os_dez_documentos_e_relatorio(self):
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                self.assertIn(caminho.removeprefix("knowledge/"), indice)
        self.assertIn("vtx-300-lote-27-auditoria-curadoria-2026-12-15.md", indice)


if __name__ == "__main__":
    unittest.main()
