"""VTX-287: cliente nasce com instrucoes proprias (fechamento formal).

O aceite funcional entrou no PR #241 (merge 240c66e9) e o diario de
2026-12-14 registrou a tarefa como concluida, mas o mestre seguia
``a fazer``. Este contrato prova o aceite na arvore atual e trava a
reconciliacao mestre/diario para a divergencia nao voltar.
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE = RAIZ / "templates/projeto"


class TestInstrucoesDoCliente(unittest.TestCase):
    def test_instrucoes_para_humano_e_agentes(self):
        texto = (TEMPLATE / "docs/instrucoes-de-uso.md").read_text(
            encoding="utf-8"
        )
        for termo in (
            "## Para a pessoa responsável",
            "## Para agentes",
            "**A0:**",
            "**A1:**",
            "**A2:**",
            "**A3:**",
            "## Segurança e dados",
            "## Entrega e retomada",
            "fixtures sintéticas",
            "Quem produz não aprova o próprio trabalho",
        ):
            self.assertIn(termo, texto)

    def test_instrucoes_sao_arquivo_gerido_sincronizado(self):
        sincronizar = (RAIZ / "scripts/sincronizar_regras.py").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            '"templates/projeto/docs/instrucoes-de-uso.md",\n'
            '        "docs/instrucoes-de-uso.md",',
            sincronizar,
        )
        inventario = (RAIZ / "templates/INVENTARIO.json").read_text(
            encoding="utf-8"
        )
        self.assertIn('"docs/instrucoes-de-uso.md"', inventario)

    def test_entrada_do_template_aponta_as_instrucoes(self):
        for nome in ("README.md", "AGENTS.md"):
            texto = (TEMPLATE / nome).read_text(encoding="utf-8")
            self.assertIn("](docs/instrucoes-de-uso.md)", texto, nome)


class TestReconciliacaoDoFechamento(unittest.TestCase):
    def test_mestre_e_diario_concluidos(self):
        mestre = (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        bloco = re.search(
            r"- id: VTX-287\n(.*?)(?=\n- id: VTX-)", mestre, re.S
        )
        self.assertIsNotNone(bloco)
        self.assertIn("status: concluído", bloco.group(1))
        self.assertIn("vtx-287-fechamento-formal-2026-12-19.md", bloco.group(1))
        diario = (RAIZ / "backlog/2026-12-19.yaml").read_text(encoding="utf-8")
        entrada = re.search(
            r"  - id: VTX-287\n(.*?)(?=\n  - id: VTX-|\Z)", diario, re.S
        )
        self.assertIsNotNone(entrada)
        self.assertIn('status: "concluído"', entrada.group(1))

    def test_evidencia_registrada_no_index(self):
        index = (RAIZ / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn(
            "../docs/evidencias/vtx-287-fechamento-formal-2026-12-19.md",
            index,
        )


if __name__ == "__main__":
    unittest.main()
