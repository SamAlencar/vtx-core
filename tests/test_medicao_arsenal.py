"""Testes do instrumento reprodutível de medição VTX-076."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.arsenal.medir_uso import gerar_relatorio, ler_eventos


class TestMedicaoArsenal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.raiz)], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "config", "user.email", "test@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "config", "user.name", "Test"], check=True)
        (self.raiz / "logs").mkdir()
        (self.raiz / "logs" / "execucoes.jsonl").write_text('{"fonte":"fixture"}\n', encoding="utf-8")
        subprocess.run(["git", "-C", str(self.raiz), "add", "logs/execucoes.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "fixture"], check=True)
        self.eventos = self.raiz / "eventos.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def _gravar_eventos_versionados(self, itens):
        self.eventos.write_text("\n".join(json.dumps(x) for x in itens) + "\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.raiz), "add", "eventos.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "eventos"], check=True)

    def test_conta_invocacoes_e_calcula_economia_com_fontes_versionadas(self):
        itens = [
            {"tipo": "invocacao", "rotina": "montagem_contexto", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl#L1"},
            {"tipo": "comparacao_tokens", "rotina": "montagem_contexto", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl#L1", "tokens_antes": 1000, "tokens_depois": 650},
        ]
        self._gravar_eventos_versionados(itens)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual((len(eventos), invalidos), (2, 0))
        relatorio = gerar_relatorio(self.raiz, self.eventos)
        self.assertEqual(relatorio["total_invocacoes_observadas"], 1)
        self.assertEqual(relatorio["economia_tokens_absoluta"], 350)
        self.assertEqual(relatorio["economia_tokens_percentual"], 35.0)

    def test_rejeita_fonte_nao_versionada_e_comparacao_sem_base(self):
        itens = [
            {"tipo": "invocacao", "rotina": "x", "data": "2026-12-15", "fonte": "nao-existe.log"},
            {"tipo": "comparacao_tokens", "rotina": "x", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl", "tokens_antes": 0, "tokens_depois": 0},
        ]
        self._gravar_eventos_versionados(itens)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual(eventos, [])
        self.assertEqual(invalidos, 2)

    def test_amostra_sem_eventos_nao_inventa_economia(self):
        relatorio = gerar_relatorio(self.raiz, self.raiz / "ausente.jsonl")
        self.assertEqual(relatorio["total_invocacoes_observadas"], 0)
        self.assertEqual(relatorio["comparacoes_de_tokens"], 0)
        self.assertIsNone(relatorio["economia_tokens_percentual"])

    def test_rejeita_json_corrompido(self):
        self._gravar_eventos_versionados([])
        with self.eventos.open("a", encoding="utf-8") as arquivo:
            arquivo.write("{json quebrado\n")
        subprocess.run(["git", "-C", str(self.raiz), "add", "eventos.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "corrompido"], check=True)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual(eventos, [])
        self.assertEqual(invalidos, 1)


if __name__ == "__main__":
    unittest.main()
