import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from pacote_contexto import pacote


class TestContextoAgente(unittest.TestCase):
    def test_cartao_curto_e_completo(self):
        texto = (RAIZ / "knowledge/processos/cartao-de-partida.md").read_text()
        # 6000 caracteres aproximam o orçamento de 2 mil tokens do aceite
        self.assertLess(len(texto), 6000)
        for termo in ["A2", "A3", "pacote_contexto", "veredito"]:
            self.assertIn(termo, texto)

    def test_pacote_monta_tarefa_e_dependencias(self):
        tarefas = [
            {"id": "VTX-1", "titulo": "base", "status": "concluído"},
            {"id": "VTX-2", "titulo": "seguinte", "status": "a fazer",
             "prioridade": 1, "entregavel": "x.md",
             "depende_de": ["VTX-1"], "area": "Templates",
             "notas": "Origem. Aceite: teste verde.",
             "responsavel": "agente-orquestrador"},
        ]
        saida = pacote("VTX-2", tarefas)
        self.assertIn("VTX-1 (concluído)", saida)
        self.assertIn("cartao-de-partida", saida)

    def test_pacote_recusa_id_inexistente(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-999", [])

    def test_main_contra_backlog_real(self):
        import contextlib
        import io

        from pacote_contexto import main
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["pacote_contexto.py", "VTX-263"])
        self.assertIn("Aceite:", buf.getvalue())
        self.assertIn("capacidade-e-escalacao", buf.getvalue())
        for tid in ["VTX-263", "VTX-264", "VTX-265", "VTX-271", "VTX-272"]:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main(["pacote_contexto.py", tid])
            for linha in buf.getvalue().splitlines():
                if linha.startswith("- "):
                    self.assertTrue((RAIZ / linha[2:]).exists(), linha)

    def test_matriz_e_memoria_existem(self):
        for nome in ["capacidade-e-escalacao.md", "memoria-de-projeto.md"]:
            self.assertTrue((RAIZ / "knowledge/processos" / nome).exists(), nome)



class TestRoteamento(unittest.TestCase):
    def test_roteiro_do_index_valido(self):
        sys.path.insert(0, str(RAIZ / "scripts"))
        from validar_roteamento import validar
        texto = (RAIZ / "knowledge/INDEX.md").read_text()
        # documentos citados existem no repositório real; aqui conferimos a seção
        self.assertIn("## Roteiro por intenção", texto)
        erros = validar(texto, RAIZ / "knowledge")
        self.assertEqual(erros, [])
        erros = validar("## Roteiro por intenção\n[x](nao-existe.md)\n| # |",
                         RAIZ / "knowledge")
        self.assertEqual(len(erros), 1)


class TestPapel(unittest.TestCase):
    def test_sem_papel_recusa(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-1", [{"id": "VTX-1", "notas": "Aceite: x"}])

    def test_papel_sem_arquivo_recusa(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-1", [{"id": "VTX-1", "notas": "Aceite: x",
                              "responsavel": "agente-dba"}])

    def test_sem_entregavel_recusa(self):
        with self.assertRaises(SystemExit):
            pacote("VTX-1", [{"id": "VTX-1", "notas": "Aceite: x",
                              "responsavel": "agente-orquestrador"}])

    def test_papel_mapeia_para_arquivo(self):
        saida = pacote("VTX-1", [{"id": "VTX-1", "notas": "Aceite: x",
                                  "entregavel": "x.md",
                                  "responsavel": "agente-orquestrador"}])
        self.assertIn("agents/orquestrador.md", saida)
        self.assertIn("Verificação: python scripts/verificar_links.py", saida)


if __name__ == "__main__":
    unittest.main()
