import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from roteador_papel import rotear


class TestRoteadorPapel(unittest.TestCase):
    def test_pedido_cursor_backend(self):
        result = rotear(
            "implementar endpoints REST e contrato OpenAPI",
            editor="cursor",
        )
        self.assertEqual(result["papel"], "dev-backend")
        self.assertEqual(result["prompt"], "executar-tarefa")
        self.assertIn(".cursor/rules/papeis/execucao.mdc", result["contexto"])

    def test_pedido_vscode_revisao_pr(self):
        result = rotear(
            "revisar PR e aprovar bloqueios antes do merge",
            editor="vscode",
        )
        self.assertEqual(result["papel"], "revisor")
        self.assertEqual(result["prompt"], "revisar-pr")
        self.assertIn(
            ".github/instructions/papel-execucao.instructions.md",
            result["contexto"],
        )

    def test_pedido_cursor_busca_biblioteca(self):
        result = rotear(
            "usar biblioteca externa ou repositório para integrar",
            editor="cursor",
        )
        self.assertEqual(result["papel"], "arquiteto")
        self.assertEqual(result["prompt"], "buscar-repositorio")

    def test_pedido_vscode_auditoria_seguranca(self):
        result = rotear(
            "auditar repositório e identificar riscos de segurança OWASP",
            editor="vscode",
        )
        self.assertEqual(result["papel"], "especialistas")
        self.assertEqual(result["prompt"], "auditar-repositorio")

    def test_sem_correspondencia_escala_orquestrador(self):
        result = rotear(
            "xyzq assunto sem correspondencia lexical",
            editor="cursor",
        )
        self.assertTrue(result["fallback"])
        self.assertEqual(result["papel"], "orquestrador")
        self.assertEqual(result["prompt"], "executar-tarefa")

    def test_monta_pacote_para_tarefa_real_do_backlog(self):
        result = rotear(
            "criar roteador de papel por intenção",
            editor="vscode",
            tarefa_id="VTX-278",
        )
        self.assertIn("Aceite:", result["pacote_da_tarefa"])
        self.assertIn("agents/orquestrador.md", result["pacote_da_tarefa"])

    def test_intencao_canonica_vence_empate_lexical(self):
        result = rotear("começar tarefa e carregar contexto")
        self.assertEqual(
            result["correspondencias"][0]["caminho"],
            "knowledge/processos/capacidade-e-escalacao.md",
        )
        self.assertEqual(
            result["documento_principal"],
            "knowledge/processos/cartao-de-partida.md",
        )

    def test_intencao_canonica_vence_primeira_pontuacao_lexical(self):
        result = rotear("começar tarefa e carregar contexto capacidade")
        self.assertEqual(
            result["correspondencias"][0]["caminho"],
            "knowledge/processos/capacidade-e-escalacao.md",
        )
        self.assertEqual(
            result["documento_principal"],
            "knowledge/processos/cartao-de-partida.md",
        )

    def test_editor_invalido_e_recusado(self):
        with self.assertRaises(ValueError):
            rotear("implementar API", editor="outro")


if __name__ == "__main__":
    unittest.main()
