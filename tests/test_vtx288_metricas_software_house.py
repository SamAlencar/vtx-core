"""Contrato documental da VTX-288 — métricas operacionais."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/processos/metricas-software-house.md"


class TestVTX288MetricasSoftwareHouse(unittest.TestCase):
    def test_quatro_indicadores_com_contrato_minimo(self):
        conteudo = DOC.read_text(encoding="utf-8")
        for identificador, nome in (
            ("M1", "Tempo de ciclo"),
            ("M2", "Falha evitável de CI"),
            ("M3", "Custo variável por entrega"),
            ("M4", "Capacidade operacional"),
        ):
            with self.subTest(indicador=identificador):
                self.assertIn(f"### {identificador} — {nome}", conteudo)
        for requisito in (
            "Fórmula:",
            "Fonte:",
            "Janela:",
            "Responsável funcional:",
            "Baseline:",
            "Limiar de ação",
            "N/D",
            "VTX-254",
            "Limites e distinções",
        ):
            with self.subTest(requisito=requisito):
                self.assertIn(requisito, conteudo)

    def test_nao_confunde_proxy_com_baseline(self):
        conteudo = DOC.read_text(encoding="utf-8")
        self.assertIn("0,23 h", conteudo)
        self.assertIn("proxy", conteudo)
        self.assertIn("não mede ciclo completo", conteudo)
        self.assertIn("não prova", conteudo.lower())


if __name__ == "__main__":
    unittest.main()
