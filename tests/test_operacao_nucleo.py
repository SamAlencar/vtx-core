import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))



class TestOperacaoNucleo(unittest.TestCase):
    def test_documentos_e_dependabot(self):
        for caminho in ["knowledge/processos/pontos-de-aprovacao.md",
                        "knowledge/operacao/backup-e-restauracao.md",
                        "knowledge/operacao/incidentes.md",
                        ".github/dependabot.yml"]:
            self.assertTrue((RAIZ / caminho).exists(), caminho)


if __name__ == "__main__":
    unittest.main()
