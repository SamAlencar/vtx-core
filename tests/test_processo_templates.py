import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class TestProcessoTemplates(unittest.TestCase):
    def test_documentos_existem(self):
        for caminho in ["knowledge/processos/handoff.md",
                        "knowledge/processos/evals-agentes.md",
                        "knowledge/processos/auditoria-periodica.md",
                        "templates/projeto/docs/suporte.md",
                        "templates/proposta-tecnica.md",
                        "templates/CHANGELOG.md",
                        "backlog/decisoes.yaml"]:
            self.assertTrue((RAIZ / caminho).exists(), caminho)


class TestValidarDecisoesReal(unittest.TestCase):
    def test_decisoes_atuais_passam(self):
        import subprocess
        raiz = Path(__file__).resolve().parent.parent
        r = subprocess.run([sys.executable, "scripts/validar_decisoes.py"], cwd=raiz,
                           capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
