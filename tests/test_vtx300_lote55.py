"""VTX-300 lote 55: curadoria somente com evidência formal por registro."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-55-curadoria-evidencia-formal-2026-12-16.md"
)

PROMOVIDOS = {
    "knowledge/processos/handoff.md": "VTX-253",
    "knowledge/processos/operacao-de-agentes.md": "VTX-013",
    "knowledge/operacao/suporte-e-sla.md": "VTX-232",
    "knowledge/processos/scrum-kanban-agentes.md": "VTX-012",
    "knowledge/processos/engenharia-de-requisitos.md": "VTX-011",
    "knowledge/engenharia/arquitetura-de-software.md": "VTX-015",
    "knowledge/engenharia/git-e-ci-cd.md": "VTX-019",
    "knowledge/operacao/incidentes.md": "VTX-258",
    "knowledge/ferramentas/versoes-pinadas.md": "VTX-276",
}
EXCLUSOES_ESCOPO = (
    "knowledge/engenharia/bim/versionamento-ifc.md",
    "knowledge/engenharia/ia/funcoes-de-dominio.md",
    "knowledge/ferramentas/avaliacoes/graphify.md",
    "knowledge/ferramentas/piloto-trail-code.md",
    "knowledge/projetos-internos/plataforma-acompanhamento.md",
    "knowledge/tecnologia/competencias-especializadas.md",
)


class TestVtx300Lote55(unittest.TestCase):
    def test_nove_registros_curados_com_evidencia_formal(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        self.assertEqual(len(PROMOVIDOS), 9)
        for caminho, tarefa in PROMOVIDOS.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertNotIn("curadoria", item)
                self.assertEqual(item["maturidade"], "experimental")
                self.assertEqual(item["proprietario"], "agente-orquestrador")
                self.assertEqual(item["revisado_em"], "2026-12-16")
                self.assertIn(item["revisar_em_dias"], (30, 90))
                self.assertIn(tarefa, item["evidencia"])
                self.assertIn("lote 55", item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
        for caminho in EXCLUSOES_ESCOPO:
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
            "133 registros, 51 completos, 82 pendentes, 0 sem registro",
            "VTX-300 segue **parcial/em andamento**",
            "recursos.yaml` não foi tocado",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("lote 55", indice)
        self.assertIn(
            "vtx-300-lote-55-curadoria-evidencia-formal-2026-12-16.md", indice
        )


if __name__ == "__main__":
    unittest.main()
