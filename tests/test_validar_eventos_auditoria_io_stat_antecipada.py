"""VTX-293: interrupção antecipada após falha sintética em stat."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.validar_eventos_auditoria import validar_arquivo


class TestFalhaIOStatAntecipada(unittest.TestCase):
    def test_falha_stat_nao_abre_arquivo_nem_carrega_schema(self):
        marcador = "ERRO-INTERNO-STAT-NAO-EXIBIR"

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos-sinteticos.jsonl"
            caminho.write_bytes(b"{}\n")
            stat_original = Path.stat

            def stat_controlado(instancia, *args, **kwargs):
                if instancia == caminho:
                    raise OSError(marcador)
                return stat_original(instancia, *args, **kwargs)

            with (
                patch.object(Path, "stat", autospec=True, side_effect=stat_controlado),
                patch.object(Path, "open", autospec=True) as abrir,
                patch.object(Path, "read_text", autospec=True) as ler_schema,
            ):
                quantidade, erros = validar_arquivo(caminho)

        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["não foi possível ler o arquivo ou o schema"])
        abrir.assert_not_called()
        ler_schema.assert_not_called()


if __name__ == "__main__":
    unittest.main()
