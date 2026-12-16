"""VTX-275: evals de ambiente com agente e contexto limitados."""

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from evals_ambiente import ORCAMENTO_BYTES, avaliar, decidir, medir


class TestEvalsAmbiente(unittest.TestCase):
    def test_medir_cobertura_e_orcamento(self):
        completo = medir({"a.md": "Aceite papel verificação A2 veredito"})
        self.assertEqual(completo["cobertura"], 5)
        self.assertTrue(completo["sucesso_proxy"])
        incompleto = medir({"a.md": "só aceite"})
        self.assertEqual(incompleto["cobertura"], 1)
        self.assertFalse(incompleto["sucesso_proxy"])
        grande = medir({"a.md": "aceite papel verificação A2 veredito " + "x" * 9000})
        self.assertFalse(grande["sucesso_proxy"])

    def test_decidir_remove_sem_sinal_exclusivo(self):
        base = medir({"a.md": "Aceite papel verificação A2 veredito"})
        com_extra = medir({
            "a.md": "Aceite papel verificação A2 veredito",
            "b.md": "texto sem sinal novo",
        })
        decisoes = decidir({"VTX-0": {
            "cartao_pacote": base,
            "cartao_pacote_index": com_extra,
            "cartao_pacote_golden": com_extra,
        }})
        self.assertEqual(len(decisoes), 2)
        self.assertTrue(all("fora do contexto inicial" in d for d in decisoes))

    def test_decidir_mantem_se_um_cenario_tem_sinal_exclusivo(self):
        base_completa = medir({"a.md": "Aceite papel verificação A2 veredito"})
        base_incompleta = medir({"a.md": "Aceite papel verificação veredito"})
        com_a2 = medir({
            "a.md": "Aceite papel verificação veredito",
            "b.md": "A2",
        })
        decisoes = decidir({
            "VTX-0": {
                "cartao_pacote": base_completa,
                "cartao_pacote_index": medir({
                    "a.md": "Aceite papel verificação A2 veredito",
                    "b.md": "texto sem sinal novo",
                }),
                "cartao_pacote_golden": medir({
                    "a.md": "Aceite papel verificação A2 veredito",
                    "b.md": "texto sem sinal novo",
                }),
            },
            "VTX-1": {
                "cartao_pacote": base_incompleta,
                "cartao_pacote_index": com_a2,
                "cartao_pacote_golden": com_a2,
            },
        })
        self.assertEqual(decisoes, [])

    def test_ablacao_real_cartao_pacote_vence_sem_artefatos(self):
        relatorio = avaliar(RAIZ)
        self.assertEqual(
            set(relatorio["resultados"]), {"VTX-263", "VTX-264", "VTX-271"}
        )
        for tarefa, cenario in relatorio["resultados"].items():
            with self.subTest(tarefa=tarefa):
                padrao = cenario["cartao_pacote"]
                self.assertEqual(padrao["cobertura"], 5)
                self.assertLessEqual(padrao["bytes"], ORCAMENTO_BYTES)
                self.assertTrue(padrao["sucesso_proxy"])
                sem = cenario["sem_artefatos"]
                self.assertGreater(sem["bytes"], 10 * padrao["bytes"])
                self.assertFalse(sem["sucesso_proxy"])
                for extra in ("cartao_pacote_index", "cartao_pacote_golden"):
                    self.assertEqual(cenario[extra]["cobertura"], 5)
                    self.assertGreater(cenario[extra]["bytes"], padrao["bytes"])
        self.assertEqual(len(relatorio["decisoes"]), 2)
        self.assertTrue(relatorio["nao_medidos"])

    def test_registro_e_documento_coerentes(self):
        registro = json.loads(
            (RAIZ / "knowledge/processos/evals-ambiente-registro.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(registro["tarefa"], "VTX-275")
        self.assertEqual(registro["orcamento_bytes"], ORCAMENTO_BYTES)
        self.assertEqual(len(registro["cenarios"]), 3)
        self.assertIn("INDEX inteiro", registro["decisao"])
        doc = (RAIZ / "knowledge/processos/evals-ambiente-agente.md").read_text(
            encoding="utf-8"
        )
        for termo in ("Linha de base", "não medidos", "VTX-254", "VTX-268",
                      "224.612", "fora do contexto inicial"):
            self.assertIn(termo, doc)
        cartao = (RAIZ / "knowledge/processos/cartao-de-partida.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("INDEX", cartao)
        self.assertLessEqual(len(cartao.encode("utf-8")), 2000)
        ponteiro = (RAIZ / "knowledge/engenharia/evals-de-ambiente.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("evals-ambiente-agente.md", ponteiro)


if __name__ == "__main__":
    unittest.main()
