"""Contrato de integridade referencial da matriz VTX-300, lote 39."""

import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIZ = ROOT / "docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv"


class TestVtx300Lote39(unittest.TestCase):
    def test_matriz_tem_esquema_e_dominios_controlados(self):
        with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            self.assertEqual(
                leitor.fieldnames,
                ["caminho", "classe", "status", "referencia", "justificativa"],
            )
            linhas = list(leitor)

        self.assertEqual(len(linhas), 104)
        for indice, linha in enumerate(linhas, start=2):
            with self.subTest(linha=indice):
                self.assertIn(linha["classe"], {"operacional", "desenvolvimento"})
                self.assertIn(
                    linha["status"],
                    {"auditoria_anterior", "auditado_lote_36", "exclusao_escopo"},
                )
                self.assertTrue(linha["justificativa"].strip())
                for campo in ("caminho", "referencia"):
                    caminho = Path(linha[campo])
                    self.assertFalse(caminho.is_absolute())
                    self.assertNotIn("..", caminho.parts)

    def test_documentos_e_evidencias_referenciados_existem(self):
        with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.DictReader(arquivo))

        documentos = [linha["caminho"] for linha in linhas]
        referencias = {linha["referencia"] for linha in linhas}
        self.assertEqual(len(documentos), len(set(documentos)))
        self.assertEqual(len(referencias), 12)

        for caminho in documentos:
            with self.subTest(documento=caminho):
                self.assertTrue((ROOT / caminho).is_file(), caminho)
        for referencia in referencias:
            with self.subTest(referencia=referencia):
                self.assertTrue(referencia.startswith("docs/evidencias/"))
                self.assertTrue(referencia.endswith(".md"))
                self.assertTrue((ROOT / referencia).is_file(), referencia)


if __name__ == "__main__":
    unittest.main()
