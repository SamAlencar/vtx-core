"""VTX-293: somente whitespace permitido pelo JSON pode formar linha vazia."""

# Ruff's I001 reports this otherwise conventional stdlib/first-party grouping.
# Keep the import block explicit and local to this focused regression test.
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


class TestWhitespaceJSONL(unittest.TestCase):
    def test_rejeita_linha_formada_por_whitespace_unicode_nao_json(self):
        for caractere in ("\u00a0", "\u2003"):
            with self.subTest(codepoint=f"U+{ord(caractere):04X}"):
                conteudo = caractere + "\n" + json.dumps(EVENTO_VALIDO)
                with tempfile.TemporaryDirectory() as diretorio:
                    caminho = Path(diretorio) / "eventos.jsonl"
                    caminho.write_text(conteudo, encoding="utf-8")
                    quantidade, erros = validar_arquivo(caminho)

                self.assertEqual(quantidade, 1)
                self.assertEqual(erros, ["linha 1: JSON malformado"])

    def test_ignora_linha_vazia_com_whitespace_ascii_json(self):
        conteudo = " \t\r\n" + json.dumps(EVENTO_VALIDO)
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos.jsonl"
            caminho.write_text(conteudo, encoding="utf-8")
            quantidade, erros = validar_arquivo(caminho)

        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, [])


if __name__ == "__main__":
    unittest.main()
