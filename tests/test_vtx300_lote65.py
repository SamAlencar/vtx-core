"""VTX-300 lote 65: evidência retrospectiva verificável (A2-2026-003)."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-65-evidencia-retrospectiva-2026-12-17.md"
)

PROMOVIDO = "knowledge/seguranca/lgpd-compliance.md"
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
)


class TestVtx300Lote65(unittest.TestCase):
    def test_registro_curado_com_evidencia_retrospectiva(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        texto_evidencia = EVIDENCIA.read_text(encoding="utf-8")
        item = registros[PROMOVIDO]
        self.assertNotIn("curadoria", item)
        self.assertEqual(item["maturidade"], "experimental")
        self.assertEqual(item["proprietario"], "agente-orquestrador")
        self.assertEqual(item["revisado_em"], "2026-12-17")
        self.assertEqual(item["revisar_em_dias"], 30)
        for trecho in (
            "A2-2026-003",
            "PR #63",
            "b1a28d2",
            "VTX-031",
            "PR #650",
            "b3f349da",
            "tests/test_lgpd_compliance.py",
            "lote 65",
            "limite:",
        ):
            self.assertIn(trecho, item["evidencia"])
        self.assertTrue((ROOT / PROMOVIDO).is_file())
        self.assertTrue((ROOT / "tests/test_lgpd_compliance.py").is_file())
        self.assertIn(
            "tests/test_lgpd_compliance.py", item["referencias"]
        )
        self.assertIn(PROMOVIDO, texto_evidencia)
        for referencia in item["referencias"]:
            self.assertTrue((ROOT / referencia).is_file(), referencia)
        # VTX-031 concluída no mestre é o fato que desbloqueou o registro.
        mestre = yaml.safe_load(
            (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefas = {t["id"]: t for t in mestre["tarefas"]}
        self.assertEqual(tarefas["VTX-031"]["status"], "concluído")
        self.assertEqual(tarefas["VTX-300"]["status"], "em andamento")
        for caminho in EXCLUSOES_ESCOPO + NAO_CONCLUIDAS:
            self.assertEqual(registros[caminho].get("curadoria"), "pendente")

    def test_contagens_decisao_e_pendencia_restante_nomeada(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = catalogo["documentos"]
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        completos = [x for x in documentos if x.get("curadoria") != "pendente"]
        self.assertEqual(
            (len(documentos), len(completos), len(pendentes)), (144, 134, 10)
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
            "143 registros, 133 completos, 10 pendentes, 0 sem registro",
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
        self.assertIn("lote 65", indice)
        self.assertIn(
            "vtx-300-lote-65-evidencia-retrospectiva-2026-12-17.md", indice
        )
        diario = yaml.safe_load(
            (ROOT / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-300"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "em andamento")


if __name__ == "__main__":
    unittest.main()
