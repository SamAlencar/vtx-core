"""VTX-300 lote 64: evidência retrospectiva verificável (A2-2026-003)."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-64-evidencia-retrospectiva-2026-12-16.md"
)

PROMOVIDO = "knowledge/processos/fluxo-entre-agentes.md"
EXCLUSOES_ESCOPO = (
    "knowledge/engenharia/bim/versionamento-ifc.md",
    "knowledge/engenharia/ia/funcoes-de-dominio.md",
    "knowledge/ferramentas/avaliacoes/graphify.md",
    "knowledge/ferramentas/piloto-trail-code.md",
    "knowledge/projetos-internos/plataforma-acompanhamento.md",
    "knowledge/tecnologia/competencias-especializadas.md",
)
NAO_CONCLUIDAS = (
    "knowledge/operacao/backup-e-restauracao.md",
    "knowledge/seguranca/sandbox-codigo-ia.md",
    "knowledge/operacao/contas-de-servico.md",
    "knowledge/engenharia/golden-paths.md",
    "knowledge/seguranca/lgpd-compliance.md",
)


class TestVtx300Lote64(unittest.TestCase):
    def test_registro_curado_com_evidencia_retrospectiva(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        texto_evidencia = EVIDENCIA.read_text(encoding="utf-8")
        item = registros[PROMOVIDO]
        self.assertNotIn("curadoria", item)
        self.assertEqual(item["maturidade"], "experimental")
        self.assertEqual(item["proprietario"], "agente-orquestrador")
        self.assertEqual(item["revisado_em"], "2026-12-16")
        self.assertEqual(item["revisar_em_dias"], 30)
        for trecho in (
            "A2-2026-003",
            "PR #220",
            "661e96a",
            "VTX-010",
            "PR #611",
            "bc0ce56c",
            "tests/test_fluxo_entre_agentes.py",
            "lote 64",
            "limite:",
        ):
            self.assertIn(trecho, item["evidencia"])
        self.assertTrue((ROOT / PROMOVIDO).is_file())
        self.assertTrue((ROOT / "tests/test_fluxo_entre_agentes.py").is_file())
        self.assertIn(
            "tests/test_fluxo_entre_agentes.py", item["referencias"]
        )
        self.assertIn(PROMOVIDO, texto_evidencia)
        for referencia in item["referencias"]:
            self.assertTrue((ROOT / referencia).is_file(), referencia)
        # VTX-010 concluída no mestre é o fato que desbloqueou o registro.
        mestre = yaml.safe_load(
            (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefas = {t["id"]: t for t in mestre["tarefas"]}
        self.assertEqual(tarefas["VTX-010"]["status"], "concluído")
        for caminho in EXCLUSOES_ESCOPO + NAO_CONCLUIDAS:
            self.assertEqual(registros[caminho].get("curadoria"), "pendente")

    def test_contagens_decisao_e_pendencia_restante_nomeada(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = catalogo["documentos"]
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        completos = [x for x in documentos if x.get("curadoria") != "pendente"]
        self.assertEqual(
            (len(documentos), len(completos), len(pendentes)), (142, 131, 11)
        )
        self.assertEqual(
            {x["caminho"] for x in pendentes},
            set(EXCLUSOES_ESCOPO + NAO_CONCLUIDAS),
        )
        for item in pendentes:
            for campo in (
                "maturidade",
                "proprietario",
                "revisado_em",
                "revisar_em_dias",
            ):
                self.assertNotIn(campo, item, item["caminho"])
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "135 registros, 124 completos, 11 pendentes, 0 sem registro",
            "VTX-300 segue **parcial/em andamento**",
            "recursos.yaml` não foi tocado",
            "Produtor não mescla",
            "A2-2026-003",
            "Declaração de reuso",
        ):
            self.assertIn(trecho, texto)
        decisoes = yaml.safe_load(
            (ROOT / "backlog/decisoes.yaml").read_text(encoding="utf-8")
        )
        ids = [d["id"] for d in decisoes["decisoes"]]
        self.assertIn("A2-2026-003", ids)
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("lote 64", indice)
        self.assertIn(
            "vtx-300-lote-64-evidencia-retrospectiva-2026-12-16.md", indice
        )


if __name__ == "__main__":
    unittest.main()
