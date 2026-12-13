"""VTX-257: registro central de decisões A2 e referências nos diários."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from validar_backlog import _validar_decisoes_a2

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
            projeto = {"tarefas": [{"id": "VTX-250", "aprovacao": {
                "pedido_em": "2026-12-14", "respondido_em": "2026-12-14",
                "evidencia": "https://github.com/SamAlencar/vtx-core/pull/164",
            }}]}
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
            "data": "2026-12-14", "tarefas": [{"id": "VTX-250"}]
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

    def test_diario_anterior_a_vigencia_nao_e_exigido(self):
        dias = [{"data": "2026-12-13", "tarefas": [
            {"id": "VTX-250", "aprovacao": {"respondido_em": "2026-12-13"}}
        ]}]
        self.assertEqual(self._validar([], dias), [])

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
