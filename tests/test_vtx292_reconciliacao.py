"""Contrato VTX-292: mestre, diários e fluxo por conta de serviço."""

import unittest
from pathlib import Path

from scripts.backlog_lib import ler_yaml

RAIZ = Path(__file__).resolve().parents[1]
GUIA = RAIZ / "knowledge/operacao/contas-de-servico.md"
MAPA = RAIZ / "knowledge/operacao/contas-e-acessos.md"


class TestVtx292Reconciliacao(unittest.TestCase):
    def test_mestre_em_andamento_com_pendencia_nomeada(self):
        with open(RAIZ / "backlog/projeto.yaml", encoding="utf-8") as arquivo:
            mestre = ler_yaml(arquivo)
        tarefa = next(t for t in mestre["tarefas"] if t["id"] == "VTX-292")
        self.assertEqual(tarefa["status"], "em andamento")
        self.assertEqual(
            tarefa["entregavel"], "knowledge/operacao/contas-de-servico.md"
        )
        self.assertIn("PR #464", tarefa["notas"])
        self.assertIn("dono Samuel", tarefa["notas"])

    def test_diarios_registram_parcial_sem_duplicar(self):
        for dia in ("2026-12-15", "2026-12-17"):
            with open(RAIZ / f"backlog/{dia}.yaml", encoding="utf-8") as arquivo:
                diario = ler_yaml(arquivo)
            entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-292"]
            self.assertEqual(len(entradas), 1, dia)
            self.assertEqual(entradas[0]["status"], "em andamento", dia)

    def test_aceite_fluxo_aprovado_sem_conta_pessoal(self):
        guia = GUIA.read_text(encoding="utf-8")
        for termo in (
            "Nunca usar, compartilhar, delegar, armazenar ou operar a "
            "conta pessoal do Samuel",
            "aprovação A2 individual do Samuel",
            "Sem aprovação documentada, não autenticar nem testar login",
            "somente leitura por padrão",
        ):
            self.assertIn(termo, guia, termo)

    def test_nenhuma_conta_provisionada_e_pendente_no_roadmap(self):
        mapa = MAPA.read_text(encoding="utf-8")
        self.assertIn("Nenhuma provisionada ou confirmada", mapa)
        roadmap = (RAIZ / "knowledge/ROADMAP.md").read_text(encoding="utf-8")
        self.assertIn("**VTX-292**", roadmap)


if __name__ == "__main__":
    unittest.main()
