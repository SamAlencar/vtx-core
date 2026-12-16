import json
import unittest

from scripts.ensaiar_rotacao_segredos import (
    ESCOPO_EXIGIDO,
    AutoridadeSintetica,
    RecusaRotacao,
    _simular,
    executar_ensaio,
)

VALORES = (
    "sintetico-antigo-nao-real",
    "sintetico-candidato-falho-nao-real",
    "sintetico-novo-nao-real",
)


class TestRotacaoSegredos(unittest.TestCase):
    def test_ensaio_sintetico_comprova_cutover_revogacao_e_rollback(self):
        resultado = _simular(*VALORES)

        self.assertEqual(resultado["resultado"], "sucesso")
        self.assertTrue(resultado["antiga_rejeitada"])
        self.assertTrue(resultado["nova_validada"])
        self.assertTrue(resultado["rollback_pre_revogacao"])
        self.assertTrue(resultado["rollback_pos_revogacao_recusado"])
        self.assertTrue(resultado["candidata_sem_escopo_recusada"])
        self.assertTrue(resultado["revogacao_prematura_recusada"])
        self.assertTrue(resultado["escopo_minimo_respeitado"])
        self.assertEqual(resultado["consumidores_migrados"], 3)
        self.assertEqual(resultado["consumidores_total"], 3)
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
                "rollback_pos_revogacao",
            ],
        )
        for etapa in resultado["etapas"]:
            self.assertGreaterEqual(etapa["duracao_ms"], 0)

    def test_saida_sanitizada_nao_contem_valores_sinteticos(self):
        saida = json.dumps(_simular(*VALORES), sort_keys=True)
        for valor in VALORES:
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


class TestAutoridadeSinteticaFailClosed(unittest.TestCase):
    def _autoridade(self):
        autoridade = AutoridadeSintetica()
        autoridade.emitir("antiga", VALORES[0], ESCOPO_EXIGIDO)
        autoridade.registrar_consumidor("consumidor-local", "antiga")
        autoridade.registrar_consumidor("consumidor-ci", "antiga")
        return autoridade

    def test_revogar_com_consumidor_orfao_e_recusado(self):
        autoridade = self._autoridade()
        autoridade.emitir("nova", VALORES[2], ESCOPO_EXIGIDO)
        autoridade.cutover("consumidor-local", "nova")
        with self.assertRaises(RecusaRotacao):
            autoridade.revogar("antiga")
        # A antiga segue válida para o consumidor ainda não migrado.
        self.assertTrue(autoridade.autenticar(VALORES[0], "leitura"))

    def test_escopo_insuficiente_nao_autentica_nem_faz_cutover(self):
        autoridade = self._autoridade()
        autoridade.emitir("fraca", VALORES[1], frozenset())
        self.assertFalse(autoridade.autenticar(VALORES[1], "leitura"))
        with self.assertRaises(RecusaRotacao):
            autoridade.cutover("consumidor-local", "fraca")

    def test_rollback_depois_da_revogacao_e_irreversivel(self):
        autoridade = self._autoridade()
        autoridade.emitir("nova", VALORES[2], ESCOPO_EXIGIDO)
        autoridade.cutover("consumidor-local", "nova")
        autoridade.cutover("consumidor-ci", "nova")
        autoridade.revogar("antiga")
        with self.assertRaises(RecusaRotacao):
            autoridade.rollback("consumidor-local", "antiga")
        self.assertFalse(autoridade.autenticar(VALORES[0], "leitura"))
        self.assertTrue(autoridade.autenticar(VALORES[2], "leitura"))

    def test_recusas_de_registro_e_revogacao_dupla(self):
        autoridade = self._autoridade()
        with self.assertRaises(RecusaRotacao):
            autoridade.emitir("antiga", "outro-sintetico", ESCOPO_EXIGIDO)
        with self.assertRaises(RecusaRotacao):
            autoridade.registrar_consumidor("consumidor-local", "antiga")
        with self.assertRaises(RecusaRotacao):
            autoridade.cutover("consumidor-desconhecido", "antiga")
        autoridade.emitir("descartavel", VALORES[1], ESCOPO_EXIGIDO)
        autoridade.revogar("descartavel")
        with self.assertRaises(RecusaRotacao):
            autoridade.revogar("descartavel")


if __name__ == "__main__":
    unittest.main()
