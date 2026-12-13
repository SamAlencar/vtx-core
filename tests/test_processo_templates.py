import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from validar_decisoes import validar


class TestProcessoTemplates(unittest.TestCase):
    def test_decisao_incompleta_recusa(self):
        self.assertTrue(validar([{"id": "A2-1"}]))
        completa = {"id": "A2-1", "pedido_em": "2026-12-12",
                    "respondido_em": "2026-12-12", "evidencia": "chat",
                    "decisao": "aprovado"}
        self.assertEqual(validar([completa]), [])

    def test_item_invalido_recusa(self):
        self.assertTrue(validar(["texto"]))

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
        raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        r = subprocess.run([sys.executable, "scripts/validar_decisoes.py"], cwd=raiz,
                           capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
