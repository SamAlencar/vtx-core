"""Regressão VTX-293 para crescimento do arquivo durante a leitura."""

import io
import json
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from scripts.validar_eventos_auditoria import MAX_ARQUIVO_BYTES, validar_arquivo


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


class TestLimiteArquivoDuranteLeitura(unittest.TestCase):
    def test_rejeita_arquivo_que_ultrapassa_limite_apos_stat_inicial(self):
        primeira_linha = json.dumps(EVENTO_VALIDO).encode("utf-8") + b"\\n"
        conteudo = primeira_linha + (b"x" * (MAX_ARQUIVO_BYTES + 1))

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos-sinteticos.jsonl"
            stat_original = Path.stat
            open_original = Path.open

            def stat_controlado(instancia, *args, **kwargs):
                if instancia == caminho:
                    return type("StatSintetico", (), {"st_size": 0})()
                return stat_original(instancia, *args, **kwargs)

            def open_controlado(instancia, *args, **kwargs):
                if instancia == caminho:
                    return io.BytesIO(conteudo)
                return open_original(instancia, *args, **kwargs)

            with (
                unittest.mock.patch.object(Path, "stat", autospec=True, side_effect=stat_controlado),
                unittest.mock.patch.object(Path, "open", autospec=True, side_effect=open_controlado),
            ):
                quantidade, erros = validar_arquivo(caminho)

        self.assertEqual(quantidade, 0)
        self.assertEqual(
            erros,
            ["arquivo excede o limite de tamanho permitido"],
        )


if __name__ == "__main__":
    unittest.main()
