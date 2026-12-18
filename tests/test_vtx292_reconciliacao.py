"""Contrato VTX-292: mestre, diários e fluxo por conta de serviço."""

import re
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
        for dia in ("2026-12-15", "2026-12-17", "2026-12-18"):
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
        self.assertEqual(roadmap.count("**VTX-292**"), 1)
        self.assertIn(
            "**VTX-292** (M) Login em ferramenta externa por conta de "
            "serviço → `knowledge/operacao/contas-de-servico.md`",
            roadmap,
        )

    def test_entrada_unica_com_status_unico_no_texto_bruto(self):
        # Uma segunda entrada ou um segundo status no bloco esconderia
        # a parcial atrás de um fechamento que não aconteceu.
        for caminho, indentacao in (
            ("backlog/projeto.yaml", ""),
            ("backlog/2026-12-17.yaml", "  "),
        ):
            with self.subTest(caminho=caminho):
                bruto = (RAIZ / caminho).read_text(encoding="utf-8")
                inicios = [
                    m.start()
                    for m in re.finditer(
                        rf"^{indentacao}- id: VTX-292$", bruto, re.MULTILINE
                    )
                ]
                self.assertEqual(len(inicios), 1)
                resto = bruto[inicios[0]:]
                proxima = re.search(
                    rf"^{indentacao}- id: VTX-", resto[1:], re.MULTILINE
                )
                bloco = resto[: proxima.start() + 1] if proxima else resto
                status = re.findall(
                    rf"^{indentacao}  status: (.+)$", bloco, re.MULTILINE
                )
                self.assertEqual(len(status), 1)
                self.assertIn("em andamento", status[0])
                self.assertNotIn("concluído", status[0])

    def test_evidencia_do_endurecimento_com_reuso_e_limite(self):
        evidencia = (
            RAIZ
            / "docs/evidencias/vtx-292-endurecimento-contrato-2026-12-17.md"
        ).read_text(encoding="utf-8")
        for termo in (
            "Parcial nomeada, não concluída",
            "Declaração de reuso",
            "Dono Samuel",
            "Sem A2 executada",
            "isolamento multi-tenant e retenção de auditoria",
        ):
            self.assertIn(termo, evidencia, termo)
        guia = GUIA.read_text(encoding="utf-8")
        self.assertIn("cláusulas contraditórias", guia)
        self.assertIn("checklist sem item pré-marcado", guia)


if __name__ == "__main__":
    unittest.main()
