"""VTX-088: contrato, estados e vínculo da fila com o registro central A2."""
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.validar_aprovacoes import validar


def _raiz(central=True):
    tmp = tempfile.TemporaryDirectory()
    raiz = Path(tmp.name)
    (raiz / "backlog").mkdir()
    (raiz / "backlog" / "projeto.yaml").write_text(
        'projeto: Teste\nfases: []\ntarefas:\n  - id: VTX-088\n',
        encoding="utf-8",
    )
    if central:
        (raiz / "backlog" / "decisoes.yaml").write_text(
            'vigente_desde: "2026-12-14"\ndecisoes:\n'
            '  - id: A2-2026-002\n    resultado: aprovada\n',
            encoding="utf-8",
        )
    return tmp, raiz


def _item(**alteracoes):
    item = {
        "id": "APR-2026-001",
        "tarefa_id": "VTX-088",
        "categoria": "escopo_prazo",
        "pedido": "Aprovar mudança de escopo.",
        "motivo": "A entrega depende da decisão.",
        "opcoes": ["A) aprovar", "B) não fazer"],
        "impacto_risco": "Sem custo; mudança reversível antes da publicação.",
        "pedido_em": "2026-12-14",
        "prazo_decisao": "2026-12-20",
        "status": "aguardando",
    }
    item.update(alteracoes)
    return item


class TestFilaAprovacoes(unittest.TestCase):
    def test_arquivo_vazio_valido(self):
        tmp, raiz = _raiz()
        with tmp:
            self.assertEqual(validar({"versao": 1, "aprovacoes": []}, raiz), [])

    def test_pedido_pendente_valido(self):
        tmp, raiz = _raiz()
        with tmp:
            self.assertEqual(validar({"versao": 1, "aprovacoes": [_item()]}, raiz), [])

    def test_resposta_exige_decisao_central_e_data(self):
        tmp, raiz = _raiz()
        with tmp:
            item = _item(status="respondida", decisao_a2_id="A2-2026-002",
                         respondido_em="2026-12-15")
            self.assertEqual(validar({"versao": 1, "aprovacoes": [item]}, raiz), [])
            item["decisao_a2_id"] = "A2-2026-999"
            self.assertTrue(any("ausente de backlog/decisoes.yaml" in erro
                                for erro in validar({"versao": 1, "aprovacoes": [item]}, raiz)))

    def test_pendente_nao_pode_conter_resposta(self):
        tmp, raiz = _raiz()
        with tmp:
            item = _item(decisao_a2_id="A2-2026-002")
            self.assertTrue(any("aguardando não pode conter" in erro
                                for erro in validar({"versao": 1, "aprovacoes": [item]}, raiz)))

    def test_id_duplicado_e_chave_desconhecida_falham(self):
        tmp, raiz = _raiz()
        with tmp:
            item = _item(chave_inventada="valor")
            erros = validar({"versao": 1, "aprovacoes": [item, dict(item)]}, raiz)
            self.assertTrue(any("chaves desconhecidas" in erro for erro in erros))
            self.assertTrue(any("id duplicado" in erro for erro in erros))

    def test_datas_e_opcoes_invalidas_falham(self):
        tmp, raiz = _raiz()
        with tmp:
            item = _item(pedido_em="14/12/2026", prazo_decisao="2026-12-13", opcoes=["A"])
            erros = validar({"versao": 1, "aprovacoes": [item]}, raiz)
            self.assertTrue(any("data AAAA-MM-DD" in erro for erro in erros))
            self.assertTrue(any("opcoes" in erro for erro in erros))

    def test_retirada_exige_data_e_motivo(self):
        tmp, raiz = _raiz()
        with tmp:
            item = _item(status="retirada", encerrada_em="2026-12-15",
                         motivo_encerramento="Pedido retirado pelo solicitante.")
            self.assertEqual(validar({"versao": 1, "aprovacoes": [item]}, raiz), [])
            item.pop("motivo_encerramento")
            self.assertTrue(any("motivo_encerramento" in erro
                                for erro in validar({"versao": 1, "aprovacoes": [item]}, raiz)))

    def test_tarefa_precisa_existir_no_backlog_mestre(self):
        tmp, raiz = _raiz()
        with tmp:
            item = _item(tarefa_id="VTX-999")
            erros = validar({"versao": 1, "aprovacoes": [item]}, raiz)
            self.assertTrue(any("não existe em backlog/projeto.yaml" in erro
                                for erro in erros))

    def test_categoria_e_tarefa_tem_formato_controlado(self):
        tmp, raiz = _raiz()
        with tmp:
            item = _item(categoria="qualquer", tarefa_id="VTX-88")
            erros = validar({"versao": 1, "aprovacoes": [item]}, raiz)
            self.assertTrue(any("categoria inválida" in erro for erro in erros))
            self.assertTrue(any("tarefa_id" in erro for erro in erros))


if __name__ == "__main__":
    unittest.main()
