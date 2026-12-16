import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validar_catalogo import validar, validar_documentos


class TestCatalogoCoringa(unittest.TestCase):
    def test_validador_cli_catalogo_documental_real(self):
        resultado = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validar_catalogo.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            resultado.returncode, 0, resultado.stdout + resultado.stderr
        )
        self.assertIn("documentos com metadados completos: 11", resultado.stdout)
        self.assertIn("curadoria pendente: 104", resultado.stdout)
        # VTX-063/VTX-156/VTX-062 (3) + VTX-268 exemplos (6) +
        # VTX-153 importacao-arquivos, na fila da VTX-300
        self.assertIn("sem registro: 10", resultado.stdout)
