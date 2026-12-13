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
        errors = validar(data)
        self.assertTrue(any("falta metadado" in error for error in errors))

    def test_caminho_ausente_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        del data["documentos"][0]["caminho"]
        errors = validar(data)
        self.assertTrue(any("falta metadado caminho" in error for error in errors))

    def test_caminho_vazio_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["caminho"] = ""
        errors = validar(data)
        self.assertTrue(any("caminho deve ser texto não vazio" in error for error in errors))

    def test_lista_com_item_vazio_e_recusada(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["gatilhos"] = ["   "]
        errors = validar(data)
        self.assertTrue(any("gatilhos deve conter apenas textos não vazios" in error for error in errors))

    def test_lista_com_tipo_invalido_e_recusada(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["palavras_chave"] = "contexto"
        errors = validar(data)
        self.assertTrue(any("palavras_chave deve ser lista não vazia" in error for error in errors))

    def test_caminho_fora_do_repositorio_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["exemplo_canonico"] = "../fora.md"
        errors = validar(data)
        self.assertTrue(any("fora do repositório" in error for error in errors))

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
