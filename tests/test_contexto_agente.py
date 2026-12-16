import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from pacote_contexto import pacote


class TestContextoAgente(unittest.TestCase):
    def test_cartao_curto_e_completo(self):
        texto = (RAIZ / "knowledge/processos/cartao-de-partida.md").read_text()
        # Em tokenizadores byte-level, a quantidade de tokens nunca excede
        # a quantidade de bytes UTF-8. O limite de bytes é um teto conservador.
        self.assertLessEqual(len(texto.encode("utf-8")), 2000)
        for termo in ["A2", "A3", "pacote_contexto", "veredito"]:
            self.assertIn(termo, texto)


    def test_partida_sem_historico_orienta_proximo_passo_e_verificacao(self):
        import contextlib
        import io

        from pacote_contexto import main

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["pacote_contexto.py", "VTX-263"])
        pacote_real = buf.getvalue()
        for termo in (
            "VTX-263",
            "Papel:",
            "Entregável:",
            "Aceite:",
            "Dependências:",
            "Verificação:",
            "Riscos A2:",
            "cartao-de-partida",
            "capacidade-e-escalacao",
        ):
            self.assertIn(termo, pacote_real)

        cartao = (RAIZ / "knowledge/processos/cartao-de-partida.md").read_text()
        for instrucao in (
            "python scripts/proxima_tarefa.py",
            "python scripts/pacote_contexto.py",
            "A2 pare e peça ao Samuel",
            "A3 nunca faça",
            "CI verde e veredito",
        ):
            self.assertIn(instrucao, cartao)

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

    def test_perfis_explicitos_em_tarefas_reais(self):
        import contextlib
        import io

        from pacote_contexto import main

        matriz = (RAIZ / "knowledge/processos/capacidade-e-escalacao.md").read_text()
        casos = {
            "VTX-271": "define critérios transversais e exige consistência entre documento, código e testes",
            "VTX-276": "concilia manifests, lockfiles e documentação oficial em ecossistemas diferentes",
            "VTX-300": "curadoria de metadados e validação de referências sem inferência",
        }
        for tid, justificativa in casos.items():
            with self.subTest(tarefa=tid):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    main(["pacote_contexto.py", tid])
                pacote_real = buf.getvalue()
                self.assertIn(
                    f"Perfil recomendado: médio (~64 a 128 mil tokens) — {justificativa}",
                    pacote_real,
                )
                self.assertIn(f"- **{tid}", matriz)
                self.assertIn(f"| {tid} |", matriz)


    def test_aceite_separa_criterio_do_historico(self):
        from pacote_contexto import _aceite

        tarefa = {
            "id": "VTX-TESTE",
            "notas": (
                "Origem: PR #1.\n"
                "Aceite: catálogo identifica referências quebradas e revisão vencida.\n"
                "\nLote histórico: PR #2; PR #3."
            ),
        }
        self.assertEqual(
            _aceite(tarefa),
            "catálogo identifica referências quebradas e revisão vencida.",
        )

    def test_pacote_vtx300_preserva_aceite_e_limite(self):
        import contextlib
        import io

        from pacote_contexto import main

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["pacote_contexto.py", "VTX-300"])
        pacote_real = buf.getvalue()
        self.assertLessEqual(len(pacote_real), 6000)
        self.assertIn(
            "Aceite: índice e catálogo identificam documentos sem metadados, "
            "links/referências quebrados e revisão vencida; mudanças de "
            "maturidade têm evidência.",
            pacote_real,
        )
        self.assertNotIn("Lotes 1\u20138", pacote_real)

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
