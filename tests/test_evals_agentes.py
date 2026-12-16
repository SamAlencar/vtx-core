import unittest
from pathlib import Path

from scripts.evals_agentes import (
    RegistroInvalido,
    carregar_registro,
    formatar_resumo,
    resumir,
    validar_casos,
)

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "knowledge" / "processos" / "evals-agentes-registro.yaml"


def caso(pr=1, **alteracoes):
    base = {
        "pr": pr,
        "tarefa": "VTX-254",
        "titulo": "caso sintético",
        "aberto_em": "2026-12-15T10:00:00Z",
        "mesclado_em": "2026-12-15T11:00:00Z",
        "commits": 4,
        "arquivos": 2,
        "rodadas_veredito": 1,
        "veredito_final": "aprovado",
        "sincronizacoes": 1,
        "commits_correcao": 1,
        "ci_final": "19/19",
        "handoff_incompleto": False,
        "reabertura_observada": None,
    }
    base.update(alteracoes)
    return base


class TestEvalsAgentes(unittest.TestCase):
    def test_registro_real_valida_e_resume(self):
        registro = carregar_registro(REGISTRO)
        resumo = resumir(registro["casos"])
        self.assertEqual(resumo["casos"], 20)
        self.assertEqual(resumo["ci_final_verde"], 20)
        # Janela de seguimento de 7 dias ainda aberta: ausência não vira zero.
        self.assertEqual(resumo["reabertura_observados"], 0)
        self.assertIsNone(resumo["taxa_reabertura"])
        self.assertIn("não observável", formatar_resumo(resumo))

    def test_resumo_sintetico_formulas(self):
        casos = [
            caso(1),
            caso(
                2,
                mesclado_em="2026-12-15T13:00:00Z",
                commits=6,
                rodadas_veredito=2,
                veredito_final="aprovado_parcial",
                sincronizacoes=2,
                commits_correcao=2,
                ci_final="18/19",
                handoff_incompleto=True,
                reabertura_observada=True,
            ),
        ]
        resumo = resumir(casos)
        self.assertEqual(resumo["tempo_abertura_merge_h_mediana"], 2.0)
        self.assertEqual(resumo["retrabalho_por_pr"], 3.0)
        self.assertEqual(resumo["taxa_rodada_extra"], 0.5)
        self.assertEqual(resumo["taxa_handoff_incompleto"], 0.5)
        # Só o caso observado entra no denominador da reabertura.
        self.assertEqual(resumo["reabertura_observados"], 1)
        self.assertEqual(resumo["taxa_reabertura"], 1.0)
        self.assertEqual(resumo["ci_final_verde"], 1)

    def test_ausencia_sai_do_denominador(self):
        resumo = resumir([caso(1, handoff_incompleto=None)])
        self.assertEqual(resumo["handoff_observados"], 0)
        self.assertIsNone(resumo["taxa_handoff_incompleto"])

    def test_caso_invalido_recusado(self):
        invalidos = [
            [caso(1), caso(1)],  # PR duplicado
            [caso(1, veredito_final="mais ou menos")],
            [caso(1, sincronizacoes=3, commits_correcao=2)],  # excede commits
            [caso(1, mesclado_em="2026-12-15T09:00:00Z")],  # merge antes da abertura
            [caso(1, aberto_em="2026-12-15T10:00:00")],  # sem fuso
            [caso(1, ci_final="verde")],
            [caso(1, ci_final="20/19")],
            [caso(1, handoff_incompleto="talvez")],
            [{k: v for k, v in caso(1).items() if k != "titulo"}],
            [],
        ]
        for casos in invalidos:
            with self.subTest(casos=casos):
                with self.assertRaises(RegistroInvalido):
                    validar_casos(casos)


if __name__ == "__main__":
    unittest.main()
