"""Contrato da auditoria documental do lote 31 da VTX-300."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-31-auditoria-curadoria-2026-12-15.md"
)

ORIGENS = {
    "knowledge/tecnologia/stack-de-referencia.md": "PR #52",
    "knowledge/templates/retrospectiva.md": "PR #60",
    "knowledge/templates/historia-de-usuario.md": "PR #69",
    "knowledge/templates/relatorios.md": "PR #79",
    "knowledge/engenharia/ia/orquestracao-llm.md": "PR #94",
    "knowledge/engenharia/verificacao-rapida.md": "PR #126",
    "knowledge/templates/cursor/README.md": "PR #101",
    "knowledge/templates/memoria-projeto/README.md": "PR #191",
    "knowledge/templates/memoria-projeto/contexto-ativo.md": "PR #191",
    "knowledge/templates/memoria-projeto/decisions.md": "PR #191",
}


class TestVtx300Lote31(unittest.TestCase):
    def test_relatorio_registra_dez_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho, proveniencia in ORIGENS.items():
            with self.subTest(caminho=caminho):
                self.assertIn(chr(96) + caminho + chr(96), texto)
                self.assertIn(proveniencia, texto)
        self.assertIn("Selecionados e inspecionados: **10/10**", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn(
            "Mantidos explicitamente em " + chr(96) + "curadoria: pendente" + chr(96) + ": **10/10**",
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

        for caminho in ORIGENS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                # Lote 53 promoveu orquestração de LLM (VTX-148 concluída);
                # lote 57 promoveu stack e retrospectiva (retrospectivo);
                # lote 58 promoveu história, relatórios, Cursor e memória.
                if caminho in {
                    "knowledge/engenharia/ia/orquestracao-llm.md",
                    "knowledge/tecnologia/stack-de-referencia.md",
                    "knowledge/templates/retrospectiva.md",
                    "knowledge/templates/historia-de-usuario.md",
                    "knowledge/templates/relatorios.md",
                    "knowledge/templates/cursor/README.md",
                    "knowledge/templates/memoria-projeto/README.md",
                    # lote 59 retrospectivo
                    "knowledge/engenharia/verificacao-rapida.md",
                    "knowledge/templates/memoria-projeto/contexto-ativo.md",
                    "knowledge/templates/memoria-projeto/decisions.md",
                }:
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                    self.assertEqual(item["proprietario"], "agente-orquestrador")
                    self.assertEqual(item["revisado_em"], "2026-12-16")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                self.assertEqual(item["uso"]["classe"], "desenvolvimento")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if "curadoria" in item:
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

        self.assertEqual(len(catalogo["documentos"]), 141)
        self.assertEqual(
            sum(item.get("curadoria") == "pendente" for item in catalogo["documentos"]),
            11,
        )
        self.assertEqual(
            sum("curadoria" not in item for item in catalogo["documentos"]),
            130,
        )

    def test_index_referencia_memory_bank_e_relatorio(self):
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("templates/memoria-projeto/README.md", indice)
        self.assertIn("contexto ativo", indice)
        self.assertIn("decisões", indice)
        self.assertIn(
            "vtx-300-lote-31-auditoria-curadoria-2026-12-15.md", indice
        )


if __name__ == "__main__":
    unittest.main()
