"""Testes de regressão para o gate de linhas e métrica informativa de branches."""
import tempfile
import unittest
from pathlib import Path

from scripts.qualidade_cobertura import avaliar, carregar_configuracao, resumo_markdown


def relatorio(linhas, branches_cobertos=0, branches_faltantes=0):
    total_branches = branches_cobertos + branches_faltantes
    return {
        "files": {
            modulo: {
                "summary": {
                    "num_statements": total_linhas,
                    "covered_lines": cobertas,
                    "missing_lines": total_linhas - cobertas,
                    "num_branches": total_branches,
                    "covered_branches": branches_cobertos,
                    "missing_branches": branches_faltantes,
                }
            }
            for modulo, (cobertas, total_linhas) in linhas.items()
        }
    }


class TestQualidadeCobertura(unittest.TestCase):
    modulos = ["core/a.py", "core/b.py", "core/c.py"]

    def test_gate_usa_linhas_e_nao_percent_covered_agregado(self):
        # 80% de linhas passa, mesmo com branches zerados.
        dados = relatorio(dict.fromkeys(self.modulos, (8, 10)), 0, 12)
        resultados, erros = avaliar(dados, self.modulos, 80.0)
        self.assertEqual(len(resultados), 3)
        self.assertEqual(erros, [])
        self.assertEqual(resultados[0]["line_coverage"], 80.0)
        self.assertEqual(resultados[0]["branch_coverage"], 0.0)

    def test_branches_altos_nao_compensam_linhas_abaixo_de_80(self):
        dados = relatorio(dict.fromkeys(self.modulos, (7, 10)), 12, 0)
        resultados, erros = avaliar(dados, self.modulos, 80.0)
        self.assertEqual(len(resultados), 3)
        self.assertEqual(resultados[0]["branch_coverage"], 100.0)
        self.assertEqual(len(erros), 3)
        self.assertTrue(all("cobertura de linhas 70.00%" in erro for erro in erros))

    def test_limiar_aplicado_individualmente_sem_compensacao(self):
        linhas = {self.modulos[0]: (10, 10), self.modulos[1]: (8, 10), self.modulos[2]: (7, 10)}
        _, erros = avaliar(relatorio(linhas), self.modulos, 80.0)
        self.assertEqual(len(erros), 1)
        self.assertIn(self.modulos[2], erros[0])

    def test_reprova_se_modulo_nao_aparecer_no_relatorio(self):
        dados = relatorio({self.modulos[0]: (10, 10)})
        _, erros = avaliar(dados, self.modulos, 80.0)
        self.assertEqual(len(erros), 2)
        self.assertTrue(all("sem medição" in erro for erro in erros))

    def test_reprova_contagem_de_linhas_invalida(self):
        dados = relatorio(dict.fromkeys(self.modulos, (10, 10)))
        dados["files"][self.modulos[0]]["summary"]["covered_lines"] = 11
        _, erros = avaliar(dados, self.modulos, 80.0)
        self.assertIn("contagem válida de linhas", erros[0])

    def test_reprova_contagem_de_branches_invalida(self):
        dados = relatorio(dict.fromkeys(self.modulos, (10, 10)))
        dados["files"][self.modulos[0]]["summary"]["covered_branches"] = 1
        _, erros = avaliar(dados, self.modulos, 80.0)
        self.assertIn("contagem de branches inválida", erros[0])

    def test_relatorio_sem_branches_mantem_gate_de_linhas(self):
        dados = relatorio(dict.fromkeys(self.modulos, (8, 10)))
        resultados, erros = avaliar(dados, self.modulos, 80.0)
        self.assertEqual(erros, [])
        self.assertIsNone(resultados[0]["branch_coverage"])

    def test_relatorio_malformado_e_escopo_vazio_reprovam(self):
        self.assertEqual(avaliar({}, self.modulos, 80.0), ([], ["relatório sem a coleção 'files'"]))
        _, erros = avaliar(relatorio({}), [], 80.0)
        self.assertEqual(erros, ["nenhum módulo de regra de negócio configurado"])

    def test_carrega_escopo_explicito_do_pyproject(self):
        conteudo = b'[tool.vtx.coverage]\nthreshold = 80\nmodules = ["core/a.py"]\n'
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "pyproject.toml"
            caminho.write_bytes(conteudo)
            self.assertEqual(carregar_configuracao(caminho)["modules"], ["core/a.py"])

    def test_resumo_separa_linhas_e_branches(self):
        dados = relatorio({"core/a.py": (8, 10)}, 1, 9)
        resultados, erros = avaliar(dados, ["core/a.py"], 80.0)
        texto = resumo_markdown(resultados, erros, 80.0)
        self.assertIn("80.00% (8/10)", texto)
        self.assertIn("10.00%", texto)
        self.assertIn("informativo", texto)
        self.assertIn("Gate de linhas aprovado", texto)


if __name__ == "__main__":
    unittest.main()
