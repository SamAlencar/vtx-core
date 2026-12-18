"""Contrato da revalidacao VTX-162 em 18/12/2026."""

import json
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidencias/vtx-162-revalidacao-2026-12-18.md"


class TestVTX162Revalidacao(unittest.TestCase):
    def test_evidencia_nomeia_estado_e_donos(self):
        text = EVIDENCE.read_text(encoding="utf-8")
        for trecho in (
            "22/22 concluídos com sucesso",
            "PR #634",
            "PR #656",
            "PR #671",
            "VTX-162 **não está concluída**",
            "Samuel:",
            "Advogado + VTX-160",
            "Produto:",
            "VTX-163",
            "Declaração de reuso",
            "Frequência de acesso",
        ):
            self.assertIn(trecho, text)

    def test_backlog_roadmap_e_frequencia_reconciliados(self):
        master = yaml.safe_load(
            (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefas = [x for x in master["tarefas"] if x["id"] == "VTX-162"]
        self.assertEqual(len(tarefas), 1)
        self.assertEqual(tarefas[0]["status"], "aguardando")
        diario = yaml.safe_load(
            (ROOT / "backlog/2026-12-18.yaml").read_text(encoding="utf-8")
        )
        entradas = [x for x in diario["tarefas"] if x["id"] == "VTX-162"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")
        roadmap = (ROOT / "knowledge/ROADMAP.md").read_text(encoding="utf-8")
        self.assertIn("**VTX-162**", roadmap)
        registros = [
            json.loads(linha)
            for linha in (ROOT / "registro/frequencia-acesso/2026-12.jsonl")
            .read_text(encoding="utf-8")
            .splitlines()
            if linha.strip()
        ]
        ids = [x["id"] for x in registros]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("2026-12-18-vtx-162-produtor-revalidacao", ids)


if __name__ == "__main__":
    unittest.main()
