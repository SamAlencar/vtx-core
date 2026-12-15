"""VTX-154: contrato documental de armazenamento de arquivos grandes."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from backlog_lib import carregar

DOC = ROOT / "knowledge/operacao/armazenamento-arquivos-grandes.md"
INDEX = ROOT / "knowledge/INDEX.md"


class TestArmazenamentoArquivosGrandes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.indice = INDEX.read_text(encoding="utf-8")
        cls.backlog, _ = carregar(str(ROOT / "backlog"))
        cls.tarefas = {item["id"]: item for item in cls.backlog["tarefas"]}

    def test_dependencia_e_escopo_f13(self):
        tarefa = self.tarefas["VTX-154"]
        self.assertEqual(tarefa["fase"], "F13")
        self.assertEqual(tarefa["depende_de"], ["VTX-100"])
        self.assertEqual(self.tarefas["VTX-100"]["status"], "concluído")

    def test_comparativo_cobre_cotas_e_limites(self):
        for trecho in (
            "1 GB", "50 MB", "5 GB cacheada", "10 GB-mês",
            "1 milhão", "10 milhões", "5 TiB", "10.000 partes",
        ):
            self.assertIn(trecho, self.texto)

    def test_upload_retoma_e_explica_limites(self):
        self.assertIn("TUS", self.texto)
        self.assertIn("multipart", self.texto)
        self.assertIn("24 horas", self.texto)
        self.assertIn("6 MiB", self.texto)

    def test_deduplicacao_isolada_e_integridade(self):
        for trecho in ("SHA-256", "namespace por tenant/projeto", "magic bytes", "chave imutável"):
            self.assertIn(trecho, self.texto)

    def test_parada_antes_de_custo_e_a2(self):
        for trecho in ("fail-closed", "70%", "85%", "95%", "decisão A2"):
            self.assertIn(trecho, self.texto)
        self.assertIn("não foi implementado", self.texto)

    def test_backup_e_limites_nao_sao_alegados(self):
        self.assertIn("não alegar backup externo operacional", self.texto)
        self.assertIn("não comprova desempenho", self.texto)
        self.assertIn("Nenhuma conta, bucket, chave, serviço ou plano foi criado/alterado", self.texto)

    def test_documento_esta_indexado(self):
        self.assertIn(
            "../knowledge/operacao/armazenamento-arquivos-grandes.md",
            self.indice,
        )


if __name__ == "__main__":
    unittest.main()
