"""VTX-300 lote 54: curadoria somente com evidência formal por registro."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-54-curadoria-evidencia-formal-2026-12-16.md"
)

PROMOVIDOS = {
    "knowledge/operacao/devops-sre.md": "VTX-231",
    "knowledge/gestao/estimativas.md": "VTX-248",
    "knowledge/operacao/contas-e-acessos.md": "VTX-281",
    "knowledge/seguranca/auditoria-de-acessos.md": "VTX-293",
    "knowledge/engenharia/padroes-de-projeto-ddd.md": "VTX-016",
    "knowledge/ferramentas/ci-cd/github-actions.md": "VTX-101",
    "knowledge/processos/evals-agentes.md": "VTX-254",
}
EXCLUSOES_F13 = (
    "knowledge/engenharia/bim/versionamento-ifc.md",
    "knowledge/engenharia/ia/funcoes-de-dominio.md",
)


class TestVtx300Lote54(unittest.TestCase):
    def test_sete_registros_curados_com_evidencia_formal(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertEqual(len(PROMOVIDOS), 7)
        for caminho, tarefa in PROMOVIDOS.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertNotIn("curadoria", item)
                self.assertEqual(item["maturidade"], "experimental")
                self.assertEqual(item["proprietario"], "agente-orquestrador")
                self.assertEqual(item["revisado_em"], "2026-12-16")
                self.assertIn(item["revisar_em_dias"], (30, 90))
                self.assertIn(tarefa, item["evidencia"])
                self.assertIn("lote 54", item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
        for caminho in EXCLUSOES_F13:
            self.assertEqual(registros[caminho].get("curadoria"), "pendente")

    def test_contagens_e_pendencia_restante_nomeada(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = catalogo["documentos"]
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        completos = [x for x in documentos if x.get("curadoria") != "pendente"]
        self.assertEqual(
            (len(documentos), len(completos), len(pendentes)), (142, 131, 11)
        )
        for item in pendentes:
            for campo in (
                "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
            ):
                self.assertNotIn(campo, item, item["caminho"])
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "133 registros, 42 completos, 91 pendentes, 0 sem registro",
            "VTX-300 segue **parcial/em andamento**",
            "recursos.yaml` não foi tocado",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("lote 54", indice)
        self.assertIn(
            "vtx-300-lote-54-curadoria-evidencia-formal-2026-12-16.md", indice
        )


if __name__ == "__main__":
    unittest.main()
