"""Contrato de preservação das exclusões de escopo da VTX-300, lote 40."""

import csv
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
MATRIZ = (
    ROOT / "docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv"
)
EVIDENCIA = (
    "docs/evidencias/vtx-300-lote-36-reconciliacao-curadoria-2026-12-15.md"
)
EXCLUSOES = {
    "knowledge/engenharia/bim/versionamento-ifc.md": (
        "F13/IFC",
        "plataforma-projetos",
    ),
    "knowledge/engenharia/ia/funcoes-de-dominio.md": (
        "F13/IFC",
        "especializadas",
    ),
    "knowledge/ferramentas/avaliacoes/graphify.md": ("piloto", "Graphify"),
    "knowledge/ferramentas/piloto-trail-code.md": ("piloto", "Trail-Code"),
    "knowledge/projetos-internos/plataforma-acompanhamento.md": ("F11",),
    "knowledge/tecnologia/competencias-especializadas.md": (
        "especializadas",
        "F13",
    ),
}


class TestVtx300Lote40(unittest.TestCase):
    def test_as_seis_exclusoes_permanecem_fora_da_fila_geral(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = {
            item["caminho"]: item for item in catalogo["documentos"]
        }
        with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
            linhas = {
                linha["caminho"]: linha for linha in csv.DictReader(arquivo)
            }

        exclusoes = {
            caminho: linha
            for caminho, linha in linhas.items()
            if linha["status"] == "exclusao_escopo"
        }
        self.assertEqual(set(exclusoes), set(EXCLUSOES))
        self.assertTrue((ROOT / EVIDENCIA).is_file())

        for caminho, termos in EXCLUSOES.items():
            with self.subTest(caminho=caminho):
                self.assertIn(caminho, documentos)
                self.assertEqual(documentos[caminho].get("curadoria"), "pendente")
                linha = exclusoes[caminho]
                self.assertEqual(linha["referencia"], EVIDENCIA)
                self.assertTrue(linha["justificativa"].strip())
                for termo in termos:
                    self.assertIn(termo.casefold(), linha["justificativa"].casefold())

    def test_exclusoes_nao_sao_promovidas_ou_reclassificadas(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = {
            item["caminho"]: item for item in catalogo["documentos"]
        }
        with MATRIZ.open(encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.DictReader(arquivo))

        for caminho in EXCLUSOES:
            with self.subTest(caminho=caminho):
                self.assertEqual(documentos[caminho].get("curadoria"), "pendente")
        self.assertEqual(
            sum(linha["status"] == "exclusao_escopo" for linha in linhas),
            len(EXCLUSOES),
        )


if __name__ == "__main__":
    unittest.main()
