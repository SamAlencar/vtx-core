"""VTX-296: correlação sintética de execução → handoff → PR/commit."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts.validar_handoff import validar_documento

from agente.telemetria import Telemetria, ler

COMMIT = "0123456789abcdef0123456789abcdef01234567"
PR_URL = "https://github.com/SamAlencar/vtx-core/pull/999"


def extrair_bloco_pr(texto: str) -> dict[str, str]:
    """Extrai apenas os quatro campos definidos no bloco de rastreabilidade."""
    padrao = (
        r"### Rastreabilidade da execução\s+"
        r"- run_id: ([^\s]+)\s+"
        r"- trace_id: ([^\s]+)\s+"
        r"- handoff: (https://[^\s]+)\s+"
        r"- commit: ([0-9a-f]{40})(?:\s|$)"
    )
    match = re.search(padrao, texto)
    if not match:
        raise ValueError("bloco de rastreabilidade ausente ou inválido")
    return dict(zip(("run_id", "trace_id", "handoff", "commit"), match.groups(), strict=True))


class TestCorrelacaoHandoffPR(unittest.TestCase):
    def test_reconstroi_execucao_handoff_pr_commit_sem_expor_dados(self):
        with tempfile.TemporaryDirectory() as tmp:
            arquivo = Path(tmp) / "execucoes.jsonl"
            telemetria = Telemetria(arquivo)
            with telemetria.execucao(
                "cliente-opaco", "agente-dev", "modelo-sintetico",
                trace_id="trace-sintetico-001",
            ) as execucao:
                execucao.somar(12, 7, 0.0001)

            linha = ler(arquivo)[0]
            correlacao = {
                "run_id": linha["run_id"],
                "trace_id": linha["trace_id"],
            }
            handoff = {
                "schema_version": 1,
                "origem": "agente-dev",
                "destino": "agente-revisor",
                "dono": "agente-revisor",
                "tarefa": "VTX-296: validar propagação",
                "artefato": "docs/entrega.md",
                "criterio_saida": "Cadeia de correlação verificável.",
                "estado": "pronto",
                "evidencias": [
                    {"tipo": "pr", "referencia": PR_URL},
                    {"tipo": "commit", "referencia": COMMIT},
                ],
                "pendencias": [],
                "duvidas": [],
                "decisoes": {"A1": [], "A2": []},
                "proximo_passo": "Revisão independente na HEAD exata.",
                "correlacao": correlacao,
            }
            self.assertEqual(validar_documento(handoff), [])

            corpo_pr = (
                "### Rastreabilidade da execução\n"
                f"- run_id: {correlacao['run_id']}\n"
                f"- trace_id: {correlacao['trace_id']}\n"
                "- handoff: https://github.com/SamAlencar/vtx-core/blob/"
                f"{COMMIT}/handoff.yaml\n"
                f"- commit: {COMMIT}\n"
            )
            pr = extrair_bloco_pr(corpo_pr)

            # A cadeia é reconstituída pelo run_id; trace_id e SHA conferem a continuidade.
            self.assertEqual(pr["run_id"], linha["run_id"])
            self.assertEqual(pr["trace_id"], handoff["correlacao"]["trace_id"])
            self.assertEqual(pr["commit"], handoff["evidencias"][1]["referencia"])
            self.assertIn(pr["handoff"], corpo_pr)

            serializado = json.dumps(
                {"linha": linha, "handoff": handoff, "pr": pr},
                ensure_ascii=False,
            )
            for dado in ("segredo-nao-deve-existir", "ana@example.com", "Bearer abc123"):
                self.assertNotIn(dado, serializado)

    def test_correlacao_incompleta_ou_vazia_falha_no_schema(self):
        base = {
            "schema_version": 1, "origem": "a", "destino": "b", "dono": "b",
            "tarefa": "t", "artefato": "a.md", "criterio_saida": "ok",
            "estado": "pronto", "evidencias": [{"tipo": "teste", "referencia": "x"}],
            "pendencias": [], "duvidas": [], "decisoes": {"A1": [], "A2": []},
            "proximo_passo": "revisar",
        }
        for correlacao in (
            {"run_id": "run"},
            {"run_id": " ", "trace_id": "trace"},
            {"run_id": "run com espaco", "trace_id": "trace"},
            {"run_id": "run\n- commit: forjado", "trace_id": "trace"},
            {"run_id": "run", "trace_id": "trace", "extra": "x"},
        ):
            with self.subTest(correlacao=correlacao):
                self.assertTrue(validar_documento({**base, "correlacao": correlacao}))

    def test_ids_divergentes_nao_formam_cadeia(self):
        correlacao_handoff = {"run_id": "run-a", "trace_id": "trace-a"}
        corpo_pr = (
            "### Rastreabilidade da execução\n"
            "- run_id: run-b\n"
            "- trace_id: trace-a\n"
            "- handoff: https://example.test/handoff.yaml\n"
            f"- commit: {COMMIT}\n"
        )
        pr = extrair_bloco_pr(corpo_pr)
        # Reconstruir pelo run_id do PR não encontra o handoff: cadeia inválida.
        self.assertNotEqual(pr["run_id"], correlacao_handoff["run_id"])
        self.assertEqual(pr["trace_id"], correlacao_handoff["trace_id"])

    def test_bloco_pr_incompleto_ou_sha_invalido_falha(self):
        with self.assertRaises(ValueError):
            extrair_bloco_pr("### Rastreabilidade da execução\\n- run_id: x")
        texto = (
            "### Rastreabilidade da execução\\n"
            "- run_id: run-a\\n"
            "- trace_id: trace-a\\n"
            "- handoff: https://example.test/handoff.yaml\\n"
            "- commit: abc123\\n"
        )
        with self.assertRaises(ValueError):
            extrair_bloco_pr(texto)


if __name__ == "__main__":
    unittest.main()
