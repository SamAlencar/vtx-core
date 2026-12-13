"""VTX-010: valida handoff e documenta o estado real do merge."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestFluxoEntreAgentes(unittest.TestCase):
    def test_fluxo_cobre_handoff_qa_e_revisao_autenticada(self):
        texto = (ROOT / "knowledge/processos/fluxo-entre-agentes.md").read_text(encoding="utf-8")
        for trecho in (
            "Passagem por artefato",
            "Definition of Ready",
            "Definition of Done",
            "QA verifica",
            "review autenticado",
            "identidade diferente do autor",
            "nenhum agente contorna essa pendência com merge manual",
        ):
            self.assertIn(trecho.lower(), texto.lower())

    def test_porta_de_producao_nao_afirma_auto_merge_ativo(self):
        texto = (ROOT / "knowledge/processos/porta-para-producao.md").read_text(encoding="utf-8")
        self.assertIn("allow_auto_merge=false", texto)
        self.assertIn("main.protected=false", texto)
        self.assertIn("VTX-250", texto)
        self.assertIn("não comprova identidade do revisor", texto)
        self.assertIn("agentes não executam merge manual", texto.lower())
        self.assertIn("permanece aberto", texto.lower())
        self.assertNotIn("aval do samuel delegado ao tzu", texto.lower())


if __name__ == "__main__":
    unittest.main()
