import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validar_index import buscar, validar


class TestIndexRoteavel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (ROOT / "knowledge/roteamento.json").read_text(encoding="utf-8")
        )

    def test_intencoes_simuladas_top3(self):
        self.assertEqual(validar(self.data), [])

    def test_documento_novo_sem_metadados_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"].append({"caminho": "knowledge/documento-novo.md"})
        self.assertTrue(
            any("falta metadado" in error for error in validar(data))
        )

    def test_caminho_duplicado_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"].append(dict(data["documentos"][0]))
        self.assertTrue(
            any("caminho duplicado" in error for error in validar(data))
        )

    def test_sem_correspondencia_nao_retorna_documento(self):
        self.assertEqual(
            buscar("assunto sem correspondencia", self.data["documentos"]),
            [],
        )


if __name__ == "__main__":
    unittest.main()
