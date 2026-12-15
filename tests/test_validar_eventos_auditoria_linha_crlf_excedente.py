"""Regressão VTX-293 para linha JSONL acima do limite com CRLF."""

import json
import tempfile
import unittest
from pathlib import Path

EVENTO_VALIDO = {
    "event_id": "evt-demo-0001",
    "timestamp_utc": "2026-12-15T12:00:00Z",
    "actor_role": "agente-qa",
    "access_ref": "github-readonly",
    "resource_ref": "repo-demo",
    "action": "leitura",
    "purpose": "validar-ci",
    "decision": "permitido",
    "result": "sucesso",
}


class TestLinhaCRLFExcedente(unittest.TestCase):
    def test_rejeita_linha_com_um_byte_acima_do_limite_e_crlf(self):
        from scripts.validar_eventos_auditoria import MAX_LINHA_BYTES, validar_arquivo

        conteudo = json.dumps(EVENTO_VALIDO).encode("utf-8")
        conteudo += b" " * (MAX_LINHA_BYTES + 1 - len(conteudo))

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "linha-crlf-excedente-sintetica.jsonl"
            caminho.write_bytes(conteudo + b"\\r\\n")
            self.assertEqual(
                caminho.stat().st_size,
                MAX_LINHA_BYTES + 3,
            )
            quantidade, erros = validar_arquivo(caminho)

        self.assertEqual(quantidade, 0)
        self.assertEqual(
            erros,
            ["linha 1: excede o limite de tamanho permitido"],
        )


if __name__ == "__main__":
    unittest.main()
