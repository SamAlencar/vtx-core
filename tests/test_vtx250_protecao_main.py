"""VTX-250: contrato do retrato versionado da proteção da main.

O retrato em `.github/rulesets/protecao-main.json` espelha o ruleset
vivo 29515867 conferido somente-leitura em 17/12/2026, incluindo as
lacunas de revisão. Se a configuração administrativa mudar, este
contrato falha até documento, retrato e evidência serem reconciliados
na mesma entrega; ele não afirma portão que o GitHub não impõe.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RETRATO = RAIZ / ".github/rulesets/protecao-main.json"
DOCUMENTO = RAIZ / "knowledge/processos/pontos-de-aprovacao.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-250-protecao-main-2026-12-17.md"
MESTRE = RAIZ / "backlog/projeto.yaml"

CHECKS = ("unittest", "lint-python", "qualidade", "ci-required")


def regras_por_tipo(retrato):
    return {regra["type"]: regra.get("parameters", {}) for regra in retrato["rules"]}


class TestRetratoProtecaoMain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retrato = json.loads(RETRATO.read_text(encoding="utf-8"))
        cls.documento = DOCUMENTO.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")

    def test_identidade_e_escopo_do_ruleset_vivo(self):
        self.assertEqual(self.retrato["name"], "Proteção da main")
        self.assertEqual(self.retrato["target"], "branch")
        self.assertEqual(self.retrato["enforcement"], "active")
        self.assertEqual(self.retrato["bypass_actors"], [])
        escopo = self.retrato["conditions"]["ref_name"]
        self.assertEqual(escopo["include"], ["refs/heads/main"])
        self.assertEqual(escopo["exclude"], [])

    def test_bloqueios_e_pr_obrigatorio(self):
        regras = regras_por_tipo(self.retrato)
        self.assertIn("deletion", regras)
        self.assertIn("non_fast_forward", regras)
        self.assertEqual(
            regras["pull_request"]["allowed_merge_methods"],
            ["merge", "squash", "rebase"],
        )

    def test_checks_obrigatorios_com_politica_estrita(self):
        parametros = regras_por_tipo(self.retrato)["required_status_checks"]
        self.assertIs(parametros["strict_required_status_checks_policy"], True)
        self.assertIs(parametros["do_not_enforce_on_create"], False)
        contextos = [c["context"] for c in parametros["required_status_checks"]]
        self.assertEqual(contextos, list(CHECKS))
        for check in parametros["required_status_checks"]:
            self.assertEqual(check["integration_id"], 15368)

    def test_lacunas_de_revisao_explicitas_no_retrato(self):
        parametros = regras_por_tipo(self.retrato)["pull_request"]
        self.assertEqual(parametros["required_approving_review_count"], 0)
        self.assertIs(parametros["dismiss_stale_reviews_on_push"], False)
        self.assertIs(parametros["require_code_owner_review"], False)
        self.assertIs(parametros["require_last_push_approval"], False)
        self.assertIs(parametros["required_review_thread_resolution"], False)
        self.assertEqual(parametros["required_reviewers"], [])

    def test_documento_registra_estado_e_semantica_do_retrato(self):
        self.assertIn("## Estado observado em 17/12/2026 (VTX-250)", self.documento)
        self.assertIn("bypass_actors: []", self.documento)
        self.assertIn("allow_auto_merge: false", self.documento)
        self.assertIn("retrato", self.documento)
        self.assertIn("não configuração-alvo", self.documento)
        self.assertIn("VTX-227", self.documento)
        self.assertIn("parcial", self.documento)

    def test_evidencia_nao_reivindica_conclusao_nem_alteracao(self):
        self.assertIn("parcial nomeada", self.evidencia)
        self.assertIn("Nenhuma configuração administrativa", self.evidencia)
        self.assertIn("Declaração de reuso", self.evidencia)
        self.assertIn("recusa de push direto", self.evidencia)

    def test_mestre_mantem_vtx250_em_andamento(self):
        mestre = MESTRE.read_text(encoding="utf-8")
        inicio = mestre.index("- id: VTX-250")
        bloco = mestre[inicio : mestre.index("- id:", inicio + 1)]
        self.assertIn("status: em andamento", bloco)


if __name__ == "__main__":
    unittest.main()
