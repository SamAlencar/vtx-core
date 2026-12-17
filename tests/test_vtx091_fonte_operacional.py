"""Contrato da VTX-091 (parcial nomeada): fonte operacional de atividade.

Trava a reconciliação: tarefa aberta (nunca concluída pela fonte),
uma entrada no diário de 2026-12-17, evidência com entrega, reuso e
limites nomeados, e registro de frequência do produtor.
"""

import json
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
EVIDENCIA = (
    RAIZ / "docs" / "evidencias" / "vtx-091-fonte-operacional-2026-12-17.md"
).read_text(encoding="utf-8")
EVIDENCIA_ENDURECIMENTO = (
    RAIZ
    / "docs"
    / "evidencias"
    / "vtx-091-endurecimento-atividade-2026-12-17.md"
).read_text(encoding="utf-8")


def _tarefa_mestre():
    mestre = yaml.safe_load(
        (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
    )
    return next(t for t in mestre["tarefas"] if t["id"] == "VTX-091")


class Vtx091FonteOperacionalTests(unittest.TestCase):
    def test_mestre_aberta_com_parcial_nomeada(self):
        tarefa = _tarefa_mestre()
        self.assertEqual(tarefa["status"], "em andamento")
        self.assertEqual(tarefa["entregavel"], "vtx-acompanhamento/web/")
        self.assertIn("VTX-096", tarefa["depende_de"])
        self.assertIn("Parcial nomeada em 2026-12-17", tarefa["notas"])
        self.assertIn("contrato-atividade-handoffs.md", tarefa["notas"])
        self.assertIn("dono Samuel", tarefa["notas"])

    def test_diario_uma_entrada_em_andamento(self):
        diario = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-091"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "em andamento")
        self.assertIn("não concluída", entradas[0]["notas"])
        self.assertIn("VTX-096", entradas[0]["notas"])
        self.assertIn("nao_fornecidos", entradas[0]["notas"])

    def test_evidencia_entrega_reuso_e_limites(self):
        for trecho in (
            "status_registrado",
            "handoff.schema.json",
            "nao_fornecidos",
            "Declaração de reuso",
            "Limites nomeados",
            "parcial nomeada",
            "Samuel",
        ):
            self.assertIn(trecho, EVIDENCIA)

    def test_endurecimento_fail_closed_reconciliado(self):
        tarefa = _tarefa_mestre()
        self.assertIn("Endurecimento fail-closed em 2026-12-17", tarefa["notas"])
        self.assertIn("PR #23", tarefa["notas"])
        self.assertIn("HEAD final c510006b", tarefa["notas"])
        self.assertIn("merge b28a481e", tarefa["notas"])
        self.assertIn("VTX-096 já concluída", tarefa["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-091"]
        self.assertEqual(len(entradas), 1)
        self.assertIn("chave", entradas[0]["notas"])
        self.assertIn("JSON duplicada", entradas[0]["notas"])
        self.assertIn("HEAD final", entradas[0]["notas"])
        self.assertIn("c510006b", entradas[0]["notas"])
        self.assertIn("merge b28a481e", entradas[0]["notas"])
        for trecho in (
            "fail-open",
            "PR #23",
            "Declaração de reuso",
            "Limites nomeados",
            "parcial nomeada",
            "Samuel",
            "c510006b0e3d75bf224803f2b5396c26df33ae51",
            "b28a481ed02ddf48425a98e52f72fa560985d7e8",
        ):
            self.assertIn(trecho, EVIDENCIA_ENDURECIMENTO)
        self.assertNotIn(
            "aguardando revisão independente", EVIDENCIA_ENDURECIMENTO
        )
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        produtor = [
            r
            for r in registros
            if r["id"] == "2026-12-17-vtx-091-produtor-endurecimento-atividade"
        ]
        self.assertEqual(len(produtor), 1)
        self.assertEqual(produtor[0]["tarefa"], "VTX-091")
        self.assertEqual(produtor[0]["papel"], "produtor")
        self.assertEqual(produtor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")
        revisor = [
            r
            for r in registros
            if r["id"] == "2026-12-17-vtx-091-revisor-reconciliacao"
        ]
        self.assertEqual(len(revisor), 1)
        self.assertEqual(revisor[0]["tarefa"], "VTX-091")
        self.assertEqual(revisor[0]["papel"], "revisor")
        self.assertEqual(revisor[0]["pr"], 688)
        self.assertEqual(revisor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")

    def test_frequencia_do_produtor_registrada(self):
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        produtor = [
            r for r in registros if r["id"] == "2026-12-17-vtx-091-produtor"
        ]
        self.assertEqual(len(produtor), 1)
        self.assertEqual(produtor[0]["tarefa"], "VTX-091")
        self.assertEqual(produtor[0]["papel"], "produtor")
        self.assertEqual(produtor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")


if __name__ == "__main__":
    unittest.main()
