"""VTX-300 lote 62: evidência retrospectiva verificável (A2-2026-003)."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-62-evidencia-retrospectiva-2026-12-16.md"
)

# caminho -> (origem citável, teste existente referenciado)
PROMOVIDOS = {
    "knowledge/ferramentas/README.md": ("PR #3", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/backend/appwrite.md": ("commit f7c94d9", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/backend/firebase.md": ("commit 36b5bb1", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/backend/supabase.md": ("commit d721845", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/ci-cd/cloudflare.md": ("commit 6e178a8", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/ci-cd/docker.md": ("commit 6e178a8", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/comunicacao/google-workspace.md": ("commit 4391123", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/design/figma.md": ("commit 4391123", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/hospedagem/vercel.md": ("commit 8b67e78", "tests/test_catalogo_coringa.py"),
    "knowledge/ferramentas/ia-dev/cursor.md": ("commit 16d411d", "tests/test_catalogo_coringa.py"),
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
    "knowledge/seguranca/lgpd-compliance.md",
)


class TestVtx300Lote62(unittest.TestCase):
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
                self.assertIn("lote 62", item["evidencia"])
                self.assertIn("limite:", item["evidencia"])
                self.assertTrue((ROOT / caminho).is_file(), caminho)
                self.assertTrue((ROOT / teste).is_file(), teste)
                self.assertIn(teste, item["referencias"])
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
            (len(documentos), len(completos), len(pendentes)), (135, 123, 12)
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
            "134 registros, 114 completos, 20 pendentes, 0 sem registro",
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
        self.assertIn("lote 62", indice)
        self.assertIn(
            "vtx-300-lote-62-evidencia-retrospectiva-2026-12-16.md", indice
        )


if __name__ == "__main__":
    unittest.main()
