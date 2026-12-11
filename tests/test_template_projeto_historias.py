"""VTX-060: PRD e plano de testes do cliente seguem o modelo de história (VTX-034)."""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MODELO = RAIZ / "knowledge/templates/historia-de-usuario.md"
PRDS = [
    RAIZ / f"templates/{t}/docs/produto/PRD.md" for t in ("projeto", "site", "web-next")
]
PLANOS = [
    RAIZ / f"templates/{t}/testes/plano.md"
    for t in ("projeto", "site", "web-next", "api")
]


def _campos(texto: str) -> set[str]:
    return set(re.findall(r"^\| ([^|]+?) \| ", texto, re.MULTILINE)) - {"Campo"}


class TestTemplateProjetoHistorias(unittest.TestCase):
    def test_prd_traz_o_bloco_de_historia(self):
        campos_modelo = _campos(MODELO.read_text(encoding="utf-8"))
        for prd in PRDS:
            texto = prd.read_text(encoding="utf-8")
            self.assertNotIn("VTX-033", texto, prd)
            for termo in (
                "**HU-xx",
                "# language: pt",
                "Cenário:",
                "Rastreabilidade",
                "test_huxx_",
            ):
                self.assertIn(termo, texto, prd)
            campos = _campos(texto)
            self.assertTrue(campos, prd)
            self.assertLessEqual(campos, campos_modelo, prd)
            self.assertIn("knowledge/templates/historia-de-usuario.md", texto)

    def test_prd_sem_link_relativo_para_o_vtx_core(self):
        for prd in PRDS:
            links = re.findall(r"\]\(([^)]+)\)", prd.read_text(encoding="utf-8"))
            for alvo in links:
                self.assertTrue(
                    alvo.startswith("https://") or (prd.parent / alvo).exists(), alvo
                )

    def test_plano_de_testes_liga_caso_a_historia(self):
        for plano in PLANOS:
            texto = plano.read_text(encoding="utf-8")
            self.assertIn("HU-xx", texto, plano)
            self.assertIn("test_huxx_", texto, plano)

    def test_ponteiro_sem_promessa_vencida(self):
        texto = (RAIZ / "knowledge/templates/projeto.md").read_text(encoding="utf-8")
        self.assertNotIn("continuam a fazer", texto)


if __name__ == "__main__":
    unittest.main()
