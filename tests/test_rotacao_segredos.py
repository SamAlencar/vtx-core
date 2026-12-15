import json
import unittest

from scripts.ensaiar_rotacao_segredos import _simular, executar_ensaio


class TestRotacaoSegredos(unittest.TestCase):
    def test_ensaio_sintetico_comprova_cutover_revogacao_e_rollback(self):
        resultado = _simular(
            "sintetico-antigo-nao-real",
            "sintetico-candidato-falho-nao-real",
            "sintetico-novo-nao-real",
        )

        self.assertEqual(resultado["resultado"], "sucesso")
        self.assertTrue(resultado["antiga_rejeitada"])
        self.assertTrue(resultado["nova_validada"])
        self.assertTrue(resultado["rollback_pre_revogacao"])
        self.assertFalse(resultado["valores_secretos_emitidos"])
        self.assertFalse(resultado["credencial_real_utilizada"])
        self.assertFalse(resultado["arquivos_gravados"])
        self.assertFalse(resultado["servicos_externos_acessados"])
        self.assertGreaterEqual(resultado["tempo_decorrido_ms"], 0)
        self.assertEqual(
            [etapa["etapa"] for etapa in resultado["etapas"]],
            [
                "credencial_antiga",
                "rollback_pre_revogacao",
                "validacao_nova",
                "cutover",
                "revogacao_antiga",
                "teste_negativo_antiga",
                "teste_positivo_nova",
            ],
        )

    def test_saida_sanitizada_nao_contem_valores_sinteticos(self):
        valores = (
            "sintetico-antigo-nao-real",
            "sintetico-candidato-falho-nao-real",
            "sintetico-novo-nao-real",
        )
        saida = json.dumps(_simular(*valores), sort_keys=True)
        for valor in valores:
            self.assertNotIn(valor, saida)

    def test_ensaio_publico_gera_valores_descartaveis_e_mede_tempo(self):
        resultado = executar_ensaio()
        self.assertEqual(resultado["resultado"], "sucesso")
        self.assertGreaterEqual(resultado["tempo_decorrido_ms"], 0)
        self.assertFalse(resultado["valores_secretos_emitidos"])
        self.assertTrue(resultado["antiga_rejeitada"])
        self.assertTrue(resultado["nova_validada"])

    def test_recusa_valores_repetidos_ou_vazios(self):
        with self.assertRaises(ValueError):
            _simular("igual", "igual", "outro")
        with self.assertRaises(ValueError):
            _simular("antigo", "", "novo")


if __name__ == "__main__":
    unittest.main()
