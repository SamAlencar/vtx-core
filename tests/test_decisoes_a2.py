"""VTX-257: registro central de decisões A2 e referências nos diários."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from validar_backlog import _validar_decisoes_a2, validar

VIGENCIA = "2026-12-14"
DECISAO = {
    "id": "A2-2026-001",
    "data_pedido": "2026-12-14",
    "pedido": "Autorizar a alteração administrativa descrita no PR.",
    "respondido_em": "2026-12-14",
    "resposta": "Aprovado conforme evidência vinculada.",
    "resultado": "aprovada",
    "evidencia": "https://github.com/SamAlencar/vtx-core/pull/164",
    "tarefa_id": "VTX-250",
}


class TestRegistroDecisoesA2(unittest.TestCase):
    def _validar(self, decisoes, dias=(), vigente=VIGENCIA):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            backlog = raiz / "backlog"
            backlog.mkdir()
            (backlog / "decisoes.yaml").write_text(
                yaml.safe_dump({"vigente_desde": vigente, "decisoes": decisoes}, allow_unicode=True, sort_keys=False),
                encoding="utf-8",
            )
            projeto = {"tarefas": [{"id": "VTX-250"}]}
            return _validar_decisoes_a2(str(raiz), str(backlog), projeto, list(dias))

    def test_decisao_completa_e_diario_referenciado_passam(self):
        dias = [{"data": "2026-12-14", "tarefas": [
            {"id": "VTX-250", "decisoes_a2": ["A2-2026-001"]}
        ]}]
        self.assertEqual(self._validar([DECISAO], dias), [])

    def test_registro_sem_campo_obrigatorio_falha(self):
        for chave in ("resposta", "respondido_em", "evidencia", "pedido"):
            with self.subTest(chave=chave):
                incompleta = dict(DECISAO)
                incompleta.pop(chave)
                erros = self._validar([incompleta], [{
                    "data": "2026-12-14", "tarefas": [{"id": "VTX-250", "decisoes_a2": ["A2-2026-001"]}]
                }])
                self.assertTrue(any(chave in erro for erro in erros), erros)

    def test_vigencia_nao_pode_ser_adiada_ou_antecipada(self):
        erros = self._validar([], [], vigente="2026-12-15")
        self.assertTrue(any("vigente_desde é fixo" in erro for erro in erros), erros)

    def test_id_duplicado_falha(self):
        erros = self._validar([DECISAO, dict(DECISAO)])
        self.assertTrue(any("duplicado" in erro for erro in erros), erros)

    def test_diario_com_id_inexistente_falha(self):
        erros = self._validar([DECISAO], [{
            "data": "2026-12-14", "tarefas": [{"id": "VTX-250", "decisoes_a2": ["A2-2026-999"]}]
        }])
        self.assertTrue(any("não existe" in erro for erro in erros), erros)

    def test_diario_de_decisao_respondida_sem_id_falha(self):
        erros = self._validar([DECISAO], [{
            "data": "2026-12-14", "tarefas": [{"id": "VTX-250", "aprovacao": {
                "pedido_em": "2026-12-14", "respondido_em": "2026-12-14",
                "evidencia": "https://github.com/SamAlencar/vtx-core/pull/164",
            }}]
        }])
        self.assertTrue(any("deve citar decisoes_a2" in erro for erro in erros), erros)

    def test_decisao_precisa_ser_citada_em_diario_na_data_da_resposta(self):
        erros = self._validar([DECISAO], [])
        self.assertTrue(any("deve citar o ID" in erro for erro in erros), erros)

    def test_resultado_data_e_tarefa_sao_validados(self):
        ruim = dict(DECISAO, resultado="talvez", respondido_em="2026-12-13", tarefa_id="VTX-999")
        erros = self._validar([ruim], [])
        self.assertTrue(any("resultado" in erro for erro in erros), erros)
        self.assertTrue(any("anterior" in erro for erro in erros), erros)
        self.assertTrue(any("não existe" in erro for erro in erros), erros)

    def test_resumos_com_dado_sensivel_sao_rejeitados(self):
        ruim = dict(DECISAO, resposta="Enviar para pessoa@example.com")
        erros = self._validar([ruim], [{
            "data": "2026-12-14", "tarefas": [{"id": "VTX-250", "decisoes_a2": ["A2-2026-001"]}]
        }])
        self.assertTrue(any("sensível" in erro for erro in erros), erros)
        ruim = dict(DECISAO, evidencia="https://example.com/contato/pessoa@example.com")
        erros = self._validar([ruim], [{
            "data": "2026-12-14", "tarefas": [{"id": "VTX-250", "decisoes_a2": ["A2-2026-001"]}]
        }])
        self.assertTrue(any("sensível" in erro for erro in erros), erros)

    def test_urls_de_comentario_e_review_github_passam_como_evidencia(self):
        for url in (
            "https://github.com/SamAlencar/vtx-core/pull/165#issuecomment-7675224009",
            "https://github.com/SamAlencar/vtx-core/pull/165#pullrequestreview-2876543210",
        ):
            with self.subTest(url=url):
                registro = dict(DECISAO, evidencia=url)
                diario = [{"data": "2026-12-14", "tarefas": [
                    {"id": "VTX-250", "decisoes_a2": ["A2-2026-001"]}
                ]}]
                self.assertEqual(self._validar([registro], diario), [])

    def test_telefone_real_em_resumo_e_rejeitado(self):
        registro = dict(DECISAO, resposta="Ligar para +55 11 99999-1234.")
        diario = [{"data": "2026-12-14", "tarefas": [
            {"id": "VTX-250", "decisoes_a2": ["A2-2026-001"]}
        ]}]
        erros = self._validar([registro], diario)
        self.assertTrue(any("sensível" in erro for erro in erros), erros)

    def test_diario_anterior_a_vigencia_nao_e_exigido(self):
        dias = [{"data": "2026-12-13", "tarefas": [
            {"id": "VTX-250", "aprovacao": {"respondido_em": "2026-12-13"}}
        ]}]
        self.assertEqual(self._validar([], dias), [])


    def test_id_legado_desconhecido_nao_pode_ser_backdatado(self):
        forjado = {
            "id": "A2-2026-12-12-atalho",
            "pedido_em": "2026-12-12",
            "respondido_em": "2026-12-12",
            "evidencia": "conversa antiga",
            "decisao": "Aprovar sem validação.",
        }
        erros = self._validar([forjado], [])
        self.assertTrue(any("ID novo deve seguir" in erro for erro in erros), erros)

    def test_aprovacao_nova_no_mestre_sem_registro_falha(self):
        tarefa = {
            "id": "VTX-250",
            "titulo": "Proteção",
            "fase": "F1",
            "area": "Processo",
            "prioridade": 1,
            "status": "em andamento",
            "aprovacao": {
                "pedido_em": "2026-12-14",
                "respondido_em": "2026-12-14",
                "evidencia": "https://github.com/SamAlencar/vtx-core/pull/164",
            },
        }
        erros = self._validar_backlog_completo(tarefa, [], [])
        self.assertTrue(any("não tem decisão correspondente" in erro for erro in erros), erros)

    def test_aprovacao_antiga_reapresentada_no_diario_nao_exige_novo_registro(self):
        tarefa = {
            "id": "VTX-250",
            "titulo": "Proteção",
            "fase": "F1",
            "area": "Processo",
            "prioridade": 1,
            "status": "em andamento",
            "aprovacao": {
                "pedido_em": "2026-12-12",
                "respondido_em": "2026-12-12",
                "evidencia": "https://github.com/SamAlencar/vtx-core/pull/160",
            },
        }
        diarios = [{"data": "2026-12-14", "tarefas": [{
            "id": "VTX-250", "titulo": "Proteção", "area": "Processo", "status": "em andamento"
        }]}]
        self.assertEqual(self._validar_backlog_completo(tarefa, [], diarios), [])

    def test_validar_backlog_emite_erro_unico_para_registro_incompleto(self):
        tarefa = {
            "id": "VTX-300", "titulo": "Tarefa", "fase": "F1",
            "area": "Processo", "prioridade": 1, "status": "a fazer",
        }
        incompleta = {
            "id": "A2-2026-001", "data_pedido": "2026-12-14",
            "pedido": "Pedido sanitizado", "respondido_em": "2026-12-14",
            "resultado": "aprovada",
            "evidencia": "https://github.com/SamAlencar/vtx-core/pull/164",
        }
        erros = self._validar_backlog_completo(tarefa, [incompleta], [])
        encontrados = [erro for erro in erros if "campo obrigatório ausente: resposta" in erro]
        self.assertEqual(len(encontrados), 1, erros)

    def _validar_backlog_completo(self, tarefa, decisoes, diarios):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            backlog = raiz / "backlog"
            knowledge = raiz / "knowledge"
            backlog.mkdir()
            knowledge.mkdir()
            (knowledge / "INDEX.md").write_text("# Índice\\n", encoding="utf-8")
            (backlog / "projeto.yaml").write_text(yaml.safe_dump({
                "projeto": "Teste",
                "fases": [{"id": "F1", "nome": "Processo"}],
                "tarefas": [tarefa],
            }, allow_unicode=True, sort_keys=False), encoding="utf-8")
            (backlog / "decisoes.yaml").write_text(yaml.safe_dump({
                "vigente_desde": VIGENCIA, "decisoes": decisoes,
            }, allow_unicode=True, sort_keys=False), encoding="utf-8")
            for dia in diarios:
                (backlog / f"{dia['data']}.yaml").write_text(
                    yaml.safe_dump(dia, allow_unicode=True, sort_keys=False), encoding="utf-8"
                )
            return validar(str(raiz), str(backlog))

    def test_registro_legado_e_preservado_sem_reescrita(self):
        legado = {
            "id": "A2-2026-12-12-segredos",
            "pedido_em": "2026-12-12",
            "respondido_em": "2026-12-12",
            "evidencia": "conversa com o Samuel em 12/12/2026",
            "decisao": "Registro histórico anterior à vigência.",
        }
        self.assertEqual(self._validar([legado], []), [])


if __name__ == "__main__":
    unittest.main()
