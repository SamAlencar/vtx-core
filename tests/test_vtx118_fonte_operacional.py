"""Contrato da reconciliação VTX-118 (fonte operacional, parcial nomeada)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class Vtx118FonteOperacionalTest(unittest.TestCase):
    def test_mestre_mantem_parcial_nomeada_com_bloqueio(self) -> None:
        mestre = (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
        trecho = mestre.split("- id: VTX-118", 1)[1].split("- id: VTX-093", 1)[0]
        self.assertIn("status: em andamento", trecho)
        self.assertIn("vtx-acompanhamento PR #18", trecho)
        self.assertIn("descarta segredo_ref", trecho)
        self.assertIn("VTX-096 (dono Samuel)", trecho)
        self.assertIn("chave JSON duplicada", trecho)
        self.assertIn("vtx-acompanhamento PR #22", trecho)

    def test_diario_uma_entrada_da_tarefa(self) -> None:
        diario = (RAIZ / "backlog" / "2026-12-17.yaml").read_text(encoding="utf-8")
        self.assertEqual(diario.count("- id: VTX-118"), 1)
        self.assertIn("private-project-connections", diario)

    def test_evidencia_com_reuso_e_limites(self) -> None:
        evidencia = (
            RAIZ / "docs" / "evidencias" / "vtx-118-fonte-operacional-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("parcial nomeada", evidencia)
        self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("8dcbe5259bb2f98042400a646008f3e17d60c248", evidencia)
        self.assertIn("VTX-096 (dono Samuel)", evidencia)

    def test_evidencia_catalogo_json_duplicado(self) -> None:
        evidencia = (
            RAIZ / "docs" / "evidencias"
            / "vtx-118-catalogo-json-duplicado-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("parcial nomeada", evidencia)
        self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("4ec164afdbb5882e08a5aebe0292d0638c3acff3", evidencia)
        self.assertIn("837e0e9b30e163b6f04e63d47f1c2ff09f948ae3", evidencia)
        self.assertIn("bcc4db8d", evidencia)
        self.assertIn("VTX-096 (dono Samuel)", evidencia)

    def test_evidencia_endurecimento_fonte(self) -> None:
        evidencia = (
            RAIZ / "docs" / "evidencias"
            / "vtx-118-endurecimento-fonte-2026-12-17.md"
        ).read_text(encoding="utf-8")
        self.assertIn("parcial nomeada", evidencia)
        self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("2fb86eb8d5e3521d2fa48c4fa5638bf61df437f8", evidencia)
        self.assertIn("94fa3165f7ff82d22e41e1547b57d3b3cebc67bb", evidencia)
        self.assertIn("d7ae877e04127d72c11c25413043069e23f25cc9", evidencia)
        self.assertIn("50099834357", evidencia)
        self.assertIn("50104955857", evidencia)
        self.assertIn("50104955895", evidencia)
        self.assertIn("Authorization: Token", evidencia)
        self.assertIn("VTX-096 (dono Samuel)", evidencia)
        mestre = (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
        trecho = mestre.split("- id: VTX-118", 1)[1].split("- id: VTX-093", 1)[0]
        self.assertIn("vtx-acompanhamento PR #25", trecho)
        self.assertIn("94fa3165f7ff82d22e41e1547b57d3b3cebc67bb", trecho)
        self.assertIn("d7ae877e04127d72c11c25413043069e23f25cc9", trecho)
        self.assertIn("status: em andamento", trecho)

    def test_frequencia_do_produtor_registrada(self) -> None:
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        ids = [registro["id"] for registro in registros]
        self.assertEqual(ids.count("2026-12-17-vtx-118-produtor-fonte-operacional"), 1)
        self.assertEqual(
            ids.count("2026-12-17-vtx-118-produtor-catalogo-json-duplicado"), 1
        )
        self.assertEqual(
            ids.count("2026-12-17-vtx-118-revisor-catalogo-json-duplicado"), 1
        )
        self.assertEqual(
            ids.count("2026-12-17-vtx-118-produtor-endurecimento-fonte"), 1
        )

    def test_frequencia_do_revisor_registrada(self) -> None:
        linhas = (
            RAIZ / "registro" / "frequencia-acesso" / "2026-12.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        registros = [json.loads(linha) for linha in linhas if linha.strip()]
        ids = [registro["id"] for registro in registros]
        revisor = [
            r for r in registros
            if r["id"] == "2026-12-17-vtx-118-revisor-reconciliacao"
        ]
        self.assertEqual(len(revisor), 1)
        self.assertEqual(revisor[0]["pr"], 687)
        self.assertEqual(revisor[0]["papel"], "revisor")
        self.assertEqual(revisor[0]["resultado"], "aprovado")
        self.assertEqual(revisor[0]["sucesso_fluxo"]["ci"], "verde")
        self.assertEqual(revisor[0]["sucesso_fluxo"]["desfecho_tarefa"], "parcial")
        self.assertEqual(
            ids.count("2026-12-17-vtx-118-produtor-endurecimento-fonte"), 1
        )
        self.assertEqual(
            ids.count("2026-12-17-vtx-091-revisor-reconciliacao"), 1
        )
        diario = (
            RAIZ / "backlog" / "2026-12-17.yaml"
        ).read_text(encoding="utf-8")
        self.assertEqual(diario.count("- id: VTX-118"), 1)
        self.assertEqual(diario.count("- id: VTX-091"), 1)
        self.assertIn("PR #687", diario)
        mestre = (RAIZ / "backlog" / "projeto.yaml").read_text(encoding="utf-8")
        self.assertIn("PR #687", mestre)
        self.assertIn("23ece5a20b4279a37aebda5141759610cc391c9c", mestre)


if __name__ == "__main__":
    unittest.main()
