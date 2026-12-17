"""Contrato VTX-253: mestre, diários e aceite do handoff reconciliados."""
import json
import unittest
from pathlib import Path

from scripts.backlog_lib import carregar, ler_yaml
from scripts.validar_handoff import validar_documento

RAIZ = Path(__file__).resolve().parents[1]


class TestVtx253Reconciliacao(unittest.TestCase):
    def test_mestre_e_status_efetivo_concluidos(self):
        with open(RAIZ / "backlog/projeto.yaml", encoding="utf-8") as arquivo:
            mestre = ler_yaml(arquivo)
        tarefa = next(t for t in mestre["tarefas"] if t["id"] == "VTX-253")
        self.assertEqual(tarefa["status"], "concluído")
        projeto, _dias = carregar(str(RAIZ / "backlog"))
        efetiva = next(t for t in projeto["tarefas"] if t["id"] == "VTX-253")
        self.assertEqual(efetiva["status"], "concluído")

    def test_diarios_registram_conclusao_e_reconciliacao(self):
        for dia in ("2026-12-15", "2026-12-17"):
            with open(RAIZ / f"backlog/{dia}.yaml", encoding="utf-8") as arquivo:
                diario = ler_yaml(arquivo)
            entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-253"]
            self.assertEqual(len(entradas), 1, dia)
            self.assertEqual(entradas[0]["status"], "concluído", dia)

    def test_aceite_schema_validador_e_prompts(self):
        schema = json.loads(
            (RAIZ / "knowledge/processos/handoff.schema.json").read_text(
                encoding="utf-8"
            )
        )
        for campo in ("dono", "artefato", "criterio_saida", "duvidas"):
            self.assertIn(campo, schema["required"])
        payload = {
            "schema_version": 1,
            "origem": "agente-produtor",
            "destino": "agente-revisor",
            "dono": "agente-revisor",
            "tarefa": "VTX-253: reconciliar fechamento",
            "artefato": "knowledge/processos/handoff.md",
            "criterio_saida": "Mestre e diários em concluído.",
            "estado": "pronto",
            "evidencias": [
                {"tipo": "teste", "referencia": "tests/test_validar_handoff.py"}
            ],
            "pendencias": [],
            "duvidas": [],
            "decisoes": {"A1": [], "A2": []},
            "proximo_passo": "Revisar o PR na HEAD exata.",
        }
        self.assertEqual(validar_documento(payload), [])
        for campo in schema["required"]:
            incompleto = dict(payload)
            incompleto.pop(campo)
            self.assertTrue(validar_documento(incompleto), campo)
        for prompt in (
            "executar-tarefa",
            "revisar-pr",
            "auditar-repositorio",
            "registrar-diario",
            "buscar-repositorio",
        ):
            conteudo = (
                RAIZ / f".github/prompts/{prompt}.prompt.md"
            ).read_text(encoding="utf-8")
            self.assertIn("knowledge/processos/handoff.schema.json", conteudo)
            self.assertIn("scripts/validar_handoff.py", conteudo)


if __name__ == "__main__":
    unittest.main()
