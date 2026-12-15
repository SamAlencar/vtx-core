"""VTX-249: verificador do painel-central (frescor, reflexo do backlog e vazamento). Sem rede."""
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime, timedelta
from io import StringIO

import yaml

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))

import verificar_painel as vp

AGORA = datetime(2026, 12, 12, 17, 0, tzinfo=UTC)
NOTA_PRIVADA = "Combinado por telefone com o fornecedor; detalhe interno que não pode sair."
TOKEN_FALSO = "ghp_" + "A1b2C3d4E5f6G7h8I9j0"  # montado em partes para não parecer segredo no repositório


def painel(feitos, total, ultimo_diario):
    """Recorte do formato real de painel-central/modulos/vtx.json."""
    quando = f"{ultimo_diario}T12:00:00-03:00"
    return {
        "$schema": "../schema/modulo.schema.json", "id": "vtx", "nome": "VTX",
        "agente": {"id": "vix", "nome": "Vix", "papel": "Operação da VTX"},
        "resumo": f"{feitos} de {total} tarefas concluídas.", "exemplo": False,
        "fonte": {"tipo": "github", "detalhe": "Lido via API."}, "status": "saudavel",
        "saude": {"motivo": "Rotina diária."}, "atualizado_em": quando,
        "projetos": [{
            "id": "vtx-core", "nome": "VTX Core", "repo": "SamAlencar/vtx-core",
            "url": "https://github.com/SamAlencar/vtx-core", "descricao": "Base", "status": "ativo",
            "saude": "saudavel", "saude_motivo": "ok",
            "progresso": {"feitos": feitos, "total": total, "percentual": 50.0},
            "ultima_atividade": quando, "nota": "Nota pública.",
            "frentes": [{"nome": "Fundação", "feitos": feitos, "total": total, "percentual": 50.0}],
            "destaques": [{"id": "VTX-002", "texto": "Segunda tarefa"}],
        }],
        "prazos": [],
        "rotinas": [{"nome": "Backlog diário da VTX", "frequencia": "diária", "ultima_execucao": quando,
                     "status": "em_dia", "nota": "Conclusões do dia."}],
        "aguardando_samuel": [],
        "atividade": [{"quando": quando, "resumo": "Concluiu VTX-001 — Primeira tarefa",
                       "projeto_id": "vtx-core", "link": None}],
        "links": [{"rotulo": "vtx-core", "url": "https://github.com/SamAlencar/vtx-core"}],
        "avisos": [],
    }


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.backlog = self.tmp.name
        self.gravar("projeto.yaml", {"projeto": "VTX", "fases": [{"id": "F1", "nome": "Fundação"}], "tarefas": [
            {"id": "VTX-001", "titulo": "Primeira tarefa", "fase": "F1", "area": "Geral", "prioridade": 1,
             "status": "a fazer", "entregavel": "knowledge/arquivo-privado-de-teste.md", "notas": NOTA_PRIVADA},
            {"id": "VTX-002", "titulo": "Segunda tarefa", "fase": "F1", "area": "Geral", "prioridade": 2,
             "status": "a fazer"},
        ]})
        self.gravar("2026-12-11.yaml", {"data": "2026-12-11", "tarefas": [
            {"id": "VTX-001", "titulo": "Primeira tarefa", "area": "Geral", "status": "concluído",
             "responsavel": "agente-orquestrador", "notas": "PR mesclado."}]})

    def tearDown(self):
        self.tmp.cleanup()

    def gravar(self, nome, doc):
        with open(os.path.join(self.backlog, nome), "w", encoding="utf-8") as f:
            yaml.safe_dump(doc, f, allow_unicode=True, sort_keys=False)

    def verificar(self, dado, horas_mudanca, horas_commit, **kw):
        return vp.verificar(dado, self.backlog, AGORA, 2.0, AGORA - timedelta(hours=horas_commit),
                            [AGORA - timedelta(hours=horas_mudanca)], **kw)


