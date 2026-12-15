"""Regressão VTX-293 para limite exato de arquivo com linhas CRLF."""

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


class TestLimiteArquivoCRLFExato(unittest.TestCase):
    def test_aceita_arquivo_de_dez_mib_com_linhas_crlf(self):
        from scripts.validar_eventos_auditoria import (
            MAX_ARQUIVO_BYTES,
            MAX_LINHA_BYTES,
            validar_arquivo,
        )

        primeira_linha = json.dumps(EVENTO_VALIDO).encode("utf-8") + b"\\r\\n"
        linha_branca = (b" " * MAX_LINHA_BYTES) + b"\\r\\n"
        restante = MAX_ARQUIVO_BYTES

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos-crlf-sinteticos.jsonl"
            with caminho.open("wb") as arquivo:
                arquivo.write(primeira_linha)
                restante -= len(primeira_linha)
                while restante >= len(linha_branca):
                    arquivo.write(linha_branca)
                    restante -= len(linha_branca)
                if restante:
                    arquivo.write(b" " * restante)

            self.assertEqual(caminho.stat().st_size, MAX_ARQUIVO_BYTES)
            quantidade, erros = validar_arquivo(caminho)

        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, [])


if __name__ == "__main__":
    unittest.main()
