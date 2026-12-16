"""VTX-293: profundidade excessiva no JSON Schema falha de forma segura."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.validar_eventos_auditoria import validar_arquivo


class TestProfundidadeSchema(unittest.TestCase):
    def test_schema_profundo_falha_sem_abrir_jsonl_ou_expor_detalhes(self):
        marcador = "SCHEMA-PROFUNDO-SINTETICO-NAO-EXIBIR"

        with tempfile.TemporaryDirectory() as diretorio:
            raiz = Path(diretorio)
            caminho = raiz / "eventos-sinteticos.jsonl"
            caminho.write_text('{"evento":"sintetico"}\\n', encoding="utf-8")
            schema_path = raiz / "schema-sintetico.json"
            schema_path.write_text(
                "[" * 2000 + "0" + "]" * 2000,
                encoding="utf-8",
            )

            abrir_original = Path.open
            aberturas_jsonl = []

            def abrir_observado(instancia, *args, **kwargs):
                if instancia == caminho:
                    aberturas_jsonl.append(instancia)
                return abrir_original(instancia, *args, **kwargs)

            with patch.object(
                Path, "open", autospec=True, side_effect=abrir_observado
            ):
                quantidade, erros = validar_arquivo(caminho, schema_path)

        self.assertEqual(quantidade, 0)
        self.assertEqual(
            erros,
            ["não foi possível ler o arquivo ou o schema"],
        )
        self.assertEqual(aberturas_jsonl, [])
        self.assertNotIn(marcador, " ".join(erros))
        self.assertNotIn(str(schema_path), " ".join(erros))


if __name__ == "__main__":
    unittest.main()
