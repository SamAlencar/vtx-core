import json
import shutil
import sys
import tempfile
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

    def test_cobertura_real_e_intencoes_top3(self):
        self.assertEqual(validar(self.data), [])

    def test_documento_novo_na_base_sem_metadados_e_recusado(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "knowledge", root / "knowledge")
            (root / "knowledge/documento-novo.md").write_text("# Novo\n")
            errors = validar(self.data, root=root)
            self.assertTrue(
                any("documento novo sem metadados" in error for error in errors)
            )

    def test_exclusao_sem_justificativa_e_recusada(self):
        data = json.loads(json.dumps(self.data))
        data["fora_roteamento"][0]["motivo"] = ""
        self.assertTrue(any(
            "exclusão precisa de justificativa" in error
            for error in validar(data)
        ))

    def test_prompt_sem_arquivo_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["prompt"] = "prompt-inexistente"
        errors = validar(data)
        self.assertTrue(any("prompt sem arquivo" in error for error in errors))

    def test_papel_sem_agente_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["papel"] = "agente-inexistente"
        errors = validar(data)
        self.assertTrue(any("papel sem agente" in error for error in errors))

    def test_documento_roteavel_sem_intencao_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["intencoes"] = [
            item for item in data["intencoes"]
            if item["esperado"] != data["documentos"][-1]["caminho"]
        ]
        self.assertTrue(any(
            "sem intenção simulada" in error for error in validar(data)
        ))

    def test_caminho_ausente_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        del data["documentos"][0]["caminho"]
        errors = validar(data)
        self.assertTrue(
            any("caminho deve ser texto não vazio" in error for error in errors)
        )

    def test_caminho_vazio_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["caminho"] = ""
        errors = validar(data)
        self.assertTrue(
            any("caminho deve ser texto não vazio" in error for error in errors)
        )

    def test_lista_com_item_vazio_e_recusada(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["gatilhos"] = ["   "]
        errors = validar(data)
        self.assertTrue(
            any(
                "gatilhos deve conter apenas textos não vazios" in error
                for error in errors
            )
        )

    def test_lista_com_tipo_invalido_e_recusada(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["palavras_chave"] = "contexto"
        errors = validar(data)
        self.assertTrue(
            any("palavras_chave deve ser lista não vazia" in error for error in errors)
        )

    def test_caminho_fora_do_repositorio_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"][0]["exemplo_canonico"] = "../fora.md"
        errors = validar(data)
        self.assertTrue(any("fora do repositório" in error for error in errors))

    def test_caminho_duplicado_e_recusado(self):
        data = json.loads(json.dumps(self.data))
        data["documentos"].append(dict(data["documentos"][0]))
        errors = validar(data)
        self.assertTrue(any("caminho duplicado" in error for error in errors))

    def test_sem_correspondencia_nao_retorna_documento(self):
        self.assertEqual(
            buscar("assunto sem correspondencia", self.data["documentos"]),
            [],
        )


if __name__ == "__main__":
    unittest.main()
