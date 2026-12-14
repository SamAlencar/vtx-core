"""VTX-271: o pacote de contexto aplica a matriz de capacidade."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from pacote_contexto import PERFIL_POR_TAREFA, pacote


def tarefa(tid):
    return {
        "id": tid,
        "titulo": "Tarefa simulada de teste",
        "status": "em andamento",
        "prioridade": 1,
        "area": "Processo",
        "responsavel": "agente-orquestrador",
        "entregavel": "knowledge/processos/capacidade-e-escalacao.md",
        "notas": "Aceite: pacote deve incluir o perfil recomendado.",
        "depende_de": [],
    }


class TestCapacidadePacoteContexto(unittest.TestCase):
    def test_tarefas_reais_tem_perfil_explicito(self):
        esperados = {
            "VTX-283": "pequeno",
            "VTX-263": "pequeno",
            "VTX-264": "pequeno",
            "VTX-266": "médio",
            "VTX-267": "médio",
            "VTX-252": "médio",
            "VTX-272": "médio",
            "VTX-273": "médio",
            "VTX-255": "médio",
            "VTX-260": "médio",
            "VTX-269": "médio",
            "VTX-271": "médio",
            "VTX-276": "médio",
            "VTX-300": "médio",
        }
        for tid, perfil in esperados.items():
            with self.subTest(tarefa=tid):
                self.assertEqual(PERFIL_POR_TAREFA[tid][0], perfil)
                saida = pacote(tid, [tarefa(tid)])
                self.assertIn("Responsável cadastrado: agente-orquestrador", saida)
                self.assertIn("Papel: orquestrador", saida)
                self.assertIn(f"Perfil recomendado: {perfil}", saida)

    def test_matriz_operacional_cobre_tarefas_classificadas(self):
        doc = (ROOT / "knowledge/processos/capacidade-e-escalacao.md").read_text(encoding="utf-8")
        for tid in PERFIL_POR_TAREFA:
            with self.subTest(tarefa=tid):
                self.assertIn(f"| {tid} |", doc)
        self.assertIn("Contexto mínimo", doc)
        self.assertIn("Ferramentas e evidências", doc)
        self.assertIn("Lote máximo inicial", doc)
        self.assertIn("Decompor ou escalar quando", doc)
        self.assertIn("até 5 documentos por lote", doc)
        self.assertIn("qualquer necessidade de escrita", doc)

    def test_tarefa_sem_classificacao_nao_tem_perfil_inferido(self):
        saida = pacote("VTX-999", [tarefa("VTX-999")])
        self.assertIn("Perfil recomendado: não classificado", saida)
        self.assertNotIn("Perfil recomendado: pequeno", saida)
        self.assertNotIn("Perfil recomendado: médio", saida)

    def test_matriz_documenta_as_mesmas_tarefas(self):
        doc = (ROOT / "knowledge/processos/capacidade-e-escalacao.md").read_text(encoding="utf-8")
        documentados = {}
        for linha in doc.splitlines():
            match = re.match(r"- \*\*(VTX-\d+) — .*?:\*\* (pequeno|médio|grande); (.+)\.$", linha)
            if match:
                documentados[match.group(1)] = (match.group(2), match.group(3))
        for tid, (perfil, _janela, justificativa) in PERFIL_POR_TAREFA.items():
            with self.subTest(tarefa=tid):
                self.assertIn(tid, documentados)
                self.assertEqual(documentados[tid], (perfil, justificativa))


if __name__ == "__main__":
    unittest.main()
