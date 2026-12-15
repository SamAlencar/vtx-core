"""VTX-293: contrato documental para auditoria de uso de acessos."""

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCUMENTO = RAIZ / "knowledge/seguranca/auditoria-de-acessos.md"


class TestAuditoriaAcessos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOCUMENTO.read_text(encoding="utf-8")
        cls.normalizado = cls.texto.casefold()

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
            "## 8. checklist de fechamento",
        ):
            self.assertIn(secao, self.normalizado)

        self.assertIn("mensal", self.normalizado)
        self.assertIn("somente leitura", self.normalizado)
        self.assertIn("aguarda a2", self.normalizado)

    def test_exemplo_sintetico_e_json_valido_com_rastreabilidade(self):
        exemplo = self.texto.split("```json", 1)[1].split("```", 1)[0]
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

        exemplo = self.texto.split("```json", 1)[1].split("```", 1)[0]
        self.assertNotRegex(exemplo, r"\\b\\d{3}\\.\\d{3}\\.\\d{3}-\\d{2}\\b")
        self.assertNotIn("@", exemplo)
        self.assertNotRegex(exemplo, r"(?i)(ghp_|sk-|bearer\\s)")

    def test_fontes_e_limites_sao_explicitos(self):
        self.assertIn("não verificável", self.normalizado)
        self.assertIn("não inventar eventos", self.normalizado)
        self.assertIn("não revogar automaticamente", self.normalizado)
        self.assertIn("sem alteração automática", self.normalizado)
        self.assertIn("não corresponde a conta, pessoa, projeto ou evento real", self.normalizado)
        self.assertIn("https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final", self.texto)
        self.assertIn("https://cheatsheetseries.owasp.org/cheatsheets/logging_cheat_sheet.html", self.normalizado)


if __name__ == "__main__":
    unittest.main()
