"""VTX-030: calibração da estimativa do incremento 1 do med-hub (erro ≤ 30%)."""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from calibracao_estimativa import avaliar, estado_do_backlog, faixa_calibrada, main

INICIO = date(2026, 12, 11)  # respondido_em do A2 da VTX-197


class TestFaixaCalibrada(unittest.TestCase):
    def test_faixa_da_estimativa_registrada(self):
        # 16/1,3 ≤ real ≤ 16/0,7, em dias inteiros.
        self.assertEqual(faixa_calibrada(16), (13, 22))

    def test_entrada_invalida_falha_fechado(self):
        for estimado, tolerancia in ((0, 0.30), (-1, 0.30), (16, 0), (16, 1), (16, 1.5)):
            with self.assertRaises(ValueError):
                faixa_calibrada(estimado, tolerancia)


class TestAvaliar(unittest.TestCase):
    def test_pendente_dentro_da_janela(self):
        r = avaliar(16, INICIO, date(2026, 12, 15))
        self.assertEqual(r["status"], "pendente")
        self.assertEqual(r["dias_decorridos"], 4)
        self.assertEqual(r["data_prevista"], "2026-12-27")
        self.assertEqual(r["janela_calibrada"]["aceite_entre"], ["2026-12-24", "2027-01-02"])
        self.assertIsNone(r["erro"])

    def test_calibrada_nos_extremos_da_faixa(self):
        for aceite, real in ((date(2026, 12, 24), 13), (date(2027, 1, 2), 22)):
            r = avaliar(16, INICIO, aceite, aceite)
            self.assertEqual(r["status"], "calibrada")
            self.assertEqual(r["dias_reais"], real)
            self.assertLessEqual(r["erro"], 0.30)

    def test_fora_da_faixa_antes_e_depois(self):
        cedo = avaliar(16, INICIO, date(2026, 12, 23), date(2026, 12, 23))
        tarde = avaliar(16, INICIO, date(2027, 1, 3), date(2027, 1, 3))
        self.assertEqual(cedo["status"], "fora_da_faixa")
        self.assertGreater(cedo["erro"], 0.30)
        self.assertEqual(tarde["status"], "fora_da_faixa")
        self.assertGreater(tarde["erro"], 0.30)

    def test_vencida_sem_aceite(self):
        # Em 2027-01-03 já são 23 dias: mesmo aceitando nesse dia, o erro
        # seria 7/23 ≈ 30,4% > 30%; a calibração está reprovada, não pendente.
        r = avaliar(16, INICIO, date(2027, 1, 3))
        self.assertEqual(r["status"], "vencida_sem_aceite")
        self.assertEqual(r["dias_decorridos"], 23)

    def test_aceite_no_mesmo_dia_do_a2(self):
        r = avaliar(16, INICIO, INICIO, INICIO)
        self.assertEqual(r["status"], "fora_da_faixa")
        self.assertEqual(r["dias_reais"], 0)
        self.assertIsNone(r["erro"])

    def test_datas_invalidas_falham_fechado(self):
        with self.assertRaises(ValueError):
            avaliar(16, INICIO, date(2026, 12, 10))
        with self.assertRaises(ValueError):
            avaliar(16, INICIO, date(2026, 12, 15), date(2026, 12, 10))
        with self.assertRaises(ValueError):
            avaliar(16, INICIO, date(2026, 12, 15), date(2026, 12, 20))


class TestEstadoDoBacklog(unittest.TestCase):
    def test_estado_registrado_em_2026_12_15(self):
        r = estado_do_backlog(str(RAIZ / "backlog"), date(2026, 12, 15), None, 16)
        self.assertEqual(r["inicio_a2"], "2026-12-11")
        self.assertEqual(r["status"], "pendente")
        self.assertFalse(r["incremento_aceito"])
        self.assertEqual(set(r["historias_incremento"]), {"VTX-245", "VTX-246", "VTX-247"})
        # Sem --aceite, conclusão de história não vira aceite inferido.
        self.assertIsNone(r["aceite"])

    def test_documento_registra_acompanhamento_sem_reestimar(self):
        texto = (RAIZ / "knowledge/gestao/estimativas.md").read_text(encoding="utf-8")
        for trecho in (
            "Acompanhamento em 17/12/2026",
            "Decorridos em 17/12/2026",
            "Nenhum aceite de incremento registrado",
            "166,7%",
            "PR #5 mesclado",
            "estimativa congelada",
            "24/12/2026 a 02/01/2027",
            "calibracao_estimativa.py",
            "parcial nomeada",
        ):
            self.assertIn(trecho, texto)

    def test_estado_em_2026_12_17_permanece_pendente_sem_aceite(self):
        r = estado_do_backlog(str(RAIZ / "backlog"), date(2026, 12, 17), None, 16)
        self.assertEqual(r["inicio_a2"], "2026-12-11")
        self.assertEqual(r["dias_decorridos"], 6)
        self.assertEqual(r["status"], "pendente")
        self.assertFalse(r["incremento_aceito"])
        self.assertIsNone(r["aceite"])
        self.assertIsNone(r["erro"])

    def test_evidencia_nao_confunde_merge_do_qa_com_aceite(self):
        texto = (RAIZ / "docs/evidencias/vtx-030-calibracao-2026-12-15.md").read_text(encoding="utf-8")
        self.assertIn("PR #5 mesclado", texto)
        self.assertIn("Nenhum aceite de Samuel", texto)
        self.assertIn("bloqueio", texto.lower())


