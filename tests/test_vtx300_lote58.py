"""VTX-300 lote 58: evidência retrospectiva verificável (A2-2026-003)."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-58-evidencia-retrospectiva-2026-12-16.md"
)

# caminho -> (origem citável, teste existente referenciado)
PROMOVIDOS = {
    "knowledge/processos/memoria-de-projeto.md": (
        "PR #191",
        "tests/test_validar_memoria.py",
    ),
    "knowledge/processos/versionamento-templates.md": (
        "PR #179",
        "tests/test_processo_templates.py",
    ),
    "knowledge/processos/onboarding-agente.md": (
        "PR #149",
        "tests/test_pp3.py",
    ),
    "knowledge/templates/historia-de-usuario.md": (
        "PR #69",
        "tests/test_historia_de_usuario.py",
    ),
    "knowledge/templates/relatorios.md": (
        "PR #79",
        "tests/test_relatorios.py",
    ),
    "knowledge/templates/cursor/README.md": (
        "PR #101",
        "tests/test_bootstrap_projeto.py",
    ),
    "knowledge/templates/projeto.md": (
        "PR #101",
        "tests/test_bootstrap_projeto.py",
    ),
    "knowledge/engenharia/evals-de-ambiente.md": (
        "PR #126",
        "tests/test_qualidade_exemplos.py",
    ),
    "knowledge/operacao/observabilidade.md": (
        "17c38e6bffe0bcf2fafce5051ed9ec08e4d6e686",
        "tests/test_telemetria.py",
    ),
    "knowledge/templates/memoria-projeto/README.md": (
        "PR #191",
        "tests/test_validar_memoria.py",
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
NAO_CONCLUIDAS = (
    "knowledge/processos/fluxo-entre-agentes.md",
    "knowledge/operacao/backup-e-restauracao.md",
    "knowledge/seguranca/sandbox-codigo-ia.md",
    "knowledge/operacao/contas-de-servico.md",
    "knowledge/engenharia/golden-paths.md",
)


class TestVtx300Lote58(unittest.TestCase):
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
                self.assertIn("lote 58", item["evidencia"])
                self.assertIn("limite:", item["evidencia"])
                # documento, teste existente e evidência do lote citáveis
                self.assertTrue((ROOT / caminho).is_file(), caminho)
                self.assertTrue((ROOT / teste).is_file(), teste)
                self.assertIn(caminho, texto_evidencia)
                self.assertIn(teste, texto_evidencia)
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
        for caminho in EXCLUSOES_ESCOPO + NAO_CONCLUIDAS:
            self.assertEqual(registros[caminho].get("curadoria"), "pendente")

    def test_contagens_decisao_e_pendencia_restante_nomeada(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = catalogo["documentos"]
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        completos = [x for x in documentos if x.get("curadoria") != "pendente"]
        self.assertEqual(
            (len(documentos), len(completos), len(pendentes)), (134, 122, 12)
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
            "134 registros, 74 completos, 60 pendentes, 0 sem registro",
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
        self.assertIn("lote 58", indice)
        self.assertIn(
            "vtx-300-lote-58-evidencia-retrospectiva-2026-12-16.md", indice
        )


if __name__ == "__main__":
    unittest.main()
