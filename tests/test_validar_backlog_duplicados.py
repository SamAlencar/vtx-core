"""Id repetido no mesmo diário é recusado pelo validar_backlog (correções pós-lote paralelo)."""
import os
import subprocess
import sys
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))

from validar_backlog import ids_repetidos


class TestIdsRepetidos(unittest.TestCase):
    def test_repetido_aparece_uma_vez(self):
        tarefas = [{"id": "VTX-001"}, {"id": "VTX-002"}, {"id": "VTX-001"}, {"id": "VTX-001"}]
        self.assertEqual(ids_repetidos(tarefas), ["VTX-001"])

    def test_sem_repeticao_e_vazio(self):
        self.assertEqual(ids_repetidos([{"id": "VTX-001"}, {"id": "VTX-002"}]), [])
        self.assertEqual(ids_repetidos(None), [])


class TestValidarDecisoesReal(unittest.TestCase):
    def test_decisoes_atuais_passam(self):
        r = subprocess.run([sys.executable, "scripts/validar_decisoes.py"], cwd=RAIZ,
                           capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
