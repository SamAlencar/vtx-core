"""VTX-286: contrato documental de agrupamento sem enfraquecer A2 ou review independente."""

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge" / "processos" / "governanca-e-aprovacoes.md"


class TestAgrupamentoAprovacoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")

    def test_metricas_separam_pedidos_aprovacoes_e_review(self):
        self.assertIn("Pedidos A2 apresentados", self.texto)
        self.assertIn("Aprovações A2 recebidas", self.texto)
        self.assertIn("IDs distintos", self.texto)
        self.assertIn("Revisão independente", self.texto)
        self.assertIn("não entra na contagem de aprovações A2", self.texto)

    def test_lote_reversivel_nao_agrega_autorizacoes_a2(self):
        self.assertIn("Operações A0/A1 relacionadas", self.texto)
        self.assertIn("cada ação deve permanecer itemizada", self.texto)
        self.assertIn("uma aprovação genérica do lote não autoriza ações distintas", self.texto)
        self.assertIn("Silêncio continua sem ser aprovação", self.texto)

    def test_preserva_limites_a2_e_revisao_independente(self):
        for trecho in (
            "Dinheiro:",
            "Produção e publicação:",
            "Comunicação externa:",
            "Dados pessoais e LGPD:",
            "O aval delegado ao Tzu cobre o merge de PRs",
            "não cobre deploy em produção, dinheiro e gasto, comunicação externa/clientes nem dados pessoais",
            "O autor (Sys) não pede aprovação ao Samuel",
        ):
            self.assertIn(trecho, self.texto)
        self.assertIn("pessoa distinta do autor", self.texto)

    def test_baseline_futuro_nao_inventa_historico(self):
        self.assertIn("cinco próximas entregas concluídas", self.texto)
        self.assertIn("não inferir valores retroativos", self.texto)


if __name__ == "__main__":
    unittest.main()
