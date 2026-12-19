import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from roteador_papel import LIMITE_PEDIDO, main, rotear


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

    def test_pedido_nao_e_ecoado_na_saida(self):
        # Segredo sintético colado no pedido não pode voltar no JSON,
        # que costuma ir para log/transcrição; só o tamanho sai.
        result = rotear(
            "implementar API token sintetico-abcdefghij",
            editor="cursor",
        )
        self.assertNotIn("pedido", result)
        self.assertNotIn("sintetico-abcdefghij", json.dumps(result))
        self.assertEqual(result["pedido_caracteres"], 42)

    def test_pedido_gigante_e_recusado(self):
        with self.assertRaises(ValueError):
            rotear("api " * (LIMITE_PEDIDO // 4 + 1))

    def test_pedido_no_limite_e_aceito(self):
        result = rotear("a" * LIMITE_PEDIDO)
        self.assertEqual(result["pedido_caracteres"], LIMITE_PEDIDO)

    def test_pedido_com_controle_ou_invisivel_e_recusado(self):
        for pedido in (
            "implementar\x00API",
            "implementar\nAPI",
            "implementar\u202eAPI",
            "implementar\u200bAPI",
            "implementar\u2028API",
            "implementar\u2029API",
            "implementar\u3164API",
            "implementar\uffa0API",
            "implementar\u2800API",
            "implementar\u0378API",
            "implementar\ufdd0API",
            "implementar\ue000API",
            "implementar\ufffcAPI",
            "implementar\u034fAPI",
        ):
            with self.subTest(pedido=repr(pedido)):
                with self.assertRaises(ValueError):
                    rotear(pedido)

    def test_pedido_com_emoji_e_marca_combinante_e_aceito(self):
        # Controle sem sobrebloqueio: seletor de variação, marca
        # combinante e espaço especial seguem aceitos.
        result = rotear("implementar \u2764\ufe0f e\u0301\u00a0API")
        self.assertIn("pedido_caracteres", result)

    def test_tarefa_fora_do_formato_e_recusada_sem_eco(self):
        for tarefa in (278, "vtx-278", "VTX-278\nlinha falsa", "VTX-27"):
            with self.subTest(tarefa=repr(tarefa)):
                with self.assertRaises(ValueError) as ctx:
                    rotear("implementar API", tarefa_id=tarefa)
                self.assertNotIn("linha falsa", str(ctx.exception))

    def test_tarefa_inexistente_vira_erro_estruturado(self):
        with self.assertRaises(ValueError):
            rotear("implementar API", tarefa_id="VTX-999")

    def test_cli_recusa_sem_traceback(self):
        self.assertEqual(main(["   "]), 2)
        self.assertEqual(
            main(["implementar API", "--tarefa", "vtx-278"]), 2
        )

    def test_cli_argumento_invalido_sem_eco(self):
        # Valor inválido/desconhecido pode ser segredo colado: o erro
        # de uso do CLI não ecoa o argumento recusado.
        for argv in (
            ["implementar API", "--editor", "sintetico-segredo-xyz"],
            ["implementar API", "--desconhecido", "sintetico-segredo-xyz"],
        ):
            with self.subTest(argv=argv[1]):
                erro = io.StringIO()
                with contextlib.redirect_stderr(erro):
                    with self.assertRaises(SystemExit) as ctx:
                        main(argv)
                self.assertEqual(ctx.exception.code, 2)
                self.assertNotIn("sintetico-segredo-xyz", erro.getvalue())

    def test_editor_nao_texto_e_recusado(self):
        for editor in (["cursor"], {"editor": "cursor"}, 123):
            with self.subTest(editor=repr(editor)):
                with self.assertRaises(ValueError):
                    rotear("implementar API", editor=editor)

    def test_editor_invalido_e_recusado(self):
        with self.assertRaises(ValueError):
            rotear("implementar API", editor="outro")


if __name__ == "__main__":
    unittest.main()
