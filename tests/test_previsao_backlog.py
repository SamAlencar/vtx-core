"""VTX-248: previsão de conclusão por fase no ROADMAP, com tamanho em toda tarefa aberta."""
from __future__ import annotations

import sys
import unittest
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from backlog_lib import carregar
from gerar_roadmap import gerar_conteudo
from previsao_backlog import prever, secao_markdown, throughput


def _dia(data: str, ids: list[str]) -> dict:
    return {"data": data, "tarefas": [{"id": i, "status": "concluído"} for i in ids]}


def _t(tid: str, prio: int, status: str = "a fazer", tamanho: str = "P", fase: str = "F1", deps=None) -> dict:
    return {"id": tid, "fase": fase, "prioridade": prio, "status": status, "tamanho": tamanho, "depende_de": deps or []}


class TestThroughput(unittest.TestCase):
    def test_janela_e_primeira_conclusao(self):
        dias = [_dia("2026-01-01", ["A"]), _dia("2026-01-20", ["A", "B", "C"]), _dia("2026-01-29", ["D", "E"])]
        tp = throughput(dias)
        self.assertEqual(tp["base"], date(2026, 1, 29))
        self.assertEqual(tp["dias_ativos"], 2)  # 01/01 fora da janela de 28 dias; A não conta duas vezes
        self.assertEqual(tp["p50"], 2.0)

    def test_dia_ativo_sem_conclusao_entra_no_denominador(self):
        dias = [
            _dia("2026-01-01", ["A", "B"]),
            {"data": "2026-01-02", "tarefas": [{"id": "C", "status": "em andamento"}]},
            {"data": "2026-01-03", "tarefas": [{"id": "D", "status": "a fazer"}]},
            {"data": "2026-01-04", "tarefas": []},
        ]
        tp = throughput(dias)
        self.assertEqual(tp["dias_ativos"], 2)
        self.assertEqual(tp["fracao"], 2 / 28)
        self.assertEqual(tp["p50"], 1.0)
        self.assertAlmostEqual(tp["p15"], 0.3)  # sem piso artificial de throughput

    def test_dia_sem_atividade_nao_conta_como_dia_ativo(self):
        dias = [
            {"data": "2026-01-01", "tarefas": [{"id": "A", "status": "a fazer"}]},
            {"data": "2026-01-02", "tarefas": [{"id": "B", "status": "aguardando"}]},
            {"data": "2026-01-03", "tarefas": []},
            _dia("2026-01-04", ["C"]),
        ]
        tp = throughput(dias)
        self.assertEqual(tp["dias_ativos"], 1)
        self.assertEqual(tp["p50"], 1.0)

    def test_varias_conclusoes_no_dia_e_id_repetido_contam_uma_vez(self):
        dias = [
            _dia("2026-01-01", ["A", "B", "C"]),
            _dia("2026-01-02", ["A", "B", "D"]),
        ]
        tp = throughput(dias)
        self.assertEqual(tp["dias_ativos"], 2)
        self.assertEqual(tp["p50"], 2.0)  # [3, 1], sem contar A/B novamente

    def test_sem_diarios(self):
        with self.assertRaises(ValueError):
            throughput([])


