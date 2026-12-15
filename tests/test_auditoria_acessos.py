"""VTX-293: contrato documental para auditoria de uso de acessos."""

import json
import unittest
from pathlib import Path

import jsonschema

RAIZ = Path(__file__).resolve().parents[1]
DOCUMENTO = RAIZ / "knowledge/seguranca/auditoria-de-acessos.md"
SCHEMA = RAIZ / "knowledge/seguranca/auditoria-de-acessos.schema.json"


class TestAuditoriaAcessos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOCUMENTO.read_text(encoding="utf-8")
        cls.normalizado = cls.texto.casefold()
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validador = jsonschema.Draft202012Validator(
            cls.schema, format_checker=jsonschema.FormatChecker()
        )

    def test_cobre_rastreabilidade_e_revisao(self):
        for campo in (
            "event_id",
            "timestamp_utc",
            "actor_role",
            "actor_ref",
            "access_ref",
            "resource_ref",
            "action",
            "purpose",
            "task_ref",
            "decision",
            "result",
            "approval_ref",
            "run_id",
            "trace_id",
        ):
            with self.subTest(campo=campo):
                self.assertIn(campo, self.texto)

        for secao in (
            "## 2. eventos que devem ser registrados",
            "## 3. campos mínimos do registro",
            "## 4. o que nunca registrar no vtx-core",
            "## 5. rotina de auditoria",
            "## 6. critérios para avaliar achados",
            "## 9. checklist de fechamento",
        ):
            self.assertIn(secao, self.normalizado)

        self.assertIn("mensal", self.normalizado)
        self.assertIn("somente leitura", self.normalizado)
        self.assertIn("aguarda a2", self.normalizado)

    def test_exemplo_sintetico_e_json_valido_com_rastreabilidade(self):
        exemplo = self.texto.split("~~~json", 1)[1].split("~~~", 1)[0]
        registro = json.loads(exemplo)
        campos_obrigatorios = {
            "event_id",
            "timestamp_utc",
            "actor_role",
            "actor_ref",
            "access_ref",
            "resource_ref",
            "action",
            "purpose",
            "task_ref",
            "decision",
            "result",
        }
        self.assertTrue(campos_obrigatorios.issubset(registro))
        self.assertEqual(registro["event_id"], "evt-demo-0001")
        self.assertEqual(registro["decision"], "permitido")
        self.assertEqual(registro["result"], "sucesso")
        self.assertIsNone(registro["approval_ref"])
        self.assertEqual(list(self.validador.iter_errors(registro)), [])

    def test_schema_recusa_eventos_invalidos(self):
        exemplo = self.texto.split("~~~json", 1)[1].split("~~~", 1)[0]
        registro = json.loads(exemplo)

        casos_invalidos = (
            ({**registro, "decision": "talvez"}, "decision"),
            ({**registro, "result": "ok"}, "result"),
            ({**registro, "action": "compartilhar"}, "action"),
            ({**registro, "timestamp_utc": "15/12/2026"}, "timestamp_utc"),
            ({**registro, "timestamp_utc": "2026-12-15T12:00:00-03:00"}, "timestamp_utc"),
            ({**registro, "campo_extra": "nao permitido"}, "campo_extra"),
            ({**registro, "purpose": ""}, "purpose"),
        )
        for evento, campo in casos_invalidos:
            with self.subTest(campo=campo, evento=evento):
                self.assertTrue(list(self.validador.iter_errors(evento)))

    def test_schema_aceita_campos_opcionais_ausentes_ou_nulos(self):
        exemplo = self.texto.split("~~~json", 1)[1].split("~~~", 1)[0]
        registro = json.loads(exemplo)
        registro.pop("actor_ref")
        registro.pop("task_ref")
        registro["run_id"] = None
        registro["trace_id"] = None
        self.assertEqual(list(self.validador.iter_errors(registro)), [])

    def test_schema_exige_representacao_explicita_de_dados_indisponiveis(self):
        registro = {
            "event_id": None,
            "timestamp_utc": "não fornecido",
            "actor_role": "não fornecido",
            "access_ref": None,
            "resource_ref": "não fornecido",
            "action": None,
            "purpose": "não fornecido",
            "decision": "nao_verificavel",
            "result": None,
        }
        self.assertEqual(list(self.validador.iter_errors(registro)), [])

        sem_campo = {**registro}
        sem_campo.pop("access_ref")
        self.assertTrue(list(self.validador.iter_errors(sem_campo)))

        valor_invalido = {**registro, "action": "compartilhar"}
        self.assertTrue(list(self.validador.iter_errors(valor_invalido)))

    def test_nao_permite_copiar_segredos_ou_dados_pessoais(self):
        for termo in (
            "senhas",
            "tokens",
            "cookies",
            "cpf",
            "e-mail",
            "telefone",
            "endereço",
            "ip",
            "corpo de requisição",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

        exemplo = self.texto.split("~~~json", 1)[1].split("~~~", 1)[0]
        self.assertNotRegex(exemplo, r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
        self.assertNotIn("@", exemplo)
        self.assertNotRegex(exemplo, r"(?i)(ghp_|sk-|bearer\s)")

    def test_fontes_e_limites_sao_explicitos(self):
        self.assertIn("não verificável", self.normalizado)
        self.assertIn("não inventar eventos", self.normalizado)
        self.assertIn("não revogar automaticamente", self.normalizado)
        self.assertIn("sem alteração automática", self.normalizado)
        self.assertIn("não corresponde a conta, pessoa, projeto ou evento real", self.normalizado)
        self.assertIn("https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final", self.texto)
        self.assertIn("https://cheatsheetseries.owasp.org/cheatsheets/logging_cheat_sheet.html", self.normalizado)


    def test_registro_identifica_agente_acesso_instante_e_finalidade(self):
        exemplo = self.texto.split("~~~json", 1)[1].split("~~~", 1)[0]
        registro = json.loads(exemplo)

        self.assertEqual(registro["actor_role"], "agente-qa")
        self.assertEqual(registro["actor_ref"], "agent-demo-01")
        self.assertEqual(registro["access_ref"], "github-readonly")
        self.assertEqual(registro["timestamp_utc"], "2026-12-15T12:00:00Z")
        self.assertEqual(registro["purpose"], "validar-ci")
        self.assertEqual(registro["task_ref"], "VTX-DEMO")
        self.assertRegex(registro["timestamp_utc"], r"^\\d{4}-\\d{2}-\\d{2}T.*Z$")
        self.assertEqual(list(self.validador.iter_errors(registro)), [])

    def test_schema_registra_tambem_acesso_negado_e_falha(self):
        exemplo = self.texto.split("~~~json", 1)[1].split("~~~", 1)[0]
        registro = json.loads(exemplo)
        registro.update(decision="negado", result="falha")

        self.assertEqual(list(self.validador.iter_errors(registro)), [])
        self.assertEqual(registro["actor_role"], "agente-qa")
        self.assertEqual(registro["access_ref"], "github-readonly")
        self.assertEqual(registro["purpose"], "validar-ci")


if __name__ == "__main__":
    unittest.main()
