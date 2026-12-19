"""Contrato VTX-031: mestre, diários e aceite LGPD reconciliados."""
import re
import unittest
from pathlib import Path

from scripts.backlog_lib import carregar, ler_yaml

RAIZ = Path(__file__).resolve().parents[1]
GUIA = RAIZ / "knowledge/seguranca/lgpd-compliance.md"
PRD = RAIZ / "projects/med-hub/docs/produto/PRD.md"


class TestVtx031Reconciliacao(unittest.TestCase):
    def test_mestre_e_status_efetivo_concluidos(self):
        with open(RAIZ / "backlog/projeto.yaml", encoding="utf-8") as arquivo:
            mestre = ler_yaml(arquivo)
        tarefa = next(t for t in mestre["tarefas"] if t["id"] == "VTX-031")
        self.assertEqual(tarefa["status"], "concluído")
        self.assertIn("dependência externa", tarefa["notas"])
        projeto, _dias = carregar(str(RAIZ / "backlog"))
        efetiva = next(t for t in projeto["tarefas"] if t["id"] == "VTX-031")
        self.assertEqual(efetiva["status"], "concluído")

    def test_diarios_registram_conclusao_e_reconciliacao(self):
        for dia in ("2026-12-05", "2026-12-17"):
            with open(RAIZ / f"backlog/{dia}.yaml", encoding="utf-8") as arquivo:
                diario = ler_yaml(arquivo)
            entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-031"]
            self.assertEqual(len(entradas), 1, dia)
            self.assertEqual(entradas[0]["status"], "concluído", dia)

    @unittest.skipUnless(
        PRD.is_file(),
        "PRD migrado em 2026-12-19 (VTX-187) para o repositório privado "
        "SamAlencar/4medco-med-hub; conteúdo conferido lá e no manifesto",
    )
    def test_aceite_checklist_med_hub_base_legal_por_dado(self):
        guia = GUIA.read_text(encoding="utf-8")
        self.assertIn("dependência externa", guia)
        secao = guia.split("## 3. Exemplo", 1)[1].split("## 4.", 1)[0]
        self.assertIn("Base legal", secao)
        prd = PRD.read_text(encoding="utf-8").split("## 8.", 1)[1]
        prd = prd.split("## 9.", 1)[0]
        dados = [
            re.sub(r"\*", "", linha.split("|")[1]).strip()
            for linha in prd.splitlines()
            if linha.startswith("|")
            and not linha.startswith("| Dado |")
            and not linha.startswith("|---")
        ]
        self.assertGreaterEqual(len(dados), 9)
        for dado in dados:
            self.assertIn(dado.split(" (")[0], secao, dado)

    def test_fora_do_roadmap_de_pendentes(self):
        roadmap = (RAIZ / "knowledge/ROADMAP.md").read_text(encoding="utf-8")
        self.assertNotIn("**VTX-031**", roadmap)


if __name__ == "__main__":
    unittest.main()
