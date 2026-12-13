"""VTX-271: o pacote de contexto aplica a matriz de capacidade."""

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
            "VTX-263": "pequeno",
            "VTX-264": "pequeno",
            "VTX-266": "médio",
            "VTX-267": "médio",
            "VTX-252": "médio",
            "VTX-272": "médio",
            "VTX-273": "médio",
        }
        for tid, perfil in esperados.items():
            with self.subTest(tarefa=tid):
                self.assertEqual(PERFIL_POR_TAREFA[tid][0], perfil)
                saida = pacote(tid, [tarefa(tid)])
                self.assertIn(f"Perfil recomendado: {perfil}", saida)

    def test_tarefa_sem_classificacao_nao_tem_perfil_inferido(self):
        saida = pacote("VTX-999", [tarefa("VTX-999")])
        self.assertIn("Perfil recomendado: não classificado", saida)
        self.assertNotIn("Perfil recomendado: pequeno", saida)
        self.assertNotIn("Perfil recomendado: médio", saida)

    def test_matriz_documenta_as_mesmas_tarefas(self):
        doc = (ROOT / "knowledge/processos/capacidade-e-escalacao.md").read_text(encoding="utf-8")
        linhas = [linha for linha in doc.splitlines() if linha.startswith("| VTX-")]
        documentados = {}
        for linha in linhas:
            colunas = [parte.strip() for parte in linha.strip("|").split("|")]
            tid = colunas[0].split(" — ", 1)[0]
            documentados[tid] = (colunas[1].lower(), colunas[2])
        for tid, (perfil, _janela, justificativa) in PERFIL_POR_TAREFA.items():
            with self.subTest(tarefa=tid):
                self.assertIn(tid, documentados)
                self.assertEqual(documentados[tid][0], perfil)
                self.assertEqual(documentados[tid][1], justificativa)


if __name__ == "__main__":
    unittest.main()
