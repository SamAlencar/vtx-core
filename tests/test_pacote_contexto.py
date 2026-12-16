"""VTX-271: o pacote de contexto aplica a matriz de capacidade."""

import contextlib
import io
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

    def test_sem_duplicidade_nem_tarefa_extra_no_documento(self):
        doc = (ROOT / "knowledge/processos/capacidade-e-escalacao.md").read_text(encoding="utf-8")
        bullets = re.findall(r"^- \*\*(VTX-\d+) — ", doc, re.MULTILINE)
        linhas = re.findall(r"^\| (VTX-\d+) \|", doc, re.MULTILINE)
        self.assertEqual(sorted(bullets), sorted(PERFIL_POR_TAREFA))
        self.assertEqual(len(bullets), len(set(bullets)))
        self.assertEqual(sorted(linhas), sorted(PERFIL_POR_TAREFA))
        self.assertEqual(len(linhas), len(set(linhas)))

    def test_janela_coerente_com_tabela_de_perfis(self):
        doc = (ROOT / "knowledge/processos/capacidade-e-escalacao.md").read_text(encoding="utf-8")
        janelas = {}
        for linha in doc.splitlines():
            match = re.match(r"\| (Pequeno|Médio|Grande) \| ([^|]+) \|", linha)
            if match:
                janelas[match.group(1).lower()] = match.group(2).strip().removesuffix(" tokens")
        self.assertEqual(set(janelas), {"pequeno", "médio", "grande"})
        for tid, (perfil, janela, justificativa) in PERFIL_POR_TAREFA.items():
            with self.subTest(tarefa=tid):
                self.assertEqual(janela.removesuffix(" tokens"), janelas[perfil])
                self.assertTrue(justificativa.strip())

    def test_classificadas_existem_no_mestre_e_sensiveis_minimo_medio(self):
        from backlog_lib import carregar

        projeto, _dias = carregar(ROOT / "backlog")
        por_id = {t["id"]: t for t in projeto["tarefas"]}
        ordem = {"pequeno": 0, "médio": 1, "grande": 2}
        for tid, (perfil, _janela, _justificativa) in PERFIL_POR_TAREFA.items():
            with self.subTest(tarefa=tid):
                self.assertIn(tid, por_id)
        # Segurança/supply chain nunca abaixo de médio (regra da matriz).
        for tid in ("VTX-252", "VTX-273"):
            self.assertGreaterEqual(ordem[PERFIL_POR_TAREFA[tid][0]], ordem["médio"])
            self.assertIn("revisão independente", PERFIL_POR_TAREFA[tid][2])

    def test_pacotes_reais_pequenos_adicionais(self):
        from pacote_contexto import main

        casos = {
            "VTX-263": "escopo fechado e verificação automática",
            "VTX-264": "pacote fechado e verificação automática",
        }
        for tid, justificativa in casos.items():
            with self.subTest(tarefa=tid):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    main(["pacote_contexto.py", tid])
                saida = buf.getvalue()
                self.assertIn(
                    f"Perfil recomendado: pequeno (até ~32 mil tokens) — {justificativa}",
                    saida,
                )
                self.assertIn("Aceite:", saida)
                self.assertLessEqual(len(saida), 6000)


if __name__ == "__main__":
    unittest.main()
