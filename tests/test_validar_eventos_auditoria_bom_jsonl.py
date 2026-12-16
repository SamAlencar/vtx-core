"""VTX-293: BOM UTF-8 não integra a gramática de registros JSONL."""

# ruff: noqa: I001

import json
import tempfile
import unittest
from pathlib import Path

from scripts.validar_eventos_auditoria import validar_arquivo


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


class TestBOMJSONL(unittest.TestCase):
    def test_rejeita_bom_isolado_e_prefixado_sem_impedir_registro_seguinte(self):
        conteudo = (
            "\ufeff\n"
            + "\ufeff"
            + json.dumps(EVENTO_VALIDO)
            + "\n"
            + json.dumps(EVENTO_VALIDO)
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos.jsonl"
            caminho.write_text(conteudo, encoding="utf-8")
            quantidade, erros = validar_arquivo(caminho)

        self.assertEqual(quantidade, 1)
        self.assertEqual(
            erros,
            [
                "linha 1: JSON malformado",
                "linha 2: JSON malformado",
            ],
        )


if __name__ == "__main__":
    unittest.main()
