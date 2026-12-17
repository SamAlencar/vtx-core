"""Testes do canal de decisões por registro estruturado (VTX-304/VTX-307)."""
from __future__ import annotations

import copy
import importlib.util
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "validar_decisoes_canal", RAIZ / "scripts" / "validar_decisoes_canal.py"
)
canal = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(canal)


def pedido_valido() -> dict:
    pedido = {
        "versao": 1,
        "id": "DEC-2026-001",
        "tarefa_id": "VTX-304",
        "pergunta": "Aprovar a opção recomendada?",
        "opcoes": [
            {"id": "aprovar", "rotulo": "Aprovar"},
            {"id": "nao-fazer", "rotulo": "Não fazer"},
        ],
        "recomendacao": "aprovar",
        "limites": "Sem custo, sem publicação e reversível por novo registro.",
        "pedido_em": "2026-12-17",
        "valido_ate": "2026-12-31",
        "status": "pendente",
    }
    pedido["contexto_hash"] = canal.calcular_hash_contexto(pedido)
    return pedido


def registro_valido(pedido: dict) -> dict:
    return {
        "versao": 1,
        "id": pedido["id"],
        "opcao_escolhida": "aprovar",
        "decidido_por": canal.EMAIL_AUTORIZADO,
        "decidido_em": "2026-12-17",
        "contexto_hash": pedido["contexto_hash"],
    }


class CanalDecisoesTest(unittest.TestCase):
    def test_pedido_e_registro_validos(self) -> None:
        pedido = pedido_valido()
        self.assertEqual(canal.validar_pedido(pedido, "DEC-2026-001.yaml"), [])
        self.assertEqual(
            canal.validar_registro(registro_valido(pedido), "DEC-2026-001.yaml", pedido), []
        )

    def test_opcao_invalida_recusada(self) -> None:
        pedido = pedido_valido()
        registro = registro_valido(pedido)
        registro["opcao_escolhida"] = "inventada"
        self.assertTrue(canal.validar_registro(registro, "DEC-2026-001.yaml", pedido))

    def test_decisao_expirada_recusada(self) -> None:
        pedido = pedido_valido()
        registro = registro_valido(pedido)
        registro["decidido_em"] = "2027-01-01"
        self.assertTrue(canal.validar_registro(registro, "DEC-2026-001.yaml", pedido))

    def test_hash_divergente_recusado(self) -> None:
        pedido = pedido_valido()
        adulterado = copy.deepcopy(pedido)
        adulterado["pergunta"] = "Outra pergunta?"
        self.assertTrue(canal.validar_pedido(adulterado, "DEC-2026-001.yaml"))
        registro = registro_valido(pedido)
        registro["contexto_hash"] = "0" * 64
        self.assertTrue(canal.validar_registro(registro, "DEC-2026-001.yaml", pedido))

    def test_email_nao_autorizado_recusado(self) -> None:
        pedido = pedido_valido()
        registro = registro_valido(pedido)
        registro["decidido_por"] = "outra-pessoa@example.com"
        self.assertTrue(canal.validar_registro(registro, "DEC-2026-001.yaml", pedido))

    def test_pedido_inexistente_e_chave_desconhecida(self) -> None:
        pedido = pedido_valido()
        self.assertTrue(
            canal.validar_registro(registro_valido(pedido), "DEC-2026-001.yaml", None)
        )
        pedido["extra"] = "x"
        self.assertTrue(canal.validar_pedido(pedido, "DEC-2026-001.yaml"))

    def test_canal_em_disco_e_duplicata(self) -> None:
        pedido = pedido_valido()
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            for sub in ("pedidos", "registros"):
                (raiz / "backlog" / "decisoes" / sub).mkdir(parents=True)
            (raiz / "backlog/decisoes/pedidos/DEC-2026-001.yaml").write_text(
                yaml.safe_dump(pedido, allow_unicode=True), encoding="utf-8"
            )
            (raiz / "backlog/decisoes/registros/DEC-2026-001.yaml").write_text(
                yaml.safe_dump(registro_valido(pedido), allow_unicode=True), encoding="utf-8"
            )
            self.assertEqual(canal.validar_canal(raiz), [])

    def test_repositorio_atual_valido(self) -> None:
        self.assertEqual(canal.validar_canal(RAIZ), [])


if __name__ == "__main__":
    unittest.main()
