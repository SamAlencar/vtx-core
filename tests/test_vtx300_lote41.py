"""VTX-300 lote 41: reconcilia a classe da matriz com o catálogo."""

import csv
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
MATRIZ = (
    ROOT
    / "docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv"
)
CLASSES = {"operacional", "desenvolvimento", "historico"}


class TestVtx300Lote41(unittest.TestCase):
    def test_classe_da_matriz_corresponde_ao_uso_do_catalogo(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = {
            item["caminho"]: item for item in catalogo["documentos"]
        }

        with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.DictReader(arquivo))

        self.assertEqual(len(linhas), 104)
        caminhos = [linha["caminho"] for linha in linhas]
        self.assertEqual(len(caminhos), len(set(caminhos)))

        for linha in linhas:
            caminho = linha["caminho"]
            with self.subTest(caminho=caminho):
                self.assertIn(caminho, documentos)
                self.assertIn(linha["classe"], CLASSES)
                uso = documentos[caminho].get("uso")
                self.assertIsInstance(uso, dict)
                self.assertEqual(uso.get("classe"), linha["classe"])


if __name__ == "__main__":
    unittest.main()
