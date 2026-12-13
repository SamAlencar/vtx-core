"""Id repetido no mesmo diário é recusado pelo validar_backlog (correções pós-lote paralelo)."""
import os
import shutil
import sys
import tempfile
import unittest

import yaml

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))

from validar_backlog import ids_repetidos, validar
from backlog_lib import carregar


class TestIdsRepetidos(unittest.TestCase):
    def test_repetido_aparece_uma_vez(self):
        tarefas = [{"id": "VTX-001"}, {"id": "VTX-002"}, {"id": "VTX-001"}, {"id": "VTX-001"}]
        self.assertEqual(ids_repetidos(tarefas), ["VTX-001"])

    def test_sem_repeticao_e_vazio(self):
        self.assertEqual(ids_repetidos([{"id": "VTX-001"}, {"id": "VTX-002"}]), [])
        self.assertEqual(ids_repetidos(None), [])


class TestValidarRecusaRepetido(unittest.TestCase):
    def test_diario_com_id_repetido_falha(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = os.path.join(tmp, "backlog")
            shutil.copytree(os.path.join(RAIZ, "backlog"), pasta)
            entrada = {"id": "VTX-001", "titulo": "x", "area": "x", "status": "a fazer",
                       "responsavel": "agente-orquestrador", "notas": "x"}
            with open(os.path.join(pasta, "2099-01-01.yaml"), "w", encoding="utf-8") as fh:
                yaml.safe_dump({"data": "2099-01-01", "tarefas": [entrada, dict(entrada)]}, fh, allow_unicode=True)
            erros = validar(RAIZ, pasta)
        self.assertTrue(any("VTX-001 repetida no mesmo diário" in e for e in erros), erros)


    def test_mestre_com_chave_duplicada_falha(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = os.path.join(tmp, "backlog")
            shutil.copytree(os.path.join(RAIZ, "backlog"), pasta)
            caminho = os.path.join(pasta, "projeto.yaml")
            with open(caminho, "a", encoding="utf-8") as fh:
                fh.write("\n# teste de chave duplicada\nprojeto: sobrescrito\n")
            erros = validar(RAIZ, pasta)
        self.assertTrue(any("chave duplicada 'projeto'" in e for e in erros), erros)

    def test_carregar_recusa_chave_duplicada(self):
        with tempfile.TemporaryDirectory() as pasta:
            with open(os.path.join(pasta, "projeto.yaml"), "w", encoding="utf-8") as fh:
                fh.write("projeto: teste\nprojeto: sobrescrito\ntarefas: []\n")
            with self.assertRaises(yaml.YAMLError):
                carregar(pasta)


if __name__ == "__main__":
    unittest.main()