def _backlog_sintetico(diretorio: str, tarefas: str) -> str:
    caminho = Path(diretorio) / "projeto.yaml"
    caminho.write_text(tarefas, encoding="utf-8")
    return diretorio


_BASE = """tarefas:
  - id: VTX-197
    status: concluído
    aprovacao: {respondido_em: "2026-12-11"}
  - id: VTX-245
    status: concluído
  - id: VTX-246
    status: concluído
  - id: VTX-247
    status: concluído
"""


class TestEndurecimentoCalibrador(unittest.TestCase):
    """Regressões sintéticas: a conferência não pode ser ajustada ao resultado."""

    def test_estimado_nao_pode_ser_ajustado_ao_prazo_real(self):
        # Antes: --estimado 6 com aceite em 17/12 devolvia calibrada, erro 0.
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, _BASE)
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 17), date(2026, 12, 17), 6)
            saida = io.StringIO()
            with contextlib.redirect_stderr(saida):
                codigo = main(
                    ["--backlog", backlog, "--hoje", "2026-12-17",
                     "--aceite", "2026-12-17", "--estimado", "6"]
                )
            self.assertEqual(codigo, 2)
            self.assertIn("congelada", saida.getvalue())

    def test_aceite_sem_historias_concluidas_recusa(self):
        # Antes: histórias cancelada/a fazer/aguardando + aceite na janela
        # devolvia calibrada e incremento_aceito verdadeiro.
        tarefas = _BASE.replace(
            "  - id: VTX-245\n    status: concluído",
            "  - id: VTX-245\n    status: cancelado",
        ).replace(
            "  - id: VTX-246\n    status: concluído",
            "  - id: VTX-246\n    status: a fazer",
        )
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, tarefas)
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 27), date(2026, 12, 27), 16)
            # Sem aceite, o mesmo backlog segue pendente, sem inferir nada.
            r = estado_do_backlog(backlog, date(2026, 12, 17), None, 16)
            self.assertEqual(r["status"], "pendente")
            self.assertFalse(r["incremento_aceito"])

    def test_id_duplicado_nao_sobrescreve_o_inicio(self):
        # Antes: um segundo VTX-197 mudava o início de 11/12 para 20/12.
        tarefas = _BASE + """  - id: VTX-197
    status: concluído
    aprovacao: {respondido_em: "2026-12-20"}
"""
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, tarefas)
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 27), None, 16)

    def test_respondido_em_so_canonico_e_sem_eco(self):
        for respondido in ('"20261211"', '"2026-W50-5"', "20261211", '"2026-12-11T23:59:59"'):
            tarefas = _BASE.replace('"2026-12-11"', respondido)
            with tempfile.TemporaryDirectory() as tmp:
                backlog = _backlog_sintetico(tmp, tarefas)
                with self.assertRaises(ValueError):
                    estado_do_backlog(backlog, date(2026, 12, 27), None, 16)
        tarefas = _BASE.replace('"2026-12-11"', '"valor-invalido-sintetico"')
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, tarefas)
            with self.assertRaises(ValueError) as ctx:
                estado_do_backlog(backlog, date(2026, 12, 27), None, 16)
            self.assertNotIn("valor-invalido-sintetico", str(ctx.exception))

    def test_aprovacao_nao_mapa_recusa_sem_traceback(self):
        tarefas = _BASE.replace('{respondido_em: "2026-12-11"}', '"sim"')
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, tarefas)
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 27), None, 16)

    def test_tipos_estritos_em_avaliar_e_faixa(self):
        for estimado in (True, 16.5, "16"):
            with self.assertRaises(ValueError):
                faixa_calibrada(estimado)
            with self.assertRaises(ValueError):
                avaliar(estimado, INICIO, date(2026, 12, 27), date(2026, 12, 27))
        for tolerancia in (True, "0.3", float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                faixa_calibrada(16, tolerancia)
        with self.assertRaises(ValueError):
            avaliar(16, datetime(2026, 12, 11, 23, 59), date(2026, 12, 27))

    def test_cli_data_invalida_sem_eco(self):
        saida = io.StringIO()
        with contextlib.redirect_stderr(saida):
            codigo = main(["--hoje", "valor-invalido-sintetico"])
        self.assertEqual(codigo, 2)
        self.assertNotIn("valor-invalido-sintetico", saida.getvalue())

    def test_overflow_recusa_sem_traceback(self):
        # Revisor: estimado/início extremos estouravam OverflowError.
        with self.assertRaises(ValueError):
            avaliar(10**9, INICIO, date(2026, 12, 27))
        with self.assertRaises(ValueError):
            avaliar(16, date(9999, 12, 20), date(9999, 12, 31))

    def test_cli_estimado_invalido_sem_eco(self):
        # Revisor: o argparse ecoava o valor de --estimado não inteiro.
        saida = io.StringIO()
        with contextlib.redirect_stderr(saida), self.assertRaises(SystemExit) as ctx:
            main(["--estimado", "valor-invalido-sintetico"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertNotIn("valor-invalido-sintetico", saida.getvalue())

    def test_id_duplicado_no_diario_nao_move_o_inicio(self):
        # Revisor (continuação): duplicado no mesmo diário movia o
        # respondido_em de 11/12 para 20/12 em silêncio (a última vencia).
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, _BASE)
            (Path(tmp) / "2026-12-17.yaml").write_text(
                "data: 2026-12-17\n"
                "tarefas:\n"
                "  - id: VTX-197\n"
                "    status: concluído\n"
                '    aprovacao: {respondido_em: "2026-12-11"}\n'
                "  - id: VTX-197\n"
                "    status: concluído\n"
                '    aprovacao: {respondido_em: "2026-12-20"}\n',
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 27), None, 16)

    def test_cli_valor_vazio_recusa_e_status_sem_eco(self):
        # Revisor (continuação): --aceite ""/--hoje "" eram ignorados e
        # devolviam pendente com código 0; status fora do enum não é ecoado.
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, _BASE)
            for argv in (
                ["--backlog", backlog, "--aceite", ""],
                ["--backlog", backlog, "--hoje", ""],
                ["--backlog", ""],
            ):
                saida = io.StringIO()
                with contextlib.redirect_stderr(saida):
                    self.assertEqual(main(argv), 2)
            tarefas = _BASE.replace(
                "  - id: VTX-245\n    status: concluído",
                "  - id: VTX-245\n    status: valor-invalido-sintetico",
            )
            backlog = _backlog_sintetico(tmp, tarefas)
            with self.assertRaises(ValueError) as ctx:
                estado_do_backlog(backlog, date(2026, 12, 27), date(2026, 12, 27), 16)
            self.assertNotIn("valor-invalido-sintetico", str(ctx.exception))

    def test_tolerancia_extrema_valida_nao_colapsa(self):
        # Revisor (continuação): 1e-9 está em (0, 1), mas a fração aproximada
        # colapsava para 0 e a entrada válida era recusada.
        self.assertEqual(faixa_calibrada(16, 1e-9), (16, 16))

    def test_documento_nao_promete_fechamento_com_erro_acima_da_faixa(self):
        texto = (RAIZ / "knowledge/gestao/estimativas.md").read_text(encoding="utf-8")
        self.assertNotIn("fecharia pela via do erro acima de 30%", texto)
        self.assertIn("não atende ao aceite", texto)

    def test_diario_posterior_nao_move_o_inicio(self):
        # Produtor (rodada 21:20): um único diário posterior com
        # respondido_em em 20/12 movia o relógio e aceite em 05/01
        # devolvia calibrada com erro zero, sem duplicar id no mesmo dia.
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, _BASE)
            (Path(tmp) / "2026-12-20.yaml").write_text(
                "data: 2026-12-20\n"
                "tarefas:\n"
                "  - id: VTX-197\n"
                "    status: concluído\n"
                '    aprovacao: {respondido_em: "2026-12-20"}\n',
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2027, 1, 5), date(2027, 1, 5), 16)
            # Mover e restaurar em diário ainda posterior também recusa:
            # a divergência registrada não some porque o final voltou.
            (Path(tmp) / "2026-12-21.yaml").write_text(
                "data: 2026-12-21\n"
                "tarefas:\n"
                "  - id: VTX-197\n"
                "    status: concluído\n"
                '    aprovacao: {respondido_em: "2026-12-11"}\n',
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 27), None, 16)

    def test_inicio_divergente_no_mestre_recusa(self):
        tarefas = _BASE.replace('"2026-12-11"', '"2026-12-20"')
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, tarefas)
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2027, 1, 5), date(2027, 1, 5), 16)

    def test_aceite_anterior_a_conclusao_registrada_recusa(self):
        # Produtor (rodada 21:20): histórias concluídas só no diário de
        # 30/12 e aceite em 24/12 devolvia calibrada pelo status final.
        tarefas = _BASE.replace("status: concluído", "status: em andamento")
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, tarefas)
            (Path(tmp) / "2026-12-30.yaml").write_text(
                "data: 2026-12-30\n"
                "tarefas:\n"
                "  - {id: VTX-245, status: concluído}\n"
                "  - {id: VTX-246, status: concluído}\n"
                "  - {id: VTX-247, status: concluído}\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 30), date(2026, 12, 24), 16)
            # Aceite na data da conclusão registrada segue válido.
            r = estado_do_backlog(backlog, date(2026, 12, 30), date(2026, 12, 30), 16)
            self.assertEqual(r["status"], "calibrada")

    def test_aceite_com_historia_reaberta_na_data_recusa(self):
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, _BASE)
            (Path(tmp) / "2026-12-16.yaml").write_text(
                "data: 2026-12-16\n"
                "tarefas:\n"
                "  - {id: VTX-245, status: concluído}\n",
                encoding="utf-8",
            )
            (Path(tmp) / "2026-12-20.yaml").write_text(
                "data: 2026-12-20\n"
                "tarefas:\n"
                "  - {id: VTX-245, status: em andamento}\n",
                encoding="utf-8",
            )
            (Path(tmp) / "2026-12-28.yaml").write_text(
                "data: 2026-12-28\n"
                "tarefas:\n"
                "  - {id: VTX-245, status: concluído}\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 28), date(2026, 12, 27), 16)

    def test_variantes_da_cronologia_recusadas_pelo_revisor(self):
        # Revisor: id variante escondia a reabertura, `data` divergente do
        # nome do arquivo retrodatava a conclusão e divergência no mestre
        # era mascarada por diário posterior correto; tudo devolvia
        # calibrada. Legítimo (conclusão registrada e aceite depois) segue.
        conclusao = (
            "data: 2026-12-16\n"
            "tarefas:\n"
            "  - {id: VTX-245, status: concluído}\n"
        )
        for id_variante in ("vtx-245", '"VTX-245\\u200b"', "VTX_245"):
            with tempfile.TemporaryDirectory() as tmp:
                backlog = _backlog_sintetico(tmp, _BASE)
                (Path(tmp) / "2026-12-16.yaml").write_text(conclusao, encoding="utf-8")
                (Path(tmp) / "2026-12-20.yaml").write_text(
                    "data: 2026-12-20\n"
                    "tarefas:\n"
                    f"  - {{id: {id_variante}, status: em andamento}}\n",
                    encoding="utf-8",
                )
                (Path(tmp) / "2026-12-28.yaml").write_text(
                    "data: 2026-12-28\n"
                    "tarefas:\n"
                    "  - {id: VTX-245, status: concluído}\n",
                    encoding="utf-8",
                )
                with self.assertRaises(ValueError):
                    estado_do_backlog(backlog, date(2026, 12, 28), date(2026, 12, 27), 16)
        tarefas = _BASE.replace(
            "  - id: VTX-245\n    status: concluído",
            "  - id: VTX-245\n    status: em andamento",
        )
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, tarefas)
            (Path(tmp) / "2026-12-30.yaml").write_text(
                "data: 2026-12-16\n"
                "tarefas:\n"
                "  - {id: VTX-245, status: concluído}\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 30), date(2026, 12, 24), 16)
        tarefas = _BASE.replace('"2026-12-11"', '"2026-12-20"')
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, tarefas)
            (Path(tmp) / "2026-12-21.yaml").write_text(
                "data: 2026-12-21\n"
                "tarefas:\n"
                "  - id: VTX-197\n"
                "    status: concluído\n"
                '    aprovacao: {respondido_em: "2026-12-11"}\n',
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                estado_do_backlog(backlog, date(2026, 12, 27), date(2026, 12, 27), 16)
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, _BASE)
            (Path(tmp) / "2026-12-16.yaml").write_text(conclusao, encoding="utf-8")
            r = estado_do_backlog(backlog, date(2026, 12, 27), date(2026, 12, 27), 16)
            self.assertEqual(r["status"], "calibrada")

    def test_id_homoglifo_ou_compatibilidade_nao_esconde_reabertura(self):
        # Produtor watchdog 15:35 de 2026-12-19: a variante de caixa,
        # invisível ou separador já era recusada, mas homóglifo de outro
        # alfabeto e forma de compatibilidade Unicode com a história
        # reaberta eram ignorados pela cronologia e o aceite durante a
        # reabertura devolvia calibrada. Só sintético, por codepoint.
        variantes = (
            "V\u0422X-245",  # te cirílico no lugar do T
            "V\u03a4X-245",  # tau grego
            "VT\u0425-245",  # ha cirílico no lugar do X
            "VT\u03a7-245",  # chi grego
            "\u03bdTX-245",  # nu grego no lugar do V
            "\uff36\uff34\uff38-245",  # largura cheia
            "\u24cb\u24c9\u24cd-245",  # circulado
            "\U0001d415\U0001d413\U0001d417-245",  # negrito matemático
            "VTX-\u00b2\u2074\u2075",  # dígitos sobrescritos
            "VTX-\u2461\u2463\u2464",  # dígitos circulados
            "\u2164T\u2169-245",  # romano V e X
            "\u1d65TX-245",  # v modificador
            "VTX-2\u04275",  # che cirílico imitando 4
            "VTX-24\u0431",  # be cirílico imitando 6 (VTX-246)
            "VTX-L97",  # leet do 1 (VTX-197)
            "VTX-24S",  # leet do 5
        )
        conclusao = (
            "data: 2026-12-16\n"
            "tarefas:\n"
            "  - {id: VTX-245, status: concluído}\n"
        )
        for variante in variantes:
            with self.subTest(variante=variante.encode("unicode_escape")):
                with tempfile.TemporaryDirectory() as tmp:
                    backlog = _backlog_sintetico(tmp, _BASE)
                    (Path(tmp) / "2026-12-16.yaml").write_text(
                        conclusao, encoding="utf-8"
                    )
                    (Path(tmp) / "2026-12-20.yaml").write_text(
                        "data: 2026-12-20\n"
                        "tarefas:\n"
                        f'  - {{id: "{variante}", status: em andamento}}\n',
                        encoding="utf-8",
                    )
                    (Path(tmp) / "2026-12-28.yaml").write_text(
                        "data: 2026-12-28\n"
                        "tarefas:\n"
                        "  - {id: VTX-245, status: concluído}\n",
                        encoding="utf-8",
                    )
                    with self.assertRaises(ValueError):
                        estado_do_backlog(
                            backlog, date(2026, 12, 28), date(2026, 12, 27), 16
                        )
        # Controles: id exato, outra tarefa e id mais longo não são
        # variante; conclusão registrada e aceite depois seguem válidos.
        with tempfile.TemporaryDirectory() as tmp:
            backlog = _backlog_sintetico(tmp, _BASE)
            (Path(tmp) / "2026-12-16.yaml").write_text(conclusao, encoding="utf-8")
            (Path(tmp) / "2026-12-20.yaml").write_text(
                "data: 2026-12-20\n"
                "tarefas:\n"
                "  - {id: VTX-248, status: em andamento}\n"
                "  - {id: VTX-2450, status: em andamento}\n",
                encoding="utf-8",
            )
            r = estado_do_backlog(backlog, date(2026, 12, 27), date(2026, 12, 27), 16)
            self.assertEqual(r["status"], "calibrada")

    def test_backlog_com_utf8_invalido_recusa_sem_eco(self):
        # Antes: UnicodeDecodeError escapava da leitura crua em vez da
        # recusa limpa de backlog ilegível.
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "projeto.yaml").write_bytes(b"tarefas: [\xff]\n")
            with self.assertRaises(ValueError) as ctx:
                estado_do_backlog(tmp, date(2026, 12, 27), None, 16)
            self.assertIn("ilegível", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
