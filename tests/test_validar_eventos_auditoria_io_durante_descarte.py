"""VTX-293: falha de I/O durante descarte de linha excessiva."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.validar_eventos_auditoria import MAX_LINHA_BYTES, main, validar_arquivo


class TestFalhaIODuranteDescarteLinha(unittest.TestCase):
    def test_falha_ao_descartar_linha_excessiva_falha_fechado(self):
        marcador = "ERRO-INTERNO-DURANTE-DESCARTE-NAO-EXIBIR"

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos-sinteticos.jsonl"
            caminho.write_bytes(b"")

            stat_original = Path.stat
            open_original = Path.open

            class FluxoComFalhaDuranteDescarte(io.BytesIO):
                def __init__(self):
                    super().__init__(b"")
                    self.primeira_leitura = True

                def readline(self, size=-1):
                    if self.primeira_leitura:
                        self.primeira_leitura = False
                        return b"x" * (MAX_LINHA_BYTES + 2)
                    raise OSError(marcador)

            def stat_controlado(instancia, *args, **kwargs):
                if instancia == caminho:
                    return type("StatSintetico", (), {"st_size": 0})()
                return stat_original(instancia, *args, **kwargs)

            def open_controlado(instancia, *args, **kwargs):
                if instancia == caminho:
                    return FluxoComFalhaDuranteDescarte()
                return open_original(instancia, *args, **kwargs)

            with (
                patch.object(Path, "stat", autospec=True, side_effect=stat_controlado),
                patch.object(Path, "open", autospec=True, side_effect=open_controlado),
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