class TestPrever(unittest.TestCase):
    def setUp(self):
        # 14 dias ativos com 2 itens cada em 28 dias: fração 0,5, P50 = P15 = 2.
        self.dias = [_dia(f"2026-02-{d:02d}", [f"H{d}a", f"H{d}b"]) for d in range(1, 29, 2)]

    def test_otimista_realista_e_aguardando(self):
        proj = {"tarefas": [
            _t("X1", 1, tamanho="M"),
            _t("X2", 2, deps=["X1"]),
            _t("X3", 3, deps=["X2"]),
            _t("Y1", 4, status="aguardando", fase="F2", tamanho="G"),
            _t("Z1", 5, status="concluído"),
        ]}
        p = prever(proj, self.dias)
        f1 = p["fases"]["F1"]
        self.assertEqual((f1["exec"], f1["itens"]), (3, 3))  # M vale 1 tarefa
        self.assertEqual(f1["otimista"], 3)  # 3 tarefas ÷ 2 = 1,5 dia ativo ÷ 0,5
        self.assertEqual(f1["realista"], 6)  # 3 ondas em sequência > 1,5 dia ativo
        f2 = p["fases"]["F2"]
        self.assertEqual((f2["aguardando"], f2["itens_ag"]), (1, 2))  # G vale 2 tarefas
        self.assertNotIn("Z1", str(p))
        texto = "\n".join(secao_markdown(p, {"F1": "Um"}))
        self.assertIn("| F1 — Um | 3 (3) | 02/03/2026 | 05/03/2026 |", texto)
        self.assertIn("| 1 (2) | 2 dias | 1 |", texto)

    def test_contagem_de_tarefas_separada_de_unidades_de_esforco(self):
        proj = {"tarefas": [
            _t("X1", 1, tamanho="M"),
            _t("X2", 2, tamanho="P"),
            _t("X3", 3, status="aguardando", tamanho="G"),
            _t("X4", 4, status="concluído"),
        ]}
        geral = prever(proj, self.dias)["geral"]
        self.assertEqual(geral["tarefas"], 2)
        self.assertEqual(geral["itens"], 2)
        self.assertEqual(geral["tarefas_ag"], 1)
        self.assertEqual(geral["itens_ag"], 2)

    def test_resumo_nomeia_tarefas_e_unidades(self):
        proj = {"tarefas": [
            _t("X1", 1, tamanho="M"),
            _t("X2", 2, status="aguardando", tamanho="G"),
        ]}
        linhas = secao_markdown(prever(proj, self.dias), {"F1": "Um"})
        texto = chr(10).join(linhas)
        self.assertIn("Executáveis (tarefas; unidades)", texto)
        self.assertIn("| F1 — Um | 1 (1) |", texto)
        self.assertIn("| 1 (2) |", texto)
        self.assertIn("Geral, só executáveis (1 tarefa; 1 unidade de esforço)", texto)
        self.assertIn("Backlog inteiro (2 tarefas; 3 unidades de esforço)", texto)

    def test_fora_dos_pilotos_separa_f11_e_f13(self):
        proj = {"tarefas": [
            _t("A1", 1, tamanho="M"),
            _t("A2", 2, tamanho="G"),
            _t("P1", 3, fase="F11"),
            _t("P2", 4, fase="F13", tamanho="G"),
            _t("P3", 5, fase="F11", status="concluído"),
            _t("A3", 6, status="aguardando"),
        ]}
        p = prever(proj, self.dias)
        g = p["geral"]
        self.assertEqual((g["tarefas"], g["itens"]), (4, 6))  # geral inclui os pilotos
        self.assertEqual((g["tarefas_fora_pilotos"], g["itens_fora_pilotos"]), (2, 3))
        self.assertEqual(g["otimista_fora_pilotos"], 3)  # 3 unidades ÷ 2 = 1,5 dia ativo ÷ 0,5
        self.assertEqual(g["realista_fora_pilotos"], 3)
        texto = chr(10).join(secao_markdown(p, {"F1": "Um", "F11": "Piloto A", "F13": "Piloto B"}))
        self.assertIn("Fora dos pilotos (F11/F13), só executáveis (2 tarefas; 3 unidades de esforço)", texto)

    def test_sem_tamanho_conta_uma_tarefa(self):
        t = _t("X1", 1)
        del t["tamanho"]
        self.assertEqual(prever({"tarefas": [t]}, self.dias)["geral"]["itens"], 1)

    def test_ciclo_em_depende_de_e_rejeitado_com_tarefas_identificadas(self):
        proj = {"tarefas": [
            _t("VTX-A", 1, deps=["VTX-B"]),
            _t("VTX-B", 2, deps=["VTX-A"]),
        ]}
        with self.assertRaisesRegex(ValueError, r"VTX-A -> VTX-B -> VTX-A"):
            prever(proj, self.dias)


class TestRepositorio(unittest.TestCase):
    def test_toda_tarefa_aberta_tem_tamanho(self):
        proj, _ = carregar(str(RAIZ / "backlog"))
        sem = [t["id"] for t in proj["tarefas"] if t["status"] not in ("concluído", "cancelado") and t.get("fase") != "F0"
               and t.get("tamanho") not in ("P", "M", "G")]
        self.assertEqual(sem, [])

    def test_roadmap_tem_previsao(self):
        texto = (RAIZ / "knowledge/ROADMAP.md").read_text(encoding="utf-8")
        self.assertIn("## Previsão de conclusão", texto)
        self.assertIn("**Geral, só executáveis", texto)
        self.assertIn("**Fora dos pilotos (F11/F13), só executáveis", texto)
        self.assertIn("Executáveis (tarefas; unidades)", texto)
        self.assertIn("unidades de esforço", texto)
        self.assertNotIn("63 tarefas)", texto)
        self.assertIn("previsao_backlog.py", (RAIZ / "knowledge/gestao/estimativas.md").read_text(encoding="utf-8"))

    def test_roadmap_versionado_corresponde_ao_gerador(self):
        texto = (RAIZ / "knowledge/ROADMAP.md").read_text(encoding="utf-8")
        self.assertEqual(gerar_conteudo(), texto)


if __name__ == "__main__":
    unittest.main()
