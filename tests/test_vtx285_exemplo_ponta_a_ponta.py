"""Contrato da VTX-285: walkthrough reproduzível, contagem e parcial honesta.

O exemplo sintético da evidência prova as regras de contagem (tempos
separados somando o ciclo; aprovações por ato). A execução real nos
editores do Samuel (VTX-279) segue pendente: este teste falha se alguém
marcar o aceite completo sem essa evidência.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "knowledge/engenharia/golden-paths.md"
EVIDENCIA = ROOT / "docs/evidencias/vtx-285-exemplo-ponta-a-ponta-2026-12-17.md"


def ler(caminho):
    return caminho.read_text(encoding="utf-8")


class TestVTX285(unittest.TestCase):
    def test_walkthrough_identico_para_os_dois_editores(self):
        texto = ler(GOLDEN)
        self.assertIn("Walkthrough reproduzível nos dois editores", texto)
        for trecho in (
            "Cursor e VS Code",
            "o que carregou e o que não",
            "mesmo texto nos dois editores",
            "veredito na HEAD exata",
            "merged=true",
            "VTX-279",
        ):
            self.assertIn(trecho, texto)

    def test_tempos_separados_e_aprovacao_por_ato(self):
        texto = ler(GOLDEN)
        for trecho in (
            "**tempo ativo**",
            "**espera humana**",
            "**espera de CI/revisão**",
            "**tempo de ciclo do PR**",
            "não mede esforço nem tempo de editor",
            "Aprovações contadas por ato",
            "silêncio",
            "não contam como aprovação",
        ):
            self.assertIn(trecho, texto)

    def test_exemplo_sintetico_fecha_as_somas(self):
        texto = ler(EVIDENCIA)
        blocos = re.findall(r"editor: (\S+)\n(.*?)(?=\n  - editor:|\n```)",
                            texto, re.DOTALL)
        self.assertEqual([b[0] for b in blocos],
                         ["cursor-sintetico", "vscode-sintetico"])
        for editor, corpo in blocos:
            with self.subTest(editor=editor):
                numeros = {
                    chave: int(valor)
                    for chave, valor in re.findall(r"(\w+_min): (\d+)", corpo)
                }
                partes = sum(
                    numeros[chave]
                    for chave in (
                        "ativo_min",
                        "espera_humana_min",
                        "espera_ci_min",
                        "revisao_min",
                    )
                )
                self.assertEqual(partes, numeros["ciclo_pr_min"])
                atos = re.findall(r"^      - ", corpo, re.MULTILINE)
                self.assertEqual(len(atos), 2)

    def test_parcial_nomeada_sem_aceite_fabricado(self):
        golden = ler(GOLDEN)
        self.assertIn("VTX-285 permanece parcial/em andamento", golden)
        for pendente in (
            "- [ ] Execução real identificada no Cursor",
            "- [ ] Execução real identificada no VS Code",
            "- [ ] Tempo ativo medido separadamente em cada editor",
            "- [ ] Aprovações contadas por execução",
            "- [ ] Walkthrough executado nos dois editores reais",
        ):
            self.assertIn(pendente, golden)
        evidencia = ler(EVIDENCIA)
        self.assertIn("parcial nomeada, não", evidencia)
        self.assertIn("dono Samuel, piloto VTX-279", evidencia)
        self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("não é evidência real", evidencia)

    def test_mestre_e_diario_em_andamento_uma_entrada(self):
        mestre = ler(ROOT / "backlog/projeto.yaml")
        bloco = mestre.split("- id: VTX-285\n", 1)[1].split("\n- id:", 1)[0]
        self.assertIn("status: em andamento", bloco)
        self.assertIn("walkthrough reproduzível", bloco)
        diario = ler(ROOT / "backlog/2026-12-17.yaml")
        self.assertEqual(diario.count("- id: VTX-285"), 1)
        entrada = diario.split("- id: VTX-285", 1)[1]
        self.assertIn('status: "em andamento"', entrada)
        self.assertIn("VTX-279", entrada)


if __name__ == "__main__":
    unittest.main()
