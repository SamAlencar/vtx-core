"""VTX-038: modelo de relatório diário e de sprint."""

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from verificar_links import verificar

DOC = RAIZ / "knowledge/templates/relatorios.md"
INDEX = RAIZ / "knowledge/INDEX.md"


class TestRelatorios(unittest.TestCase):
    def test_documento_e_indice(self):
        self.assertTrue(DOC.is_file())
        self.assertRegex(
            INDEX.read_text(encoding="utf-8"),
            r"\| 69 \| \[Modelo de relatório diário e de sprint\]\(templates/relatorios\.md\) \| Templates \|",
        )

    def test_dois_modelos_e_campos(self):
        texto = DOC.read_text(encoding="utf-8")
        for secao in (
            "## Como usar",
            "## Modelo: relatório diário",
            "## Modelo: relatório de sprint",
            "## Checklist",
            "## Fontes",
        ):
            self.assertIn(secao, texto)
        diario = texto.split("## Modelo: relatório diário", 1)[1].split(
            "## Modelo: relatório de sprint", 1
        )[0]
        for campo in ("Feito", "Bloqueios", "Próxima", "backlog/AAAA-MM-DD.yaml"):
            self.assertIn(campo, diario)
        sprint = texto.split("## Modelo: relatório de sprint", 1)[1].split(
            "## Checklist", 1
        )[0]
        for campo in (
            "Meta",
            "Throughput",
            "Progresso e previsão",
            "Cota",
            "Decisões",
            "Lições",
        ):
            self.assertIn(campo, sprint)

    def test_links(self):
        self.assertTrue(DOC.is_file())
        self.assertEqual([e for e in verificar(str(RAIZ)) if "relatorios.md" in e], [])


if __name__ == "__main__":
    unittest.main()
