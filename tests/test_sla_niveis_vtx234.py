"""VTX-234: Essencial e Evolução com SLA de 1ª resposta igual."""
from __future__ import annotations

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/operacao/suporte-e-sla.md"
RUNBOOK = RAIZ / "templates/web-next/docs/runbook.md"


class TestSlaNiveis(unittest.TestCase):
    def test_documento_registra_por_que_a_resposta_permanece_igual(self):
        texto = DOC.read_text(encoding="utf-8")
        lower = texto.lower()
        self.assertIn("vtx-234", lower)
        self.assertIn("por que a 1ª resposta permanece igual", lower)
        self.assertIn("triagem", lower)
        self.assertIn("horas incluídas", lower)

    def test_tempos_seguem_iguais_no_documento_e_no_runbook(self):
        for caminho in (DOC, RUNBOOK):
            texto = caminho.read_text(encoding="utf-8")
            self.assertIn("| **Evolução** | Mesmos tempos do Essencial | 12 h |", texto)
            self.assertIn(
                "| **Essencial** | SEV1: 4 h úteis · SEV2: 1 dia útil · SEV3: 3 dias úteis | 4 h |",
                texto,
            )


if __name__ == "__main__":
    unittest.main()
