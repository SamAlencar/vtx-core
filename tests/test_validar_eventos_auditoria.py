"""VTX-293: validação local de eventos JSONL sanitizados."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.validar_eventos_auditoria import (
    MAX_ARQUIVO_BYTES,
    MAX_DIAGNOSTICOS,
    MAX_DIGITOS_INTEIRO_JSON,
    MAX_LINHA_BYTES,
    main,
    validar_arquivo,
)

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
    def gravar(self, diretorio: str, conteudo: str | bytes) -> Path:
        caminho = Path(diretorio) / "eventos.jsonl"
        if isinstance(conteudo, bytes):
            caminho.write_bytes(conteudo)
        else:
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

    def test_processa_muitas_linhas_em_branco_sem_alterar_contagem(self):
        conteudo = ("\n" * 100000) + json.dumps(EVENTO_VALIDO)
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, conteudo)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, [])

    def test_preserva_separadores_unicode_dentro_de_string_e_aceita_crlf(self):
        for separador in ("\u0085", "\u2028", "\u2029"):
            with self.subTest(separador=f"U+{ord(separador):04X}"):
                evento = {
                    **EVENTO_VALIDO,
                    "purpose": f"auditoria{separador}sintetica",
                }
                conteudo = (
                    json.dumps(evento, ensure_ascii=False)
                    + "\r\n"
                    + json.dumps(EVENTO_VALIDO)
                    + "\r\n"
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

    def test_nao_exibe_nome_de_propriedade_desconhecida(self):
        marcador = "CHAVE-PRIVADA-NAO-EXIBIR"
        evento = {**EVENTO_VALIDO, marcador: "valor-ficticio"}
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, json.dumps(evento))
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                codigo = main([str(caminho)])
        self.assertEqual(codigo, 1)
        self.assertIn("[campo-nao-reconhecido]", stderr.getvalue())
        self.assertNotIn(marcador, stderr.getvalue())

    def test_json_malformado_e_reportado_sem_conteudo(self):
        marcador = "CONTEUDO-PRIVADO-NAO-EXIBIR"
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, '{"campo": "' + marcador)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["linha 1: JSON malformado"])
        self.assertNotIn(marcador, " ".join(erros))

    def test_rejeita_inteiro_acima_do_limite_sem_traceback_ou_eco(self):
        numero = "9" * (MAX_DIGITOS_INTEIRO_JSON + 1)
        linha = json.dumps(EVENTO_VALIDO).replace(
            '"purpose": "validar-ci"',
            '"purpose": ' + numero,
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, linha)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["linha 1: inteiro JSON excede limite de dígitos"])
        self.assertNotIn(numero, " ".join(erros))

    def test_rejeita_surrogate_unicode_isolado_sem_expor_conteudo(self):
        linha = json.dumps(EVENTO_VALIDO).replace(
            '"purpose": "validar-ci"',
            '"purpose": "\\ud800"',
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, linha)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(
            erros,
            ["linha 1: Unicode inválido (surrogate isolado)"],
        )
        self.assertNotIn("d800", " ".join(erros))

    def test_rejeita_surrogate_em_chave_json(self):
        linha = json.dumps(EVENTO_VALIDO).replace(
            '"purpose": "validar-ci"',
            '"\\ud800": "valor-ficticio"',
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, linha)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(
            erros,
            ["linha 1: Unicode inválido (surrogate isolado)"],
        )

    def test_rejeita_constantes_nao_padronizadas_sem_expor_valores(self):
        for constante in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(constante=constante):
                linha = json.dumps(EVENTO_VALIDO).replace(
                    '"purpose": "validar-ci"',
                    '"purpose": ' + constante,
                )
                with tempfile.TemporaryDirectory() as diretorio:
                    caminho = self.gravar(diretorio, linha)
                    quantidade, erros = validar_arquivo(caminho)
                self.assertEqual(quantidade, 0)
                self.assertEqual(
                    erros,
                    ["linha 1: constante JSON não permitida"],
                )
                self.assertNotIn(constante, " ".join(erros))

    def test_json_excessivamente_aninhado_falha_sem_traceback(self):
        linha = "[" * 10000 + "0" + "]" * 10000
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, linha)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(
            erros,
            ["linha 1: JSON excede a profundidade de processamento"],
        )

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

    def test_rejeita_chaves_duplicadas_sem_expor_valor(self):
        marcador = "SEGREDO-FICTICIO-NAO-EXIBIR"
        linha = '{"event_id":"evt-demo","event_id":"' + marcador + '"}'
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, linha)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["linha 1: JSON contém chave duplicada"])
        self.assertNotIn(marcador, " ".join(erros))

    def test_rejeita_raiz_que_nao_seja_objeto(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, '["evento"]')
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, ["linha 1: $ deve ser um objeto JSON"])

    def test_rejeita_linha_acima_do_limite(self):
        linha = " " * (MAX_LINHA_BYTES + 1)
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, linha)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(
            erros, ["linha 1: excede o limite de tamanho permitido"]
        )

    def test_rejeita_arquivo_acima_do_limite(self):
        conteudo = b" " * (MAX_ARQUIVO_BYTES + 1)
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, conteudo)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(
            erros, ["arquivo excede o limite de tamanho permitido"]
        )

    def test_limita_diagnosticos_para_arquivo_com_muitas_linhas_invalidas(self):
        conteudo = chr(10).join("{" for _ in range(MAX_DIAGNOSTICOS + 5))
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, conteudo)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(len(erros), MAX_DIAGNOSTICOS + 1)
        self.assertTrue(all(erro.startswith("linha ") for erro in erros[:-1]))
        self.assertEqual(
            erros[-1],
            f"demais diagnósticos omitidos após {MAX_DIAGNOSTICOS} ocorrências",
        )

    def _validar_com_schema_de_campos_invalidos(self, quantidade_campos):
        schema = {
            "type": "object",
            "properties": {
                f"campo-{indice}": {"type": "integer"}
                for indice in range(quantidade_campos)
            },
            "additionalProperties": False,
        }
        evento = {
            f"campo-{indice}": "valor-ficticio"
            for indice in range(quantidade_campos)
        }
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, json.dumps(evento))
            schema_path = Path(diretorio) / "schema.json"
            schema_path.write_text(json.dumps(schema), encoding="utf-8")
            return validar_arquivo(caminho, schema_path)

    def test_limita_erros_de_schema_em_uma_unica_linha(self):
        quantidade, erros = self._validar_com_schema_de_campos_invalidos(105)
        self.assertEqual(quantidade, 1)
        self.assertEqual(len(erros), MAX_DIAGNOSTICOS + 1)
        self.assertTrue(all("não atende ao schema (type)" in erro for erro in erros[:-1]))
        self.assertEqual(
            erros[-1],
            f"demais diagnósticos omitidos após {MAX_DIAGNOSTICOS} ocorrências",
        )

    def test_nao_emite_truncamento_quando_ha_exatamente_cem_erros_de_schema(self):
        quantidade, erros = self._validar_com_schema_de_campos_invalidos(100)
        self.assertEqual(quantidade, 1)
        self.assertEqual(len(erros), MAX_DIAGNOSTICOS)
        self.assertFalse(any("omitidos" in erro for erro in erros))

    def test_rejeita_utf8_invalido_com_diagnostico_por_linha(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, b"\xff")
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["linha 1: UTF-8 inválido"])

    def test_utf8_invalido_nao_impede_validar_registros_seguintes(self):
        conteudo = b"\xff\n" + json.dumps(EVENTO_VALIDO).encode("utf-8") + b"\n"
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, conteudo)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, ["linha 1: UTF-8 inválido"])

    def test_descarta_linha_excessiva_ate_lf_e_valida_a_seguinte(self):
        conteudo = (
            b"x" * (MAX_LINHA_BYTES + 100)
            + b"\n"
            + json.dumps(EVENTO_VALIDO).encode("utf-8")
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, conteudo)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertEqual(
            erros, ["linha 1: excede o limite de tamanho permitido"]
        )

    def test_aceita_linha_no_limite_com_crlf(self):
        linha = json.dumps(EVENTO_VALIDO)
        preenchimento = " " * (
            MAX_LINHA_BYTES - len(linha.encode("utf-8"))
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, preenchimento + linha + "\r\n")
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, [])

    def test_utf8_invalido_com_crlf_preserva_registro_final_sem_lf(self):
        conteudo = (
            b"\xff\r\n"
            + json.dumps(EVENTO_VALIDO).encode("utf-8")
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, conteudo)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, ["linha 1: UTF-8 inválido"])

    def test_utf8_invalido_no_fim_preserva_evento_anterior_e_numero_da_linha(self):
        conteudo = (
            json.dumps(EVENTO_VALIDO).encode("utf-8")
            + b"\r\n\r\n\xff"
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, conteudo)
            quantidade, erros = validar_arquivo(caminho)
        self.assertEqual(quantidade, 1)
        self.assertEqual(erros, ["linha 3: UTF-8 inválido"])


    def test_falha_de_leitura_do_arquivo_e_generica_sem_expor_caminho(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "CAMINHO-INTERNO-NAO-EXIBIR"
            caminho.mkdir()
            quantidade, erros = validar_arquivo(caminho)
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                codigo = main([str(caminho)])
        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["não foi possível ler o arquivo ou o schema"])
        self.assertEqual(codigo, 1)
        self.assertIn("não foi possível ler o arquivo ou o schema", stderr.getvalue())
        self.assertNotIn("CAMINHO-INTERNO-NAO-EXIBIR", stderr.getvalue())

    def test_falha_de_leitura_apos_evento_valido_descarta_contagem_parcial(self):
        evento = json.dumps(EVENTO_VALIDO).encode("utf-8") + b"\n"
        marcador = "FALHA-INTERNA-NAO-EXIBIR"
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, evento)
            abrir_original = Path.open

            class FluxoComFalhaAposPrimeiroRegistro(io.BytesIO):
                def __init__(self, conteudo):
                    super().__init__(conteudo)
                    self.primeira_leitura = True

                def readline(self, size=-1):
                    if self.primeira_leitura:
                        self.primeira_leitura = False
                        return super().readline(size)
                    raise OSError(marcador)

            def abrir_com_falha(instancia, *args, **kwargs):
                if instancia == caminho:
                    return FluxoComFalhaAposPrimeiroRegistro(evento)
                return abrir_original(instancia, *args, **kwargs)

            with patch.object(Path, "open", autospec=True, side_effect=abrir_com_falha):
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

    def test_schema_invalido_falha_de_forma_generica_sem_expor_caminho(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = self.gravar(diretorio, json.dumps(EVENTO_VALIDO))
            schema_path = Path(diretorio) / "SCHEMA-INTERNO-NAO-EXIBIR.json"
            schema_path.write_text('{"type": "tipo-inexistente"}', encoding="utf-8")
            quantidade, erros = validar_arquivo(caminho, schema_path)
        self.assertEqual(quantidade, 0)
        self.assertEqual(erros, ["não foi possível ler o arquivo ou o schema"])
        self.assertNotIn("SCHEMA-INTERNO-NAO-EXIBIR", " ".join(erros))


if __name__ == "__main__":
    unittest.main()
