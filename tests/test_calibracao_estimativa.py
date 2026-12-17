"""VTX-030: calibração da estimativa do incremento 1 do med-hub (erro ≤ 30%)."""
from __future__ import annotations

import sys
import unittest
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from calibracao_estimativa import avaliar, estado_do_backlog, faixa_calibrada

INICIO = date(2026, 12, 11)  # respondido_em do A2 da VTX-197


class TestFaixaCalibrada(unittest.TestCase):
    def test_faixa_da_estimativa_registrada(self):
        # 16/1,3 ≤ real ≤ 16/0,7, em dias inteiros.
        self.assertEqual(faixa_calibrada(16), (13, 22))

    def test_entrada_invalida_falha_fechado(self):
        for estimado, tolerancia in ((0, 0.30), (-1, 0.30), (16, 0), (16, 1), (16, 1.5)):
            with self.assertRaises(ValueError):
                faixa_calibrada(estimado, tolerancia)


class TestAvaliar(unittest.TestCase):
    def test_pendente_dentro_da_janela(self):
        r = avaliar(16, INICIO, date(2026, 12, 15))
        self.assertEqual(r["status"], "pendente")
        self.assertEqual(r["dias_decorridos"], 4)
        self.assertEqual(r["data_prevista"], "2026-12-27")
        self.assertEqual(r["janela_calibrada"]["aceite_entre"], ["2026-12-24", "2027-01-02"])
        self.assertIsNone(r["erro"])

    def test_calibrada_nos_extremos_da_faixa(self):
        for aceite, real in ((date(2026, 12, 24), 13), (date(2027, 1, 2), 22)):
            r = avaliar(16, INICIO, aceite, aceite)
            self.assertEqual(r["status"], "calibrada")
            self.assertEqual(r["dias_reais"], real)
            self.assertLessEqual(r["erro"], 0.30)

    def test_fora_da_faixa_antes_e_depois(self):
        cedo = avaliar(16, INICIO, date(2026, 12, 23), date(2026, 12, 23))
        tarde = avaliar(16, INICIO, date(2027, 1, 3), date(2027, 1, 3))
        self.assertEqual(cedo["status"], "fora_da_faixa")
        self.assertGreater(cedo["erro"], 0.30)
        self.assertEqual(tarde["status"], "fora_da_faixa")
        self.assertGreater(tarde["erro"], 0.30)

    def test_vencida_sem_aceite(self):
        # Em 2027-01-03 já são 23 dias: mesmo aceitando nesse dia, o erro
        # seria 7/23 ≈ 30,4% > 30%; a calibração está reprovada, não pendente.
        r = avaliar(16, INICIO, date(2027, 1, 3))
        self.assertEqual(r["status"], "vencida_sem_aceite")
        self.assertEqual(r["dias_decorridos"], 23)

    def test_aceite_no_mesmo_dia_do_a2(self):
        r = avaliar(16, INICIO, INICIO, INICIO)
        self.assertEqual(r["status"], "fora_da_faixa")
        self.assertEqual(r["dias_reais"], 0)
        self.assertIsNone(r["erro"])

    def test_datas_invalidas_falham_fechado(self):
        with self.assertRaises(ValueError):
            avaliar(16, INICIO, date(2026, 12, 10))
        with self.assertRaises(ValueError):
            avaliar(16, INICIO, date(2026, 12, 15), date(2026, 12, 10))
        with self.assertRaises(ValueError):
            avaliar(16, INICIO, date(2026, 12, 15), date(2026, 12, 20))


class TestEstadoDoBacklog(unittest.TestCase):
    def test_estado_registrado_em_2026_12_15(self):
        r = estado_do_backlog(str(RAIZ / "backlog"), date(2026, 12, 15), None, 16)
        self.assertEqual(r["inicio_a2"], "2026-12-11")
        self.assertEqual(r["status"], "pendente")
        self.assertFalse(r["incremento_aceito"])
        self.assertEqual(set(r["historias_incremento"]), {"VTX-245", "VTX-246", "VTX-247"})
        # Sem --aceite, conclusão de história não vira aceite inferido.
        self.assertIsNone(r["aceite"])

    def test_documento_registra_acompanhamento_sem_reestimar(self):
        texto = (RAIZ / "knowledge/gestao/estimativas.md").read_text(encoding="utf-8")
        for trecho in (
            "Acompanhamento em 17/12/2026",
            "Decorridos em 17/12/2026",
            "Nenhum aceite de incremento registrado",
            "166,7%",
            "PR #5 mesclado",
            "estimativa congelada",
            "24/12/2026 a 02/01/2027",
            "calibracao_estimativa.py",
            "parcial nomeada",
        ):
            self.assertIn(trecho, texto)

    def test_estado_em_2026_12_17_permanece_pendente_sem_aceite(self):
        r = estado_do_backlog(str(RAIZ / "backlog"), date(2026, 12, 17), None, 16)
        self.assertEqual(r["inicio_a2"], "2026-12-11")
        self.assertEqual(r["dias_decorridos"], 6)
        self.assertEqual(r["status"], "pendente")
        self.assertFalse(r["incremento_aceito"])
        self.assertIsNone(r["aceite"])
        self.assertIsNone(r["erro"])

    def test_evidencia_nao_confunde_merge_do_qa_com_aceite(self):
        texto = (RAIZ / "docs/evidencias/vtx-030-calibracao-2026-12-15.md").read_text(encoding="utf-8")
        self.assertIn("PR #5 mesclado", texto)
        self.assertIn("Nenhum aceite de Samuel", texto)
        self.assertIn("bloqueio", texto.lower())



if __name__ == "__main__":
    unittest.main()
