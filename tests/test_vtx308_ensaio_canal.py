"""Harness sintético E2E offline do canal de decisões (VTX-308).

Não chama rede, não lê variáveis de ambiente e não usa token/segredo.
A integração HTTP/Access/UI real fica bloqueada até VTX-305 e VTX-306.
"""
from __future__ import annotations

import copy
import importlib.util
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "validar_decisoes_canal", RAIZ / "scripts" / "validar_decisoes_canal.py"
)
canal = importlib.util.module_from_spec(_SPEC)
assert _SPEC.loader is not None
_SPEC.loader.exec_module(canal)


def pedido_sintetico() -> dict:
    pedido = {
        "versao": 1,
        "id": "DEC-2026-308",
        "tarefa_id": "VTX-308",
        "pergunta": "Aprovar o ensaio sintético do canal?",
        "opcoes": [
            {"id": "aceitar", "rotulo": "Aceitar ensaio"},
            {"id": "rejeitar", "rotulo": "Rejeitar ensaio"},
        ],
        "recomendacao": "aceitar",
        "limites": "Somente fixture sintética; sem produção, custo ou publicação.",
        "pedido_em": "2026-12-17",
        "valido_ate": "2026-12-31",
        "status": "pendente",
    }
    pedido["contexto_hash"] = canal.calcular_hash_contexto(pedido)
    return pedido


def registro_sintetico(pedido: dict) -> dict:
    return {
        "versao": 1,
        "id": pedido["id"],
        "opcao_escolhida": "aceitar",
        "decidido_por": canal.EMAIL_AUTORIZADO,
        "decidido_em": "2026-12-17",
        "contexto_hash": pedido["contexto_hash"],
    }


class EnsaioCanalVTX308(unittest.TestCase):
    def _gravar_canal(self, raiz: Path, pedido: dict, registro: dict) -> None:
        pedidos = raiz / "backlog" / "decisoes" / "pedidos"
        registros = raiz / "backlog" / "decisoes" / "registros"
        pedidos.mkdir(parents=True)
        registros.mkdir(parents=True)
        (pedidos / f"{pedido['id']}.yaml").write_text(
            yaml.safe_dump(pedido, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
        (registros / f"{registro['id']}.yaml").write_text(
            yaml.safe_dump(registro, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )

    def test_registro_sintetico_ponta_a_ponta(self) -> None:
        pedido = pedido_sintetico()
        registro = registro_sintetico(pedido)
        self.assertEqual(canal.validar_pedido(pedido, f"{pedido['id']}.yaml"), [])
        self.assertEqual(canal.validar_registro(registro, f"{registro['id']}.yaml", pedido), [])
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            self._gravar_canal(raiz, pedido, registro)
            self.assertEqual(canal.validar_canal(raiz), [])

    def test_email_nao_autorizado_e_rejeitado(self) -> None:
        pedido = pedido_sintetico()
        registro = registro_sintetico(pedido)
        registro["decidido_por"] = "nao-autorizado@example.invalid"
        erros = canal.validar_registro(registro, f"{registro['id']}.yaml", pedido)
        self.assertTrue(any("e-mail autorizado" in erro for erro in erros))
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            self._gravar_canal(raiz, pedido, registro)
            erros_canal = canal.validar_canal(raiz)
        self.assertTrue(any("e-mail autorizado" in erro for erro in erros_canal))

    def test_contexto_e_registro_adulterados_sao_rejeitados(self) -> None:
        pedido = pedido_sintetico()
        registro = registro_sintetico(pedido)
        adulterado = copy.deepcopy(pedido)
        adulterado["pergunta"] = "Pergunta substituída após a apresentação."
        erros_pedido = canal.validar_pedido(adulterado, f"{pedido['id']}.yaml")
        self.assertTrue(any("contexto_hash diverge" in erro for erro in erros_pedido))
        registro_adulterado = copy.deepcopy(registro)
        registro_adulterado["contexto_hash"] = "0" * 64
        erros_registro = canal.validar_registro(registro_adulterado, f"{registro['id']}.yaml", pedido)
        self.assertTrue(any("contexto_hash diverge" in erro for erro in erros_registro))
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            self._gravar_canal(raiz, pedido, registro_adulterado)
            erros_canal = canal.validar_canal(raiz)
        self.assertTrue(any("contexto_hash diverge" in erro for erro in erros_canal))


if __name__ == "__main__":
    unittest.main()
