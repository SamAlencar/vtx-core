"""VTX-293: leitura sintética do arquivo de auditoria sem escrita."""

import hashlib
import json
import pathlib
import tempfile
import unittest
import unittest.mock

import scripts.validar_eventos_auditoria


EVENTO_SINTETICO = {
    "event_id": "evt-leitura-sintetico-0001",
    "timestamp_utc": "2026-12-15T12:00:00Z",
    "actor_role": "agente-qa",
    "access_ref": "conector-ficticio-readonly",
    "resource_ref": "repositorio-sintetico",
    "action": "leitura",
    "purpose": "teste-sintetico-de-leitura",
    "decision": "permitido",
    "result": "sucesso",
}


class TestLeituraSinteticaArquivoAuditoria(unittest.TestCase):
    def test_le_arquivo_sintetico_em_modo_binario_sem_alterar_fonte(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = pathlib.Path(diretorio) / "eventos-sinteticos.jsonl"
            conteudo = (json.dumps(EVENTO_SINTETICO) + "\n").encode("utf-8")
            caminho.write_bytes(conteudo)
            hash_antes = hashlib.sha256(caminho.read_bytes()).hexdigest()

            abrir_original = pathlib.Path.open
            modos_abertura = []

            def abrir_observado(instancia, *args, **kwargs):
                if instancia == caminho:
                    modo = args[0] if args else kwargs.get("mode", "r")
                    modos_abertura.append(modo)
                return abrir_original(instancia, *args, **kwargs)

            with unittest.mock.patch.object(
                pathlib.Path, "open", autospec=True, side_effect=abrir_observado
            ):
                quantidade, erros = scripts.validar_eventos_auditoria.validar_arquivo(
                    caminho
                )

            hash_depois = hashlib.sha256(caminho.read_bytes()).hexdigest()

        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, [])
        self.assertEqual(modos_abertura, ["rb"])
        self.assertEqual(hash_depois, hash_antes)


if __name__ == "__main__":
    unittest.main()
