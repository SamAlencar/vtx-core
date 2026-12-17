import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Vtx096PreparacaoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mestre = (ROOT / "backlog" / "projeto.yaml").read_text(
            encoding="utf-8"
        )
        cls.diario = (ROOT / "backlog" / "2026-12-17.yaml").read_text(
            encoding="utf-8"
        )
        cls.evidencia = (
            ROOT
            / "docs"
            / "evidencias"
            / "vtx-096-teste-negativo-preparacao-2026-12-17.md"
        ).read_text(encoding="utf-8")

    def test_mestre_parcial_em_andamento(self):
        trecho = self.mestre.split("- id: VTX-096", 1)[1].split("- id:", 1)[0]
        self.assertIn("status: em andamento", trecho)
        self.assertIn("Parcial nomeada em 2026-12-17", trecho)
        self.assertIn("PR #19", trecho)
        self.assertIn("3954fb9b", trecho)
        self.assertIn("dono Samuel", trecho)

    def test_diario_uma_entrada_parcial(self):
        self.assertEqual(self.diario.count("- id: VTX-096"), 1)
        trecho = self.diario.split("- id: VTX-096", 1)[1]
        self.assertIn('status: "em andamento"', trecho)
        self.assertIn("Parcial nomeada (não concluída)", trecho)
        self.assertIn("nenhuma escrita na", trecho)
        self.assertIn("verificar_acesso.py", trecho)

    def test_evidencia_reuso_e_limites(self):
        self.assertIn("Parcial nomeada, não concluída", self.evidencia)
        self.assertIn("Declaração de reuso", self.evidencia)
        self.assertIn("50011030842", self.evidencia)
        self.assertIn("Dono: Samuel", self.evidencia)
        self.assertIn("nenhuma escrita na Cloudflare", self.evidencia)


if __name__ == "__main__":
    unittest.main()
