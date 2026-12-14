"""Testes do gate quantitativo VTX-303."""
import unittest

from scripts.verificar_cobertura import MODULOS_REGRA_NEGOCIO, avaliar


def relatorio(percentuais):
    return {
        "files": {
            modulo: {"summary": {"num_statements": 10, "percent_covered": valor}}
            for modulo, valor in percentuais.items()
        }
    }


class TestVerificarCobertura(unittest.TestCase):
    def test_aprova_quando_todos_os_modulos_atingem_80(self):
        resultados, erros = avaliar(relatorio(dict.fromkeys(MODULOS_REGRA_NEGOCIO, 80.0)))
        self.assertEqual(len(resultados), 3)
        self.assertEqual(erros, [])

    def test_reprova_modulo_abaixo_de_80_sem_compensacao_global(self):
        percentuais = dict.fromkeys(MODULOS_REGRA_NEGOCIO, 100.0)
        percentuais[MODULOS_REGRA_NEGOCIO[1]] = 79.9
        resultados, erros = avaliar(relatorio(percentuais))
        self.assertEqual(len(resultados), 3)
        self.assertEqual(erros, [f"{MODULOS_REGRA_NEGOCIO[1]}: 79.90% abaixo do mínimo de 80%"])

    def test_reprova_se_modulo_nao_aparecer_no_relatorio(self):
        dados = relatorio({MODULOS_REGRA_NEGOCIO[0]: 100.0})
        _, erros = avaliar(dados)
        self.assertEqual(len(erros), 2)
        self.assertTrue(all("sem medição" in erro for erro in erros))

    def test_reprova_relatorio_sem_linhas_executaveis(self):
        dados = relatorio(dict.fromkeys(MODULOS_REGRA_NEGOCIO, 100.0))
        dados["files"][MODULOS_REGRA_NEGOCIO[0]]["summary"]["num_statements"] = 0
        _, erros = avaliar(dados)
        self.assertIn("sem linhas executáveis mensuráveis", erros[0])

    def test_reprova_relatorio_malformado(self):
        self.assertEqual(avaliar({}), ([], ["relatório sem a coleção 'files'"]))


if __name__ == "__main__":
    unittest.main()
