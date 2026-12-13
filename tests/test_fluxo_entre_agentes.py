"""VTX-010: valida o SOP e a regra de integração automática."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestFluxoEntreAgentes(unittest.TestCase):
    def test_fluxo_cobre_handoff_qa_revisao_e_auto_merge(self):
        texto = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")
        for trecho in (
            "Passagem por artefato",
            "Definition of Ready",
            "Definition of Done",
            "QA verifica",
            "GitHub App tzu-vtx",
            "merge automático",
            "nenhum agente faz merge manual",
        ):
            self.assertIn(trecho.lower(), texto.lower())
        self.assertNotIn("aprovação de identidade diferente do autor", texto.lower())

    def test_porta_de_producao_proibe_merge_manual(self):
        texto = (ROOT / "knowledge/processos/porta-para-producao.md").read_text(encoding="utf-8")
        self.assertIn("GitHub App tzu-vtx", texto)
        self.assertIn("auto-merge", texto)
        self.assertIn("nenhum agente deve executar merge manual", texto.lower())
        self.assertIn("scripts/mesclar_pr.sh", texto)
        self.assertIn("permanece legado", texto)
        self.assertNotIn("só então chama gh pr merge", texto)
        self.assertIn("A2", texto)


if __name__ == "__main__":
    unittest.main()
