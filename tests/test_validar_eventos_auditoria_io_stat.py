"""VTX-293: falha de I/O ao consultar metadados do arquivo."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.validar_eventos_auditoria import main, validar_arquivo


class TestFalhaIOStat(unittest.TestCase):
    def test_falha_stat_descarta_validacao_com_diagnostico_generico(self):
        marcador = "ERRO-INTERNO-STAT-NAO-EXIBIR"

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos-sinteticos.jsonl"
            caminho.write_bytes(b"{}\n")
            stat_original = Path.stat

            def stat_controlado(instancia, *args, **kwargs):
                if instancia == caminho:
                    raise OSError(marcador)
                return stat_original(instancia, *args, **kwargs)

            with patch.object(
                Path, "stat", autospec=True, side_effect=stat_controlado
            ):
                quantidade, erros = validar_arquivo(caminho)
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    codigo = main([str(caminho)])

        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["não foi possível ler o arquivo ou o schema"])
        self.assertEqual(codigo, 1)
        self.assertEqual(
            stderr.getvalue().strip(),
            "não foi possível ler o arquivo ou o schema",
        )
        self.assertNotIn(marcador, stderr.getvalue())
        self.assertNotIn(str(caminho), stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
