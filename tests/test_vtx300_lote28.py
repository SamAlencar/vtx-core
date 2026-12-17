"""Contrato da auditoria documental do lote 28 da VTX-300."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (ROOT / "docs/evidencias/" / "vtx-300-lote-28-auditoria-curadoria-2026-12-15.md")

ORIGENS = {
    "knowledge/ferramentas/comunicacao/google-workspace.md": "commit 4391123",
    "knowledge/engenharia/pagamentos.md": "Decisão explícita de Samuel",
    "knowledge/ferramentas/revisao-periodica.md": "VTX-113 e VTX-129",
    "knowledge/operacao/incidentes.md": "c542841784184fbb1bd812409ebcb086f813db24",
    "knowledge/operacao/observabilidade.md": "17c38e6bffe0bcf2fafce5051ed9ec08e4d6e686",
    "knowledge/processos/evals-agentes.md": "1f0afe1f41db978e9b33836f1d8839c27cb17da6",
    "knowledge/seguranca/auditoria-de-skills.md": "dbc4a9219ca80b22be35bce61fb76b4a1ef26849",
}


class TestVtx300Lote28(unittest.TestCase):
    def test_relatorio_registra_sete_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        texto_normalizado = texto.replace("`", "").casefold()
        for caminho, proveniencia in ORIGENS.items():
            with self.subTest(caminho=caminho):
                self.assertIn(f"`{caminho}`", texto)
                self.assertIn(proveniencia.casefold(), texto_normalizado)
        self.assertIn("Selecionados e inspecionados: **7/7**", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn("Mantidos explicitamente em `curadoria: pendente`: **7/7**", texto)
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
        self.assertEqual(len(ORIGENS), 7)

        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho in {"knowledge/processos/evals-agentes.md", "knowledge/operacao/incidentes.md", "knowledge/seguranca/auditoria-de-skills.md", "knowledge/operacao/observabilidade.md", "knowledge/ferramentas/comunicacao/google-workspace.md", "knowledge/engenharia/pagamentos.md", "knowledge/ferramentas/revisao-periodica.md", "knowledge/processos/fluxo-entre-agentes.md"}:  # lote 62/63 retrospectivo;  # promovidos nos lotes 54/55/57 com evidência formal/retrospectiva
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                self.assertEqual(item["uso"]["classe"], "operacional")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in {"knowledge/processos/evals-agentes.md", "knowledge/operacao/incidentes.md", "knowledge/seguranca/auditoria-de-skills.md", "knowledge/operacao/observabilidade.md", "knowledge/ferramentas/comunicacao/google-workspace.md", "knowledge/engenharia/pagamentos.md", "knowledge/ferramentas/revisao-periodica.md", "knowledge/processos/fluxo-entre-agentes.md"}:  # lote 62/63 retrospectivo;
                    campos = ("maturidade", "proprietario", "revisado_em", "revisar_em_dias")
                    for campo in campos:
                        self.assertNotIn(campo, item)

        self.assertEqual(len(catalogo["documentos"]), 140)
        self.assertEqual(
            sum(
                item.get("curadoria") == "pendente"
                for item in catalogo["documentos"]
            ),
            11,
        )
        self.assertEqual(
            sum("curadoria" not in item for item in catalogo["documentos"]),
            129,
        )

    def test_index_referencia_os_sete_documentos_e_relatorio(self):
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                self.assertIn(caminho.removeprefix("knowledge/"), indice)
        self.assertIn("vtx-300-lote-28-auditoria-curadoria-2026-12-15.md", indice)


if __name__ == "__main__":
    unittest.main()
