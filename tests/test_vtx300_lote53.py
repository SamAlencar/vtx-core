"""VTX-300 lote 53: curadoria somente com evidência formal por registro."""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT / "knowledge/catalogo.yaml"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-53-curadoria-evidencia-formal-2026-12-16.md"
)

PROMOVIDOS = {
    "knowledge/processos/pontos-de-aprovacao.md": "VTX-064",
    "knowledge/engenharia/ia/orquestracao-llm.md": "VTX-148",
    "knowledge/engenharia/ia/medicao-tokens-byok.md": "VTX-149",
    "knowledge/seguranca/cofre-de-segredos.md": "VTX-289",
    "knowledge/seguranca/rotacao-de-segredos.md": "VTX-290",
    "knowledge/seguranca/lgpd-por-projeto.md": "VTX-291",
}
REGISTRADOS = {
    "knowledge/conformidade/ia-privacidade.md": "VTX-150",
    "knowledge/engenharia/importacao-arquivos.md": "VTX-153",
    "knowledge/engenharia/assinaturas-saas-br.md": "VTX-155",
    "knowledge/engenharia/saas-multitenant-auth.md": "VTX-156",
    "knowledge/engenharia/bim/comentarios-notificacoes.md": "VTX-157",
    "knowledge/engenharia/ia/evals.md": "VTX-163",
    "knowledge/exemplos/README.md": "VTX-268",
    "knowledge/exemplos/01-endpoint-autorizado-rls.md": "VTX-268",
    "knowledge/exemplos/02-formulario-acessivel.md": "VTX-268",
    "knowledge/exemplos/03-webhook-idempotente-job-retry.md": "VTX-268",
    "knowledge/exemplos/04-migracao-e-rollback.md": "VTX-268",
    "knowledge/exemplos/05-validacao-ifc.md": "VTX-268",
    "knowledge/processos/ambiente-agentes-nuvem.md": "VTX-062",
    "knowledge/processos/orquestracao-cursor.md": "VTX-063",
}


class TestVtx300Lote53(unittest.TestCase):
    def test_vinte_registros_curados_com_evidencia_formal(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        registros = {item["caminho"]: item for item in catalogo["documentos"]}
        esperados = {**PROMOVIDOS, **REGISTRADOS}
        self.assertEqual(len(esperados), 20)
        for caminho, tarefa in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertNotIn("curadoria", item)
                self.assertEqual(item["maturidade"], "experimental")
                self.assertEqual(item["proprietario"], "agente-orquestrador")
                self.assertEqual(item["revisado_em"], "2026-12-16")
                self.assertIn(item["revisar_em_dias"], (30, 90))
                self.assertIn(tarefa, item["evidencia"])
                self.assertIn("lote 53", item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                uso = item["uso"]
                self.assertIn(uso["classe"], ("operacional", "desenvolvimento"))
                self.assertIn(uso["carga"], ("sob_demanda", "prioritaria_enxuta"))

    def test_contagens_e_pendencia_restante_nomeada(self):
        catalogo = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))
        documentos = catalogo["documentos"]
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        completos = [x for x in documentos if x.get("curadoria") != "pendente"]
        self.assertEqual(
            (len(documentos), len(completos), len(pendentes)), (135, 123, 12)
        )
        for item in pendentes:
            for campo in (
                "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
            ):
                self.assertNotIn(campo, item, item["caminho"])
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "133 registros, 35 completos, 98 pendentes, 0 sem registro",
            "VTX-300 segue **parcial/em andamento**",
            "recursos.yaml` não foi tocado",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("lote 53", indice)
        self.assertIn(
            "vtx-300-lote-53-curadoria-evidencia-formal-2026-12-16.md", indice
        )


if __name__ == "__main__":
    unittest.main()
