"""Contrato da auditoria documental do lote 25 da VTX-300."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = ROOT / "docs/evidencias/vtx-300-lote-25-auditoria-curadoria-2026-12-15.md"
CATALOGO = ROOT / "knowledge/catalogo.yaml"

DOCUMENTOS = (
    "knowledge/operacao/contas-de-servico.md",
    "knowledge/seguranca/auditoria-de-acessos.md",
    "knowledge/seguranca/cofre-de-segredos.md",
    "knowledge/processos/porta-para-producao.md",
    "knowledge/processos/governanca-e-aprovacoes.md",
    "knowledge/processos/atualizacao-dependencias.md",
    "knowledge/processos/pontos-de-aprovacao.md",
    "knowledge/processos/operacao-de-agentes.md",
    "knowledge/operacao/backup-e-restauracao.md",
    "knowledge/operacao/suporte-e-sla.md",
)


class TestVtx300Lote25(unittest.TestCase):
    def test_relatorio_registra_dez_verificacoes_e_lacunas(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        for caminho in DOCUMENTOS:
            with self.subTest(caminho=caminho):
                self.assertIn(f"`{caminho}`", texto)
        self.assertIn("Promovidos para curadoria completa: **0**", texto)
        self.assertIn("Mantidos explicitamente em `curadoria: pendente`: **10/10**", texto)
        self.assertIn("maturidade, proprietário e datas de revisão", texto)

    def test_catalogo_preserva_pendencia_dos_dez_registros(self):
        import yaml

        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        for caminho in DOCUMENTOS:
            with self.subTest(caminho=caminho):
                self.assertIn(caminho, registros)
                self.assertEqual(registros[caminho].get("curadoria"), "pendente")
                self.assertNotIn("maturidade", registros[caminho])
                self.assertNotIn("proprietario", registros[caminho])
                self.assertNotIn("revisado_em", registros[caminho])
                self.assertNotIn("revisar_em_dias", registros[caminho])


if __name__ == "__main__":
    unittest.main()
