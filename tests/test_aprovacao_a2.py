"""VTX-174: evidência verificável de aprovação A2 no backlog."""
import datetime
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import yaml

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))

import exportar_painel
from backlog_lib import carregar
from validar_backlog import validar

ENTREGAVEL = "knowledge/doc.md"


def _tarefa(status="concluído", **extra):
    t = {"id": "VTX-300", "titulo": "Ação A2", "fase": "F8", "area": "Qualidade",
         "prioridade": 1, "status": status, "entregavel": ENTREGAVEL}
    t.update(extra)
    return t


def _montar(pasta: Path, tarefa, diarios=()):
    (pasta / "backlog").mkdir()
    (pasta / "knowledge").mkdir()
    (pasta / ENTREGAVEL).write_text("# Doc\n", encoding="utf-8")
    (pasta / "knowledge" / "INDEX.md").write_text("# Índice\n[d](doc.md)\n", encoding="utf-8")
    (pasta / "backlog" / "projeto.yaml").write_text(yaml.safe_dump({
        "projeto": "Teste", "fases": [{"id": "F8", "nome": "Qualidade"}], "tarefas": [tarefa],
    }, allow_unicode=True, sort_keys=False), encoding="utf-8")
    for data, entrada in diarios:
        base = {"id": "VTX-300", "titulo": "Ação A2", "area": "Qualidade"}
        base.update(entrada)
        (pasta / "backlog" / f"{data}.yaml").write_text(
            yaml.safe_dump({"data": data, "tarefas": [base]}, allow_unicode=True, sort_keys=False),
            encoding="utf-8")


def _erros(tarefa, diarios=()):
    with tempfile.TemporaryDirectory() as tmp:
        pasta = Path(tmp)
        _montar(pasta, tarefa, diarios)
        return validar(str(pasta), str(pasta / "backlog"))


OK = {"pedido_em": "2026-12-01", "respondido_em": "2026-12-02",
      "evidencia": "https://github.com/SamAlencar/vtx-core/pull/60#issuecomment-1"}