class TestFrescor(Base):
    def test_backlog_espelhado(self):
        self.assertEqual(vp.esperado_do_backlog(self.backlog), {"total": 2, "feitos": 1, "ultimo_diario": "2026-12-11"})

    def test_painel_atualizado_silencia(self):
        res = self.verificar(painel(1, 2, "2026-12-11"), horas_mudanca=30, horas_commit=29)
        self.assertTrue(res["ok"], res["alertas"])
        self.assertEqual(res["alertas"], [])

    def test_commit_antigo_sem_divergencia_nao_alerta(self):
        # O gerador só comita se algo muda: commit velho com dados iguais é painel em dia.
        res = self.verificar(painel(1, 2, "2026-12-11"), horas_mudanca=1, horas_commit=72)
        self.assertTrue(res["ok"], res["alertas"])

    def test_parada_simulada_alerta(self):
        self.gravar("2026-12-12.yaml", {"data": "2026-12-12", "tarefas": [
            {"id": "VTX-002", "titulo": "Segunda tarefa", "area": "Geral", "status": "concluído"}]})
        res = self.verificar(painel(1, 2, "2026-12-11"), horas_mudanca=5, horas_commit=8)
        self.assertFalse(res["ok"])
        self.assertTrue(any("painel parado" in a for a in res["alertas"]), res["alertas"])
        self.assertIn("feitos: painel 1 x backlog 2", res["alertas"][0])

    def test_relogio_e_a_primeira_mudanca_sem_reflexo(self):
        mudancas = [AGORA - timedelta(hours=h) for h in (10, 3, 0.5)]  # 10 h = antes do commit
        res = vp.verificar(painel(0, 2, "2026-12-11"), self.backlog, AGORA, 2.0,
                           AGORA - timedelta(hours=8), mudancas)
        self.assertFalse(res["ok"])
        self.assertEqual(res["frescor"]["horas_desde_mudanca_pendente"], 3.0)

    def test_divergencia_recente_aguarda_ciclo(self):
        res = self.verificar(painel(0, 2, "2026-12-11"), horas_mudanca=0.5, horas_commit=8)
        self.assertTrue(res["ok"], res["alertas"])
        self.assertTrue(res["avisos"])

    def test_commit_posterior_que_diverge_alerta(self):
        res = self.verificar(painel(0, 2, "2026-12-11"), horas_mudanca=5, horas_commit=1)
        self.assertFalse(res["ok"])
        self.assertIn("ainda diverge", res["alertas"][0])

    def test_divergencia_sem_historico_de_mudanca_alerta(self):
        # Sem timestamp confiável, divergência não pode ser tratada como painel em dia.
        res = vp.verificar(
            painel(0, 2, "2026-12-11"),
            self.backlog,
            AGORA,
            2.0,
            AGORA - timedelta(hours=8),
            [],
        )
        self.assertFalse(res["ok"])
        self.assertTrue(
            any("não há data de mudança do backlog" in alerta for alerta in res["alertas"]),
            res["alertas"],
        )


class TestVazamento(Base):
    def test_painel_real_sem_vazamento(self):
        self.assertEqual(vp.checar_vazamento(painel(1, 2, "2026-12-11"), vp.textos_privados(self.backlog)), [])

    def test_campos_e_padroes_privados_alertam(self):
        dado = painel(1, 2, "2026-12-11")
        dado["projetos"][0]["notas"] = "x"
        dado["projetos"][0]["campo_novo"] = "y"
        dado["atividade"][0]["resumo"] = "Contato: fulano@exemplo.com.br"
        dado["avisos"] = ["CPF 123.456.789-09", f"chave {TOKEN_FALSO}", NOTA_PRIVADA]
        res = self.verificar(dado, horas_mudanca=30, horas_commit=29)
        self.assertFalse(res["ok"])
        texto = "\n".join(res["alertas"])
        for esperado in ("chave privada 'notas'", "fora da allowlist do schema 'campo_novo'", "padrão e-mail",
                         "padrão CPF", "padrão token", "texto literal de notas"):
            self.assertIn(esperado, texto)
        for sensivel in ("fulano@", "123.456.789-09", TOKEN_FALSO, NOTA_PRIVADA):
            self.assertNotIn(sensivel, texto)

    def test_extras_sao_checados(self):
        res = self.verificar(painel(1, 2, "2026-12-11"), 30, 29, extras={"tek.json": {"responsavel": "z"}})
        self.assertEqual(res["alertas"], ["tek.json: chave privada 'responsavel' em $.responsavel"])


class TestCli(Base):
    def rodar(self, dado, *args):
        caminho = os.path.join(self.backlog, "vtx.json")
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(dado, f, ensure_ascii=False)
        saida = StringIO()
        with redirect_stdout(saida):
            codigo = vp.main(["--painel", caminho, "--backlog", self.backlog, "--agora", AGORA.isoformat(), *args])
        return codigo, saida.getvalue()

    def test_saida_0_e_1(self):
        base = ["--commit-em", (AGORA - timedelta(hours=8)).isoformat(),
                "--backlog-alterado-em", (AGORA - timedelta(hours=5)).isoformat()]
        codigo, texto = self.rodar(painel(1, 2, "2026-12-11"), *base)
        self.assertEqual(codigo, 0)
        self.assertTrue(texto.startswith("OK"))
        codigo, texto = self.rodar(painel(0, 2, "2026-12-11"), *base, "--json")
        self.assertEqual(codigo, 1)
        res = json.loads(texto)
        self.assertFalse(res["ok"])
        self.assertIn("painel parado", res["alertas"][0])

    def test_json_invalido_retorna_2_sem_repetir_conteudo(self):
        marcador = "CONTEUDO_PRIVADO_DE_TESTE"
        caminho = os.path.join(self.backlog, "painel-invalido.json")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write('{"nota":"' + marcador + '"')

        saida = StringIO()
        with redirect_stderr(saida):
            codigo = vp.main(["--painel", caminho, "--backlog", self.backlog])

        self.assertEqual(codigo, 2)
        self.assertIn("JSONDecodeError", saida.getvalue())
        self.assertNotIn(marcador, saida.getvalue())

    def test_sem_data_de_commit_usa_atualizado_em_sem_rede(self):
        commits = os.path.join(self.backlog, "commits.json")
        with open(commits, "w", encoding="utf-8") as f:
            json.dump([], f)
        codigo, _ = self.rodar(painel(1, 2, "2026-12-11"), "--commits", commits,
                               "--backlog-alterado-em", (AGORA - timedelta(hours=40)).isoformat())
        self.assertEqual(codigo, 0)


if __name__ == "__main__":
    unittest.main()
