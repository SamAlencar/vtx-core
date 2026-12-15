"""Contrato da reconciliação da fila VTX-300, lote 36."""

import csv
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = (
    ROOT / "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md"
)
MATRIZ = (
    ROOT / "docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv"
)
STATUS_VALIDOS = {"auditoria_anterior", "auditado_lote_36", "exclusao_escopo"}
MARCADORES_DE_ESCOPO = ("f13", "ifc", "piloto", "f11", "especializad")


class TestVtx300Lote36(unittest.TestCase):
    def test_matriz_cobre_exatamente_todos_os_pendentes(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        pendentes = {
            item["caminho"]
            for item in catalogo["documentos"]
            if item.get("curadoria") == "pendente"
        }
        with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.DictReader(arquivo))

        caminhos = [linha["caminho"] for linha in linhas]
        self.assertEqual(len(linhas), 104)
        self.assertEqual(len(caminhos), len(set(caminhos)))
        self.assertEqual(set(caminhos), pendentes)

        for linha in linhas:
            with self.subTest(caminho=linha["caminho"]):
                self.assertIn(linha["status"], STATUS_VALIDOS)
                self.assertTrue(linha["referencia"])
                self.assertTrue(linha["justificativa"])
                if linha["status"] == "auditoria_anterior":
                    self.assertTrue((ROOT / linha["referencia"]).is_file())
                elif linha["status"] == "auditado_lote_36":
                    self.assertEqual(
                        linha["caminho"],
                        "knowledge/seguranca/rotacao-de-segredos.md",
                    )
                    self.assertIn("cinco etapas", RELATORIO.read_text(encoding="utf-8"))
                else:
                    justificativa = linha["justificativa"].casefold()
                    self.assertTrue(
                        any(marcador in justificativa for marcador in MARCADORES_DE_ESCOPO),
                        msg=f"Justificativa de exclusão sem marcador de escopo: {justificativa}",
                    )

        contagens = {
            status: sum(linha["status"] == status for linha in linhas)
            for status in STATUS_VALIDOS
        }
        self.assertEqual(
            contagens,
            {
                "auditoria_anterior": 97,
                "auditado_lote_36": 1,
                "exclusao_escopo": 6,
            },
        )

    def test_relatorio_preserva_limites_e_contagens(self):
        texto = RELATORIO.read_text(encoding="utf-8")
        self.assertIn("104/104", texto)
        self.assertIn("**97**", texto)
        self.assertIn("**1**", texto)
        self.assertIn("**6**", texto)
        self.assertIn("**0**", texto)
        self.assertIn("110 registros; 104 pendentes; 6 completos; 0 sem registro", texto)
        self.assertIn("VTX-010 permanece parcial e fora do escopo", texto)
        self.assertIn("Produtor não mescla.", texto)


if __name__ == "__main__":
    unittest.main()
