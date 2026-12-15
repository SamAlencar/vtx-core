"""VTX-293: validação local de eventos JSONL sanitizados."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from scripts.validar_eventos_auditoria import main, validar_arquivo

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


class TestValidarEventosAuditoria(unittest.TestCase):
    def gravar(self, diretorio: str, conteudo: str) -> Path:
        caminho = Path(diretorio) / "eventos.jsonl"
        caminho.write_text(conteudo, encoding="utf-8")
        return caminho

    def test_aceita_evento_sintetico_valido(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, json.dumps(EVENTO_VALIDO))
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, [])

    def test_valida_varios_eventos_e_ignora_linhas_em_branco(self):
        conteudo = "\n".join(
            (json.dumps(EVENTO_VALIDO), "", json.dumps(EVENTO_VALIDO))
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, conteudo)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 2)
        self.assertEqual(erros, [])

    def test_informa_linha_e_campo_sem_reproduzir_valor_sensivel(self):
        marcador = "VALOR-SENSIVEL-NAO-EXIBIR"
        evento = {**EVENTO_VALIDO, "action": marcador}
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, json.dumps(evento))
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                codigo = main([str(caminho)])
        self.assertEqual(codigo, 1)
        self.assertIn("linha 1", stderr.getvalue())
        self.assertIn("$.action", stderr.getvalue())
        self.assertNotIn(marcador, stderr.getvalue())

    def test_json_malformado_e_reportado_sem_conteudo(self):
        marcador = "CONTEUDO-PRIVADO-NAO-EXIBIR"
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, '{"campo": "' + marcador)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["linha 1: JSON inválido"])
        self.assertNotIn(marcador, " ".join(erros))

    def test_nao_exibe_valores_rejeitados_por_tipo_ou_enum(self):
        marcador = "TOKEN-FICTICIO-NAO-EXIBIR"
        evento = {**EVENTO_VALIDO, "decision": marcador}
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, json.dumps(evento))
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertTrue(erros)
        self.assertNotIn(marcador, " ".join(erros))

    def test_rejeita_timestamp_fora_do_formato_rfc3339(self):
        evento = {**EVENTO_VALIDO, "timestamp_utc": "15/12/2026 12:00"}
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, json.dumps(evento))
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertTrue(any("$.timestamp_utc" in erro for erro in erros))
        self.assertNotIn("15/12/2026", " ".join(erros))

    def test_arquivo_vazio_e_valido_com_zero_eventos(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, "\n  \n")
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, [])


if __name__ == "__main__":
    unittest.main()
