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

    def test_baseline_inicial_registra_cinco_entregas_sem_dupla_contagem(self):
        for trecho in (
            "VTX-086, VTX-087, VTX-088, VTX-115 e VTX-089",
            "Pedidos A2 específicos por entrega:** 0/5",
            "1 pedido e 1 aprovação",
            "`A2-2026-001`",
            "cinco vínculos, mas apenas um ID/ato de autorização",
            "Revisões independentes:** 6/6 PRs",
            "APROVADO",
            "oportunidades evitáveis ficam como não medidos",
            "não inferir histórico retroativo",
        ):
            self.assertIn(trecho, self.texto)
        evidencia = RAIZ / "docs" / "evidencias" / "vtx-286-baseline-aprovacoes-2026-12-15.md"
        self.assertTrue(evidencia.is_file())
        texto = evidencia.read_text(encoding="utf-8")
        for tarefa in ("VTX-086", "VTX-087", "VTX-088", "VTX-115", "VTX-089"):
            self.assertIn(tarefa, texto)
        self.assertIn("6/6", texto)
        self.assertIn("A2-2026-001", texto)


if __name__ == "__main__":
    unittest.main()
