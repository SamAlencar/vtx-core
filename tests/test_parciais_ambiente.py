import sys
import unittest
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from validar_memoria import validar


class TestValidarMemoria(unittest.TestCase):
    hoje = date(2026, 12, 13)

    def test_formato_real_do_repositorio(self):
        linhas = ["## O-001", "- Data: 2026-12-01", "- Tipo: decision", "- Resumo: ok"]
        self.assertEqual(validar(linhas, self.hoje), [])

    def test_modelo_com_placeholder_nao_acusa(self):
        linhas = ["## O-001", "- Data: AAAA-MM-DD", "- Tipo: decision"]
        self.assertEqual(validar(linhas, self.hoje), [])

    def test_bloco_sem_data_e_vencido(self):
        self.assertTrue(validar(["## O-002", "- Tipo: bugfix"], self.hoje))
        self.assertTrue(validar(["## O-003", "- Data: 2020-01-01"], self.hoje))

    def test_data_invalida_vira_erro_reportado(self):
        erros = validar(["## O-004", "- Data: 2026-13-45"], self.hoje)
        self.assertTrue(any("inválida" in e for e in erros))
        erros = validar(["2026-13-45 | x | y"], self.hoje)
        self.assertTrue(any("inválida" in e for e in erros))

    def test_arquivo_real_do_template(self):
        caminho = RAIZ / "knowledge/templates/memoria-projeto/observacoes.md"
        if caminho.exists():
            self.assertEqual(validar(caminho.read_text().splitlines(), self.hoje), [])


class TestParciaisAmbiente(unittest.TestCase):
    def test_prompt_cliente_e_geridos(self):
        self.assertTrue(
            (RAIZ / "templates/projeto/.github/prompts/buscar-repositorio.prompt.md").exists()
        )
        self.assertIn("buscar-repositorio", (RAIZ / "scripts/sincronizar_regras.py").read_text())

    def test_capacidade_tarefas_reais(self):
        texto = (RAIZ / "knowledge/processos/capacidade-e-escalacao.md").read_text()
        self.assertIn("VTX-266", texto)


if __name__ == "__main__":
    unittest.main()
