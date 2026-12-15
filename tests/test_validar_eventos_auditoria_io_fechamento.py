"""VTX-293: falha de I/O ao fechar o fluxo de leitura."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.validar_eventos_auditoria import main, validar_arquivo


class TestFalhaIOFechamentoFluxo(unittest.TestCase):
    def test_falha_ao_fechar_fluxo_descarta_resultado_parcial(self):
        marcador = "ERRO-INTERNO-FECHAMENTO-NAO-EXIBIR"

        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "eventos-sinteticos.jsonl"
            caminho.write_bytes(b"{}\\n")
            abrir_original = Path.open

            class FluxoComFalhaNoFechamento(io.BytesIO):
                def close(self):
                    super().close()
                    raise OSError(marcador)

            def abrir_controlado(instancia, *args, **kwargs):
                if instancia == caminho:
                    return FluxoComFalhaNoFechamento(b"{}\\n")
                return abrir_original(instancia, *args, **kwargs)

            with patch.object(
                Path, "open", autospec=True, side_effect=abrir_controlado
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