class TestValidacaoA2(unittest.TestCase):
    def test_tarefa_sem_bloco_continua_valida(self):
        self.assertEqual(_erros(_tarefa()), [])

    def test_concluida_com_evidencia_passa(self):
        self.assertEqual(_erros(_tarefa(aprovacao=dict(OK))), [])

    def test_concluida_sem_resposta_falha(self):
        erros = _erros(_tarefa(aprovacao={"pedido_em": "2026-12-01"}))
        self.assertTrue(any("VTX-300" in e and "sem evidência" in e for e in erros), erros)

    def test_concluida_sem_evidencia_falha(self):
        bloco = {"pedido_em": "2026-12-01", "respondido_em": "2026-12-02"}
        self.assertTrue(any("sem evidência" in e for e in _erros(_tarefa(aprovacao=bloco))))

    def test_aguardando_so_com_pedido_passa(self):
        self.assertEqual(_erros(_tarefa("aguardando", aprovacao={"pedido_em": "2026-12-01"})), [])

    def test_bloco_sem_pedido_falha(self):
        self.assertTrue(any("pedido_em" in e for e in _erros(_tarefa("aguardando", aprovacao={}))))

    def test_evidencia_vaga_falha(self):
        bloco = dict(OK, evidencia="ok, ele aprovou")
        self.assertTrue(any("evidencia" in e for e in _erros(_tarefa(aprovacao=bloco))))

    def test_evidencia_pr_ou_caminho_passa(self):
        # Caminhos precisam existir na raiz temporária montada por _erros.
        for ev in ("#60", "knowledge/doc.md", "backlog/projeto.yaml"):
            self.assertEqual(_erros(_tarefa(aprovacao=dict(OK, evidencia=ev))), [], ev)

    def test_evidencia_sim_ok_ou_pr_zero_falha(self):
        for ev in ("sim/ok", "aprovado/pelo-samuel", "#0", "ok", "sim"):
            erros = _erros(_tarefa(aprovacao=dict(OK, evidencia=ev)))
            self.assertTrue(any("evidencia" in e for e in erros), (ev, erros))

    def test_evidencia_diretorio_falha(self):
        erros = _erros(_tarefa(aprovacao=dict(OK, evidencia="knowledge/")))
        self.assertTrue(any("evidencia" in e for e in erros), erros)
        erros = _erros(_tarefa(aprovacao=dict(OK, evidencia="backlog/../knowledge")))
        self.assertTrue(any("evidencia" in e for e in erros), erros)

    def test_evidencia_caminho_inexistente_falha(self):
        erros = _erros(_tarefa(aprovacao=dict(OK, evidencia="knowledge/nao-existe.md")))
        self.assertTrue(any("evidencia" in e for e in erros), erros)

    def test_evidencia_com_dado_sensivel_falha_sem_ecoar_o_valor(self):
        # Valores montados em tempo de execução: nenhum padrão sensível literal
        # entra no repositório nem na mensagem de erro do validador.
        token = "ghp_" + "A" * 20
        email = "pessoa" + "@" + "example.com"
        for ev in (f"https://github.com/SamAlencar/vtx-core/pull/60?token={token}",
                   f"https://example.com/aprovacao/{email}"):
            erros = _erros(_tarefa(aprovacao=dict(OK, evidencia=ev)))
            self.assertTrue(any("sensível" in e for e in erros), (ev, erros))
            self.assertFalse(any(token in e or email in e for e in erros), erros)

    def test_evidencia_link_com_credencial_embutida_falha(self):
        ev = "https://" + "usuario" + ":" + "senha" + "@example.com/aprovacao"
        erros = _erros(_tarefa(aprovacao=dict(OK, evidencia=ev)))
        self.assertTrue(any("credencial" in e for e in erros), erros)
        self.assertFalse(any("senha" in e for e in erros), erros)

    def test_resposta_antes_do_pedido_falha(self):
        bloco = dict(OK, respondido_em="2026-11-30")
        self.assertTrue(any("antes" in e for e in _erros(_tarefa(aprovacao=bloco))))

    def test_data_invalida_e_chave_desconhecida_falham(self):
        erros = _erros(_tarefa(aprovacao=dict(OK, pedido_em="01/12/2026")))
        self.assertTrue(any("pedido_em" in e and "AAAA-MM-DD" in e for e in erros))
        erros = _erros(_tarefa(aprovacao=dict(OK, aprovado_por="Samuel")))
        self.assertTrue(any("aprovado_por" in e for e in erros))

    def test_bloco_que_nao_e_mapa_falha(self):
        self.assertTrue(any("mapa" in e for e in _erros(_tarefa(aprovacao="sim"))))

    def test_datas_sem_aspas_passam(self):
        bloco = dict(OK, pedido_em=datetime.date(2026, 12, 1), respondido_em=datetime.date(2026, 12, 2))
        self.assertEqual(_erros(_tarefa(aprovacao=bloco)), [])

    def test_evidencia_no_diario_mais_recente_completa_o_pedido_do_mestre(self):
        tarefa = _tarefa("aguardando", aprovacao={"pedido_em": "2026-12-01"})
        diarios = [("2026-12-02", {"status": "concluído",
                                   "aprovacao": {"respondido_em": "2026-12-02", "evidencia": "#60"}})]
        self.assertEqual(_erros(tarefa, diarios), [])

    def test_concluida_no_diario_sem_evidencia_falha(self):
        tarefa = _tarefa("aguardando", aprovacao={"pedido_em": "2026-12-01"})
        diarios = [("2026-12-02", {"status": "concluído"})]
        self.assertTrue(any("sem evidência" in e for e in _erros(tarefa, diarios)))

    def test_backlog_real_continua_valido(self):
        self.assertEqual(validar(RAIZ, os.path.join(RAIZ, "backlog")), [])


class TestCarregarMescla(unittest.TestCase):
    def test_diario_mais_recente_prevalece_por_campo(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            _montar(pasta, _tarefa("aguardando", aprovacao={"pedido_em": "2026-12-01"}), [
                ("2026-12-02", {"status": "aguardando", "aprovacao": {"evidencia": "#1"}}),
                ("2026-12-03", {"status": "concluído",
                                "aprovacao": {"respondido_em": "2026-12-03", "evidencia": "#60"}}),
            ])
            projeto, _ = carregar(str(pasta / "backlog"))
        self.assertEqual(projeto["tarefas"][0]["aprovacao"], {
            "pedido_em": "2026-12-01", "respondido_em": "2026-12-03", "evidencia": "#60"})


class TestPainelNaoVaza(unittest.TestCase):
    def test_aprovacao_fica_fora_do_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            bloco = dict(OK, evidencia="PRIVADO-EVIDENCIA-7c1d")
            _montar(pasta, _tarefa(aprovacao=bloco), [("2026-12-02", {"status": "concluído", "aprovacao": bloco})])
            saida = pasta / "painel.json"
            with redirect_stdout(StringIO()):
                exportar_painel.main(str(pasta / "backlog"), str(saida))
            texto = saida.read_text(encoding="utf-8")
        self.assertNotIn("aprovacao", texto)
        self.assertNotIn("PRIVADO-EVIDENCIA-7c1d", texto)
        json.loads(texto)


if __name__ == "__main__":
    unittest.main()
