"""VTX-196: incremento 1 interno do med-hub, com prazo e teto de esforço."""
from __future__ import annotations

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PLANO = RAIZ / "projects/med-hub/docs/plano.md"
README = RAIZ / "projects/med-hub/README.md"


@unittest.skipUnless(
    PLANO.is_file(),
    "plano migrado em 2026-12-19 (VTX-187) para o repositório privado "
    "SamAlencar/4medco-med-hub; conteúdo conferido lá e no manifesto",
)
class TestMedHubPlano(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(PLANO.is_file(), "falta projects/med-hub/docs/plano.md")
        self.plano = PLANO.read_text(encoding="utf-8")

    def test_recorte_hu_01_02_04(self):
        for hu in ("HU-01", "HU-02", "HU-04"):
            self.assertIn(hu, self.plano)
        self.assertIn("indispensável ao pipeline", self.plano.lower())

    def test_prazo_e_teto(self):
        for trecho in ("semana 10", "31/01/2027", "âncora", "1,5 h"):
            self.assertIn(trecho, self.plano)

    def test_fora_do_incremento_com_a2(self):
        self.assertRegex(self.plano, r"[Ii]ncrementos 5 e 6")
        self.assertIn("A2", self.plano)

    def test_publicacao_e_pagamento(self):
        for trecho in ("não publicar", "autorização por escrito", "não há pagamento"):
            self.assertIn(trecho, self.plano.lower())

    def test_riscos_do_recorte(self):
        for trecho in ("modelo falso", "sintéticos", "Vercel Hobby"):
            self.assertIn(trecho, self.plano)

    def test_readme_aponta_plano_e_sem_pagamento(self):
        readme = README.read_text(encoding="utf-8")
        self.assertIn("docs/plano.md", readme)
        self.assertIn("não há pagamento", readme.lower())


if __name__ == "__main__":
    unittest.main()
