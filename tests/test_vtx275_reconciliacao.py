"""Contrato VTX-275: mestre, diários, dependências e aceite reconciliados."""
import json
import unittest
from pathlib import Path

from scripts.backlog_lib import carregar, ler_yaml

RAIZ = Path(__file__).resolve().parents[1]
PROCESSOS = RAIZ / "knowledge" / "processos"


def _tarefas_mestre():
    with open(RAIZ / "backlog" / "projeto.yaml", encoding="utf-8") as arquivo:
        return {t["id"]: t for t in ler_yaml(arquivo)["tarefas"]}


class TestVtx275Reconciliacao(unittest.TestCase):
    def test_mestre_e_status_efetivo_concluidos(self):
        tarefa = _tarefas_mestre()["VTX-275"]
        self.assertEqual(tarefa["status"], "concluído")
        self.assertIn("linha de base registrada", tarefa["notas"])
        self.assertIn("Reconciliação formal em 2026-12-17", tarefa["notas"])
        projeto, _dias = carregar(str(RAIZ / "backlog"))
        efetiva = next(t for t in projeto["tarefas"] if t["id"] == "VTX-275")
        self.assertEqual(efetiva["status"], "concluído")

    def test_dependencias_concluidas_no_mestre(self):
        tarefas = _tarefas_mestre()
        self.assertEqual(
            tarefas["VTX-275"]["depende_de"], ["VTX-254", "VTX-264", "VTX-268"]
        )
        for dependencia in tarefas["VTX-275"]["depende_de"]:
            self.assertEqual(tarefas[dependencia]["status"], "concluído", dependencia)

    def test_diarios_registram_conclusao_e_reconciliacao(self):
        for dia in ("2026-12-15", "2026-12-17"):
            with open(RAIZ / f"backlog/{dia}.yaml", encoding="utf-8") as arquivo:
                diario = ler_yaml(arquivo)
            entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-275"]
            self.assertEqual(len(entradas), 1, dia)
            self.assertEqual(entradas[0]["status"], "concluído", dia)

    def test_aceite_linha_de_base_criterios_e_decisao(self):
        registro = json.loads(
            (PROCESSOS / "evals-ambiente-registro.json").read_text(encoding="utf-8")
        )
        base = registro["linha_de_base_bytes"]
        self.assertEqual(
            base["sem_artefatos_total"],
            base["AGENTS.md"] + base["backlog/projeto.yaml"],
        )
        self.assertLessEqual(base["cartao_pacote_teto"], registro["orcamento_bytes"])
        self.assertEqual(
            set(registro["criterios"]),
            {"sucesso_proxy", "tokens", "ferramentas", "retrabalho",
             "violacoes_governanca"},
        )
        self.assertIn("fora do contexto inicial padrão", registro["decisao"])
        self.assertTrue(registro["nao_medidos"])
        cartao = (PROCESSOS / "cartao-de-partida.md").read_text(encoding="utf-8")
        self.assertIn("Não carregue `knowledge/INDEX.md`", cartao)
        self.assertIn("VTX-275", cartao)

    def test_fora_do_roadmap_de_pendentes(self):
        roadmap = (RAIZ / "knowledge" / "ROADMAP.md").read_text(encoding="utf-8")
        self.assertNotIn("**VTX-275**", roadmap)


if __name__ == "__main__":
    unittest.main()
