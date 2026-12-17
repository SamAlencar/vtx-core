"""Contrato da reconciliação VTX-117 (endurecimento do painel Markdown)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class Vtx117EndurecimentoPainelTest(unittest.TestCase):
    def test_mestre_mantem_concluida_com_endurecimento(self) -> None:
        mestre = (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
        trecho = mestre.split("- id: VTX-117", 1)[1].split("- id: VTX-095", 1)[0]
        self.assertIn("status: concluído", trecho)
        self.assertIn("vtx-acompanhamento PR #26", trecho)
        self.assertIn("21988fd8d23bbb2797eb638505260611c2fcc42f", trecho)
        self.assertIn("844741fd3037f6920668af26c0c4eb35c9364c23", trecho)
        self.assertIn("A2 próprio de Samuel", trecho)

    def test_diario_uma_entrada_da_tarefa(self) -> None:
        diario = (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        self.assertEqual(diario.count("- id: VTX-117"), 1)
        self.assertIn("check de conexão não declarada", diario)

    def test_evidencia_com_reuso_e_limites(self) -> None:
        evidencia = (
            RAIZ / "docs" / "evidencias"
            / "vtx-117-endurecimento-painel-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("carregar_manifesto", evidencia)
        self.assertIn("21988fd8d23bbb2797eb638505260611c2fcc42f", evidencia)
        self.assertIn("844741fd3037f6920668af26c0c4eb35c9364c23", evidencia)
        self.assertIn("Correção do revisor", evidencia)
        self.assertIn("A2 próprio de Samuel", evidencia)
        self.assertIn("0 concluídas", evidencia)

    def test_frequencia_do_produtor_registrada(self) -> None:
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        ids = [registro["id"] for registro in registros]
        self.assertEqual(
            ids.count("2026-12-17-vtx-117-produtor-endurecimento-painel"), 1
        )
        self.assertEqual(
            ids.count("2026-12-17-vtx-117-revisor-endurecimento-painel"), 1
        )
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
