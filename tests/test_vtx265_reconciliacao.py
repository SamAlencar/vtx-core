"""Contrato VTX-265: mestre, diários e aceite do INDEX reconciliados."""
import json
import sys
import unittest
from pathlib import Path

from scripts.backlog_lib import carregar, ler_yaml

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from validar_index import buscar  # noqa: E402


class TestVtx265Reconciliacao(unittest.TestCase):
    def test_mestre_e_status_efetivo_concluidos(self):
        with open(RAIZ / "backlog/projeto.yaml", encoding="utf-8") as arquivo:
            mestre = ler_yaml(arquivo)
        tarefa = next(t for t in mestre["tarefas"] if t["id"] == "VTX-265")
        self.assertEqual(tarefa["status"], "concluído")
        self.assertEqual(tarefa["entregavel"], "knowledge/INDEX.md")
        self.assertIn("PR #181", tarefa["notas"])
        self.assertIn("Reconciliação 2026-12-17", tarefa["notas"])
        projeto, _dias = carregar(str(RAIZ / "backlog"))
        efetiva = next(t for t in projeto["tarefas"] if t["id"] == "VTX-265")
        self.assertEqual(efetiva["status"], "concluído")

    def test_diarios_registram_conclusao_e_reconciliacao(self):
        for dia in ("2026-12-13", "2026-12-17"):
            with open(RAIZ / f"backlog/{dia}.yaml", encoding="utf-8") as arquivo:
                diario = ler_yaml(arquivo)
            entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-265"]
            self.assertEqual(len(entradas), 1, dia)
            self.assertEqual(entradas[0]["status"], "concluído", dia)

    def test_aceite_classificacao_integral_e_intencao_top3(self):
        registro = json.loads(
            (RAIZ / "knowledge/roteamento.json").read_text(encoding="utf-8")
        )
        roteaveis = {doc["caminho"] for doc in registro["documentos"]}
        excluidos = {item["caminho"] for item in registro["fora_roteamento"]}
        self.assertFalse(roteaveis & excluidos)
        for item in registro["fora_roteamento"]:
            self.assertTrue(item["motivo"].strip(), item["caminho"])
        inventario = {
            caminho.relative_to(RAIZ).as_posix()
            for caminho in (RAIZ / "knowledge").rglob("*.md")
        }
        self.assertEqual(roteaveis | excluidos, inventario)
        esperados = {item["esperado"] for item in registro["intencoes"]}
        self.assertEqual(esperados, roteaveis)
        for intencao in registro["intencoes"]:
            self.assertIn(
                intencao["esperado"],
                buscar(intencao["consulta"], registro["documentos"]),
                intencao["consulta"],
            )

    def test_fora_do_roadmap_de_pendentes(self):
        roadmap = (RAIZ / "knowledge/ROADMAP.md").read_text(encoding="utf-8")
        self.assertNotIn("**VTX-265**", roadmap)


if __name__ == "__main__":
    unittest.main()
