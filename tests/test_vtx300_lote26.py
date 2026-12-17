"""Contrato da auditoria documental do lote 26 da VTX-300."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = ROOT / "docs/evidencias/vtx-300-lote-26-auditoria-curadoria-2026-12-15.md"

DOCUMENTOS = (
    "knowledge/processos/fluxo-entre-agentes.md",
    "knowledge/processos/metricas-software-house.md",
    "knowledge/processos/reducao-de-aprovacoes.md",
    "knowledge/processos/handoff.md",
    "knowledge/processos/fluxos/triagem.md",
    "knowledge/operacao/hospedagem-por-cliente.md",
    "knowledge/operacao/devops-sre.md",
    "knowledge/processos/fluxos/manutencao-evolucao.md",
    "knowledge/seguranca/supply-chain.md",
    "knowledge/seguranca/isolamento-clientes.md",
)


class TestVtx300Lote26(unittest.TestCase):
    def test_relatorio_registra_dez_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho in DOCUMENTOS:
            with self.subTest(caminho=caminho):
                self.assertIn(f"`{caminho}`", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn("Mantidos explicitamente em `curadoria: pendente`: **10/10**", texto)
        self.assertIn("maturidade, proprietário e datas de revisão", texto)

    def test_catalogo_preserva_pendencia_e_referencias_dos_dez_registros(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        for caminho in DOCUMENTOS:
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho in {"knowledge/operacao/devops-sre.md", "knowledge/processos/handoff.md", "knowledge/processos/metricas-software-house.md", "knowledge/processos/reducao-de-aprovacoes.md", "knowledge/seguranca/supply-chain.md", "knowledge/seguranca/isolamento-clientes.md", "knowledge/operacao/hospedagem-por-cliente.md", "knowledge/processos/fluxos/triagem.md", "knowledge/processos/fluxos/manutencao-evolucao.md", "knowledge/processos/fluxo-entre-agentes.md"}:  # lote 57 retrospectivo;  # promovidos nos lotes 54/55 com evidência formal
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item.get("curadoria"), "pendente")
                self.assertEqual(item["uso"]["classe"], "operacional")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in {"knowledge/operacao/devops-sre.md", "knowledge/processos/handoff.md", "knowledge/processos/metricas-software-house.md", "knowledge/processos/reducao-de-aprovacoes.md", "knowledge/seguranca/supply-chain.md", "knowledge/seguranca/isolamento-clientes.md", "knowledge/operacao/hospedagem-por-cliente.md", "knowledge/processos/fluxos/triagem.md", "knowledge/processos/fluxos/manutencao-evolucao.md", "knowledge/processos/fluxo-entre-agentes.md"}:  # lote 57 retrospectivo;
                    for campo in ("maturidade", "proprietario", "revisado_em", "revisar_em_dias"):
                        self.assertNotIn(campo, item)


if __name__ == "__main__":
    unittest.main()
