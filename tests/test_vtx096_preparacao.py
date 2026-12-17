import json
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
        cls.evidencia_preparacao = (
            ROOT
            / "docs"
            / "evidencias"
            / "vtx-096-teste-negativo-preparacao-2026-12-17.md"
        ).read_text(encoding="utf-8")
        cls.evidencia_fechamento = (
            ROOT
            / "docs"
            / "evidencias"
            / "vtx-096-publicacao-protegida-2026-12-17.md"
        ).read_text(encoding="utf-8")

    def test_mestre_concluido_com_evidencia(self):
        trecho = self.mestre.split("- id: VTX-096", 1)[1].split("- id:", 1)[0]
        self.assertIn("status: concluído", trecho)
        self.assertIn("Parcial nomeada em 2026-12-17", trecho)
        self.assertIn("PR #19", trecho)
        self.assertIn("3954fb9b", trecho)
        self.assertIn("Concluída com evidência em 2026-12-17", trecho)
        self.assertIn("A2-2026-008", trecho)
        self.assertIn("vtx-acompanhamento-interno", trecho)
        self.assertIn("df478f1b-ef9c-4112-b141-4e5d83572b12", trecho)
        self.assertIn("06e740ce0f66f203abe213e03a92ceb8bce7f46c", trecho)
        self.assertIn("Teste negativo sem login/cookies", trecho)
        self.assertIn("302", trecho)

    def test_diario_uma_entrada_concluida(self):
        self.assertEqual(self.diario.count("- id: VTX-096"), 1)
        trecho = self.diario.split("- id: VTX-096", 1)[1].split(
            "- id: VTX-300", 1
        )[0]
        self.assertIn('status: "concluído"', trecho)
        self.assertIn("Concluída com evidência em 2026-12-17", trecho)
        self.assertIn("verificar_acesso.py", trecho)
        self.assertIn("12130", trecho)
        self.assertIn("db1ca799-c738-456b-8ac6-640a6bf0849e", trecho)
        self.assertIn("1f855f0c-6e55-49b0-a2d1-027eefb2ce15", trecho)
        self.assertIn("2026-12-17T09:25:58Z", trecho)
        self.assertIn("sem login = bloqueio", trecho)
        self.assertNotIn("segue parcial nomeada em andamento", trecho)

    def test_evidencia_preparacao_preservada(self):
        self.assertIn(
            "Parcial nomeada, não concluída", self.evidencia_preparacao
        )
        self.assertIn("Declaração de reuso", self.evidencia_preparacao)
        self.assertIn("50011030842", self.evidencia_preparacao)

    def test_evidencia_fechamento_aceite_e_reuso(self):
        for trecho in (
            "Concluída com evidência",
            "A2-2026-008",
            "335964b1-d3d3-413a-acbd-dae0898556a3",
            "12130",
            "1423327927",
            "105219321",
            "db1ca799-c738-456b-8ac6-640a6bf0849e",
            "1f855f0c-6e55-49b0-a2d1-027eefb2ce15",
            "df478f1b-ef9c-4112-b141-4e5d83572b12",
            "2026-12-17T09:25:58Z",
            "09:28Z",
            "https://vtx-acompanhamento-interno.pages.dev",
            "sem login = bloqueio",
            "Sem backend",
            "Declaração de reuso",
            "Produtor não mescla nem revisa o",
        ):
            self.assertIn(trecho, self.evidencia_fechamento)

    def test_frequencia_do_produtor_registrada(self):
        linhas = (
            ROOT / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        ids = [registro["id"] for registro in registros]
        self.assertEqual(
            ids.count("2026-12-17-vtx-096-produtor-fechamento"), 1
        )


if __name__ == "__main__":
    unittest.main()
