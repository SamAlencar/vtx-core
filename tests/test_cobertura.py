"""Testes do gate quantitativo VTX-303."""
import tempfile
import unittest
from pathlib import Path

from scripts.qualidade_cobertura import avaliar, carregar_configuracao, resumo_markdown


def relatorio(percentuais):
    return {
        "files": {
            modulo: {"summary": {"num_statements": 10, "percent_covered": valor}}
            for modulo, valor in percentuais.items()
        }
    }


class TestQualidadeCobertura(unittest.TestCase):
    modulos = ["core/a.py", "core/b.py", "core/c.py"]

    def test_aprova_quando_todos_os_modulos_atingem_80(self):
        resultados, erros = avaliar(relatorio(dict.fromkeys(self.modulos, 80.0)), self.modulos, 80.0)
        self.assertEqual(len(resultados), 3)
        self.assertEqual(erros, [])

    def test_reprova_modulo_abaixo_de_80_sem_compensacao_global(self):
        percentuais = dict.fromkeys(self.modulos, 100.0)
        percentuais[self.modulos[1]] = 79.9
        resultados, erros = avaliar(relatorio(percentuais), self.modulos, 80.0)
        self.assertEqual(len(resultados), 3)
        self.assertEqual(erros, ["core/b.py: 79.90% abaixo do mínimo de 80%"])

    def test_reprova_se_modulo_nao_aparecer_no_relatorio(self):
        dados = relatorio({self.modulos[0]: 100.0})
        _, erros = avaliar(dados, self.modulos, 80.0)
        self.assertEqual(len(erros), 2)
        self.assertTrue(all("sem medição" in erro for erro in erros))

    def test_reprova_relatorio_sem_linhas_executaveis(self):
        dados = relatorio(dict.fromkeys(self.modulos, 100.0))
        dados["files"][self.modulos[0]]["summary"]["num_statements"] = 0
        _, erros = avaliar(dados, self.modulos, 80.0)
        self.assertIn("sem linhas executáveis mensuráveis", erros[0])

    def test_reprova_relatorio_malformado_e_escopo_vazio(self):
        self.assertEqual(avaliar({}, self.modulos, 80.0), ([], ["relatório sem a coleção 'files'"]))
        _, erros = avaliar(relatorio({}), [], 80.0)
        self.assertEqual(erros, ["nenhum módulo de regra de negócio configurado"])

    def test_carrega_escopo_explicito_do_pyproject(self):
        conteudo = b'[tool.vtx.coverage]\nthreshold = 80\nmodules = ["core/a.py"]\n'
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "pyproject.toml"
            caminho.write_bytes(conteudo)
            self.assertEqual(carregar_configuracao(caminho)["modules"], ["core/a.py"])

    def test_publica_tabela_por_modulo(self):
        texto = resumo_markdown([("core/a.py", 90.0)], [], 80.0)
        self.assertIn("90.00%", texto)
        self.assertIn("Meta: **80%", texto)


if __name__ == "__main__":
    unittest.main()
