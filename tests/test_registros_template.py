"""Registros de acompanhamento no template de projeto (decisão 2026-12-19).

Projeto novo nasce acompanhável: mesmo formato do core, sem regra
divergente, e AGENTS do template dizendo quando registrar cada arquivo.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TPL = RAIZ / "templates" / "projeto"

REGISTROS = [
    "backlog/projeto.yaml",
    "backlog/SCHEMA.md",
    "backlog/exemplo-diario.yaml",
    "backlog/decisoes.yaml",
    "registro/aprovacoes.yaml",
    "registro/frequencia-acesso/README.md",
    "registro/frequencia-acesso/esquema.json",
    "docs/evidencias/README.md",
    "docs/perfil-projeto.yaml",
]


class TestRegistrosTemplate(unittest.TestCase):
    def test_registros_existem(self):
        for rel in REGISTROS:
            self.assertTrue((TPL / rel).is_file(), rel)

    def test_esquema_frequencia_igual_ao_core(self):
        tpl = json.loads(
            (TPL / "registro/frequencia-acesso/esquema.json").read_text(
                encoding="utf-8"
            )
        )
        core = json.loads(
            (RAIZ / "registro/frequencia-acesso/esquema.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(tpl, core)

    def test_agents_diz_quando_registrar_e_compartilhados(self):
        agents = (TPL / "AGENTS.md").read_text(encoding="utf-8")
        for trecho in (
            "Registros de acompanhamento",
            "backlog/projeto.yaml",
            "backlog/decisoes.yaml",
            "registro/aprovacoes.yaml",
            "docs/evidencias/",
            "registro/frequencia-acesso/AAAA-MM.jsonl",
            "docs/perfil-projeto.yaml",
            "Arquivos\ncompartilhados",
        ):
            self.assertIn(trecho, agents)

    def test_perfil_aponta_registros(self):
        perfil = (TPL / "docs/perfil-projeto.yaml").read_text(encoding="utf-8")
        for trecho in ("backlog: backlog/projeto.yaml", "decisoes:", "evidencias:"):
            self.assertIn(trecho, perfil)

    def test_sem_dado_de_cliente_nos_registros(self):
        for rel in REGISTROS:
            texto = (TPL / rel).read_text(encoding="utf-8")
            self.assertNotIn("samuel.vtxsystems", texto, rel)


if __name__ == "__main__":
    unittest.main()
