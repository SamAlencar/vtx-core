"""VTX-030: método de estimativa de esforço e prazo, calibrado com dados do repositório."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from verificar_links import verificar

DOC = RAIZ / "knowledge/gestao/estimativas.md"
INDEX = RAIZ / "knowledge/INDEX.md"


def _texto() -> str:
    return DOC.read_text(encoding="utf-8")


class TestEstimativas(unittest.TestCase):
    def test_documento_e_indice(self):
        self.assertTrue(DOC.is_file())
        self.assertRegex(
            INDEX.read_text(encoding="utf-8"),
            r"\| 67 \| \[Estimativas e planejamento\]\(gestao/estimativas.md\) \| Gestão \|",
        )

    def test_formato_padrao(self):
        texto = _texto()
        for secao in ("## 1. Conceitos", "## 2. Metodologia", "## 3. Exemplo", "## 4. Checklist", "## 5. Fontes"):
            self.assertIn(secao, texto)

    def test_conceitos_do_metodo(self):
        lower = _texto().lower()
        for trecho in ("throughput", "cone de incerteza", "três pontos", "p85", "dias ativos", "sem story points"):
            self.assertIn(trecho, lower)

    def test_dados_medidos_no_repositorio(self):
        texto = _texto()
        for trecho in ("49%", "11,8", "24 → 117", "129 → 202", "gh pr list"):
            self.assertIn(trecho, texto)

    def test_previsao_med_hub_e_calibracao(self):
        texto = _texto()
        secao = texto.split("## 3. Exemplo", 1)[1].split("## 4.", 1)[0]
        self.assertIn("VTX-197", secao)
        self.assertIn("16 dias corridos", secao)
        self.assertIn("13 a 22", secao)
        self.assertIn("erro = |real \u2212 estimado| ÷ real", texto)
        self.assertIn("30%", secao)
        # A faixa aceita é a consequência exata da regra: 16/1,3 ≤ real ≤ 16/0,7.
        self.assertEqual((int(16 / 1.3) + 1, int(16 / 0.7)), (13, 22))

    def test_sem_precificacao(self):
        lower = _texto().lower()
        self.assertIn("fora do vtx-core", lower)
        self.assertLessEqual(lower.count("preço"), 1)

    def test_fontes_conferidas(self):
        fontes = _texto().split("## 5. Fontes", 1)[1]
        self.assertIn("Conferidas em 05/12/2026", fontes)
        self.assertGreaterEqual(len(re.findall(r"https://\S+", fontes)), 5)

    def test_links_relativos(self):
        erros = [e for e in verificar(str(RAIZ)) if "estimativas.md" in e]
        self.assertEqual(erros, [])


if __name__ == "__main__":
    unittest.main()
