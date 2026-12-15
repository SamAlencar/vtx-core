"""Regressão VTX-293 para o limite inclusivo de 10 MiB por arquivo."""

import json
import tempfile
import unittest
from pathlib import Path

from scripts.validar_eventos_auditoria import (
    MAX_ARQUIVO_BYTES,
    MAX_LINHA_BYTES,
    validar_arquivo,
)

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


class TestLimiteArquivoExato(unittest.TestCase):
    def test_aceita_arquivo_com_exatamente_dez_mib(self):
        primeira_linha = json.dumps(EVENTO_VALIDO).encode("utf-8") + b"\n"
        restante = MAX_ARQUIVO_BYTES - len(primeira_linha)
        linha_branca_maxima = (b" " * (MAX_LINHA_BYTES - 1)) + b"\n"

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos-sinteticos.jsonl"
            with caminho.open("wb") as arquivo:
                arquivo.write(primeira_linha)
                while restante > MAX_LINHA_BYTES:
                    arquivo.write(linha_branca_maxima)
                    restante -= len(linha_branca_maxima)
                if restante:
                    arquivo.write((b" " * (restante - 1)) + b"\n")

            self.assertEqual(caminho.stat().st_size, MAX_ARQUIVO_BYTES)
            quantidade, erros = validar_arquivo(caminho)

        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, [])


if __name__ == "__main__":
    unittest.main()
