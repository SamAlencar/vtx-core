"""Contrato da VTX-094 (parcial nomeada): preparação do relatório do MVP.

Trava a reconciliação: tarefa aberta (nunca concluída por preparação),
uma entrada no diário de 2026-12-17, evidência com critérios, reuso e
bloqueios nomeados, e registro de frequência do produtor.
"""

import json
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
EVIDENCIA = (
    RAIZ / "docs" / "evidencias" / "vtx-094-relatorio-mvp-preparacao-2026-12-17.md"
).read_text(encoding="utf-8")


def _tarefa_mestre():
    mestre = yaml.safe_load(
        (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
    )
    return next(t for t in mestre["tarefas"] if t["id"] == "VTX-094")


class Vtx094RelatorioMvpTests(unittest.TestCase):
    def test_mestre_aberta_com_parcial_nomeada(self):
        tarefa = _tarefa_mestre()
        self.assertEqual(tarefa["status"], "em andamento")
        self.assertEqual(
            tarefa["entregavel"], "vtx-acompanhamento/docs/relatorio-mvp.md"
        )
        self.assertIn("VTX-093", tarefa["depende_de"])
        self.assertIn("Parcial nomeada em 2026-12-17", tarefa["notas"])
        self.assertIn("decisão continuar/pivotar/parar", tarefa["notas"])
        self.assertIn("portão de Samuel", tarefa["notas"])

    def test_diario_uma_entrada_em_andamento(self):
        diario = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-094"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "em andamento")
        self.assertIn("não concluída", entradas[0]["notas"])
        self.assertIn("VTX-096", entradas[0]["notas"])

    def test_evidencia_criterios_reuso_e_limites(self):
        for trecho in (
            "H1",
            "H2",
            "H3",
            "H4",
            "cinco dias úteis",
            "Supabase + auth",
            "Declaração de reuso",
            "Limites nomeados",
            "não evidência de uso",
            "Samuel",
        ):
            self.assertIn(trecho, EVIDENCIA)

    def test_vtx096_concluida_e_bloqueio_real_nomeado(self):
        diario = yaml.safe_load(
            (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        )
        vtx096 = next(t for t in diario["tarefas"] if t["id"] == "VTX-096")
        self.assertEqual(vtx096["status"], "concluído")
        self.assertIn("Concluída com evidência em 2026-12-17", vtx096["notas"])
        tarefa = _tarefa_mestre()
        self.assertIn("VTX-096 concluída com evidência", tarefa["notas"])
        self.assertIn("semana de uso real com dado real", tarefa["notas"])
        self.assertIn("decisão continuar/pivotar/parar", tarefa["notas"])
        self.assertNotIn("depende da VTX-096, publicação protegida", tarefa["notas"])
        evidencia096 = (
            RAIZ / "docs" / "evidencias" / "vtx-096-publicacao-protegida-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("teste negativo", evidencia096)
        self.assertIn("produção e previews", evidencia096)

    def test_frequencia_do_produtor_registrada(self):
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        produtor = [
            r for r in registros if r["id"] == "2026-12-17-vtx-094-produtor-reverificacao"
        ]
        self.assertEqual(len(produtor), 1)
        self.assertEqual(produtor[0]["tarefa"], "VTX-094")
        self.assertEqual(produtor[0]["papel"], "produtor")
        self.assertEqual(produtor[0]["pr"], 698)
        self.assertEqual(produtor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")

    def test_frequencia_do_revisor_registrada(self):
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        revisor = [
            r for r in registros if r["id"] == "2026-12-17-vtx-094-revisor"
        ]
        self.assertEqual(len(revisor), 1)
        self.assertEqual(revisor[0]["tarefa"], "VTX-094")
        self.assertEqual(revisor[0]["papel"], "revisor")
        self.assertEqual(revisor[0]["pr"], 698)
        self.assertEqual(revisor[0]["resultado"], "em_andamento")
        self.assertEqual(revisor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")


if __name__ == "__main__":
    unittest.main()
