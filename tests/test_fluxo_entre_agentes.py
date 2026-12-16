"""VTX-010: valida handoff e o SOP de integração em duas fases."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestFluxoEntreAgentes(unittest.TestCase):
    def test_fluxo_cobre_handoff_qa_e_duas_fases(self):
        texto = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")
        for trecho in (
            "Passagem por artefato",
            "Definition of Ready",
            "Definition of Done",
            "QA verifica",
            "fase atual",
            "desenvolvimento excepcional do repositório-base",
            "fase futura",
            "operação com clientes",
            "verificador autorizado",
            "produtor não integra o próprio PR",
            "VTX-227",
            "meta futura",
        ):
            self.assertIn(trecho.lower(), texto.lower())
        self.assertNotIn("nenhum agente executa merge manual", texto.lower())
        self.assertNotIn("permanece aberto até configuração", texto.lower())

    def test_porta_de_producao_duas_fases_e_estado_real(self):
        texto = (ROOT / "knowledge/processos/porta-para-producao.md").read_text(encoding="utf-8")
        self.assertIn("allow_auto_merge=false", texto)
        self.assertIn("main.protected=true", texto)
        self.assertIn("29515867", texto)
        self.assertIn("required_approving_review_count=0", texto)
        self.assertIn("required_review_thread_resolution=false", texto)
        self.assertIn("ci-required", texto)
        self.assertNotIn("rulesets=[]", texto)
        self.assertNotIn("proteção desabilitada", texto.lower())
        self.assertIn("VTX-250", texto)
        self.assertIn("VTX-227", texto)
        self.assertIn("fase atual", texto.lower())
        self.assertIn("fase futura", texto.lower())
        self.assertIn("verificador autorizado", texto.lower())
        self.assertNotIn("não executam merge manual", texto.lower())
        self.assertNotIn("permanece aberto", texto.lower())
        self.assertNotIn("\ufffd", texto)


    def test_plano_vtx250_registra_estado_parcial_sem_inferir_push_bloqueado(self):
        texto = (ROOT / "docs/planos/2026-12-13-vtx-250.md").read_text(encoding="utf-8")
        self.assertIn("ruleset 29515867", texto)
        self.assertIn("required_approving_review_count=0", texto)
        self.assertIn("required_review_thread_resolution=false", texto)
        self.assertIn("recusa de push direto não foi ensaiada", texto)
        self.assertIn("VTX-250 permanece parcial", texto)

if __name__ == "__main__":
    unittest.main()
