"""VTX-300 lote 57: evidência retrospectiva verificável (A2-2026-003)."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-57-evidencia-retrospectiva-2026-12-16.md"
)

# caminho -> (origem citável, teste existente referenciado)
PROMOVIDOS = {
    "knowledge/processos/cartao-de-partida.md": (
        "PR #254",
        "tests/test_contexto_agente.py",
    ),
    "knowledge/processos/metricas-software-house.md": (
        "PR #150",
        "tests/test_pp4.py",
    ),
    "knowledge/processos/reducao-de-aprovacoes.md": (
        "PR #150",
        "tests/test_pp4.py",
    ),
    "knowledge/processos/topologia-de-agentes.md": (
        "PR #29",
        "tests/test_agents_md.py",
    ),
    "knowledge/seguranca/isolamento-clientes.md": (
        "PR #22",
        "tests/test_isolamento_clientes.py",
    ),
    "knowledge/tecnologia/stack-de-referencia.md": (
        "PR #52",
        "tests/test_stack_referencia.py",
    ),
    "knowledge/templates/retrospectiva.md": (
        "PR #60",
        "tests/test_retrospectiva.py",
    ),
    "knowledge/seguranca/desenvolvimento-seguro.md": (
        "PR #22",
        "tests/test_isolamento_clientes.py",
    ),
    "knowledge/seguranca/auditoria-de-skills.md": (
        "dbc4a9219ca80b22be35bce61fb76b4a1ef26849",
        "tests/test_instrucoes_governanca.py",
    ),
    "knowledge/seguranca/supply-chain.md": (
        "PR #127",
        "tests/test_supply_chain.py",
    ),
}
EXCLUSOES_ESCOPO = (
    "knowledge/engenharia/bim/versionamento-ifc.md",
    "knowledge/engenharia/ia/funcoes-de-dominio.md",
    "knowledge/ferramentas/avaliacoes/graphify.md",
    "knowledge/ferramentas/piloto-trail-code.md",
    "knowledge/projetos-internos/plataforma-acompanhamento.md",
    "knowledge/tecnologia/competencias-especializadas.md",
)


class TestVtx300Lote57(unittest.TestCase):
    def test_dez_registros_curados_com_evidencia_retrospectiva(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        texto_evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertEqual(len(PROMOVIDOS), 10)
        for caminho, (origem, teste) in PROMOVIDOS.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertNotIn("curadoria", item)
                self.assertEqual(item["maturidade"], "experimental")
                self.assertEqual(item["proprietario"], "agente-orquestrador")
                self.assertEqual(item["revisado_em"], "2026-12-16")
                self.assertEqual(item["revisar_em_dias"], 30)
                self.assertIn("A2-2026-003", item["evidencia"])
                self.assertIn(origem, item["evidencia"])
                self.assertIn(teste, item["evidencia"])
                self.assertIn("lote 57", item["evidencia"])
                self.assertIn("limite:", item["evidencia"])
                # documento, teste existente e evidência do lote citáveis
                self.assertTrue((ROOT / caminho).is_file(), caminho)
                self.assertTrue((ROOT / teste).is_file(), teste)
                self.assertIn(caminho, texto_evidencia)
                self.assertIn(teste, texto_evidencia)
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
        for caminho in EXCLUSOES_ESCOPO:
            self.assertEqual(registros[caminho].get("curadoria"), "pendente")

    def test_contagens_decisao_e_pendencia_restante_nomeada(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = catalogo["documentos"]
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        completos = [x for x in documentos if x.get("curadoria") != "pendente"]
        self.assertEqual(
            (len(documentos), len(completos), len(pendentes)), (140, 129, 11)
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
            "134 registros, 64 completos, 70 pendentes, 0 sem registro",
            "VTX-300 segue **parcial/em andamento**",
            "recursos.yaml` não foi tocado",
            "Produtor não mescla",
            "A2-2026-003",
        ):
            self.assertIn(trecho, texto)
        decisoes = yaml.safe_load(
            (ROOT / "backlog/decisoes.yaml").read_text(encoding="utf-8")
        )
        ids = [d["id"] for d in decisoes["decisoes"]]
        self.assertIn("A2-2026-003", ids)
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("lote 57", indice)
        self.assertIn(
            "vtx-300-lote-57-evidencia-retrospectiva-2026-12-16.md", indice
        )


if __name__ == "__main__":
    unittest.main()
