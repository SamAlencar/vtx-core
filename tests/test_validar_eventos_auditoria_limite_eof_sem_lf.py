"""VTX-293: fronteira inclusiva de linha no EOF sem LF final."""

import json
import tempfile
import unittest
from pathlib import Path

from scripts.validar_eventos_auditoria import MAX_LINHA_BYTES, validar_arquivo

EVENTO_VALIDO = {
    "event_id": "evt-demo-eof-0001",
    "timestamp_utc": "2026-12-15T12:00:00Z",
    "actor_role": "agente-qa",
    "access_ref": "github-readonly",
    "resource_ref": "repo-demo",
    "action": "leitura",
    "purpose": "validar-limite-eof",
    "decision": "permitido",
    "result": "sucesso",
}


class TestLinhaExatamenteNoLimiteSemLfFinal(unittest.TestCase):
    def test_aceita_linha_exatamente_no_limite_no_eof_sem_lf(self):
        linha = json.dumps(EVENTO_VALIDO, separators=(",", ":")).encode("utf-8")
        self.assertLessEqual(len(linha), MAX_LINHA_BYTES)
        conteudo = linha + (b" " * (MAX_LINHA_BYTES - len(linha)))

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos.jsonl"
            caminho.write_bytes(conteudo)
            self.assertEqual(caminho.stat().st_size, MAX_LINHA_BYTES)
            self.assertFalse(caminho.read_bytes().endswith(b"\\n"))
            quantidade, erros = validar_arquivo(caminho)

        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, [])


if __name__ == "__main__":
    unittest.main()
