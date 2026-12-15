"""VTX-293: falha de I/O ao ler o arquivo JSON Schema."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.validar_eventos_auditoria import validar_arquivo


class TestFalhaLeituraSchema(unittest.TestCase):
    def test_falha_read_text_do_schema_interrompe_antes_de_abrir_jsonl(self):
        marcador = "ERRO-INTERNO-SCHEMA-NAO-EXIBIR"

        with tempfile.TemporaryDirectory() as diretorio:
            raiz = Path(diretorio)
            caminho = raiz / "eventos-sinteticos.jsonl"
            caminho.write_bytes(b'{"evento":"sintetico"}\n')
            schema_path = raiz / "schema-sintetico.json"
            schema_path.write_text('{"type":"object"}', encoding="utf-8")

            read_text_original = Path.read_text
            open_original = Path.open
            aberturas_jsonl = []

            def read_text_controlado(instancia, *args, **kwargs):
                if instancia == schema_path:
                    raise OSError(marcador)
                return read_text_original(instancia, *args, **kwargs)

            def open_controlado(instancia, *args, **kwargs):
                if instancia == caminho:
                    aberturas_jsonl.append(instancia)
                return open_original(instancia, *args, **kwargs)

            with (
                patch.object(
                    Path, "read_text", autospec=True, side_effect=read_text_controlado
                ),
                patch.object(
                    Path, "open", autospec=True, side_effect=open_controlado
                ),
            ):
                quantidade, erros = validar_arquivo(caminho, schema_path)

        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["não foi possível ler o arquivo ou o schema"])
        self.assertEqual(aberturas_jsonl, [])
        self.assertNotIn(marcador, " ".join(erros))
        self.assertNotIn(str(schema_path), " ".join(erros))


if __name__ == "__main__":
    unittest.main()
