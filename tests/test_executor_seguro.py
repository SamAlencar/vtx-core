"""VTX-289: agente usa a credencial pelo executor sem ver o valor.

Todos os valores são sintéticos e existem só no ambiente injetado pelo
teste (lado do executor/serviço). A interface do agente — ``executar`` e
a CLI — recebe apenas nome lógico e parâmetros não secretos e devolve
metadados sanitizados; nenhum teste de saída contém o valor sintético.
"""

from __future__ import annotations

import contextlib
import hashlib
import hmac
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

from scripts.executor_seguro import (
    ErroExecutor,
    carregar_registro,
    executar,
    main,
    sanitizar,
)

RAIZ = Path(__file__).resolve().parents[1]
SEGREDO_SINTETICO = "sintetico-nao-real-vtx289"
VARIAVEL = "VTX_TESTE_TOKEN"
HOJE = date(2026, 12, 15)


def _operacao(**mudancas):
    base = {
        "nome": "assinar-desafio",
        "variavel": VARIAVEL,
        "conta_servico": "svc-vtx-core-dev-executor",
        "projeto": "vtx-core",
        "ambiente": "dev",
        "finalidade": "Prova de uso sem expor o valor",
        "escopo": ["desafio:assinar"],
        "revisao_ate": "2027-06-30",
        "origem": "Teste sintético da VTX-289; nenhuma credencial real",
    }
    base.update(mudancas)
    return base


def _registro(operacoes):
    with tempfile.TemporaryDirectory() as diretorio:
        caminho = Path(diretorio) / "registro.json"
        caminho.write_text(
            json.dumps({"operacoes": operacoes}), encoding="utf-8"
        )
        return carregar_registro(caminho, hoje=HOJE)


class TestExecutorSeguro(unittest.TestCase):
    def test_agente_usa_sem_ver_o_valor_e_servico_verifica(self):
        registro = _registro([_operacao()])
        desafio = "desafio-sintetico-0123456789"
        resultado = executar(
            "assinar-desafio",
            registro,
            "dev",
            {"desafio": desafio},
            environ={VARIAVEL: SEGREDO_SINTETICO},
        )
        self.assertEqual(resultado["resultado"], "sucesso")
        self.assertEqual(
            resultado["conta_servico"], "svc-vtx-core-dev-executor"
        )
        self.assertEqual(resultado["escopo"], ["desafio:assinar"])
        self.assertNotIn(SEGREDO_SINTETICO, json.dumps(resultado))
        # Lado do serviço, que conhece a credencial, verifica a prova.
        esperado = hmac.new(
            SEGREDO_SINTETICO.encode(),
            f"vtx-executor:assinar-desafio:{desafio}".encode(),
            hashlib.sha256,
        ).hexdigest()
        self.assertEqual(resultado["detalhe"]["prova_hmac_sha256"], esperado)

    def test_verificar_presenca_sem_parametros(self):
        registro = _registro(
            [
                _operacao(
                    nome="verificar-presenca", escopo=["presenca:verificar"]
                )
            ]
        )
        resultado = executar(
            "verificar-presenca",
            registro,
            "dev",
            environ={VARIAVEL: SEGREDO_SINTETICO},
        )
        self.assertEqual(resultado["detalhe"], {"presente": True})
        self.assertNotIn(SEGREDO_SINTETICO, json.dumps(resultado))

    def test_recusas_fail_closed_sem_emitir_valor(self):
        registro = _registro([_operacao()])
        casos = [
            ("operacao_nao_permitida", ("apagar-tudo", "dev", {}, {VARIAVEL: "x"})),
            (
                "ambiente_divergente",
                ("assinar-desafio", "prod", {"desafio": "d" * 20}, {VARIAVEL: "x"}),
            ),
            (
                "credencial_ausente",
                ("assinar-desafio", "dev", {"desafio": "d" * 20}, {}),
            ),
            (
                "parametro_nao_permitido",
                (
                    "assinar-desafio",
                    "dev",
                    {"desafio": "d" * 20, "comando": "env"},
                    {VARIAVEL: SEGREDO_SINTETICO},
                ),
            ),
            (
                "parametro_invalido",
                (
                    "assinar-desafio",
                    "dev",
                    {"desafio": SEGREDO_SINTETICO},
                    {VARIAVEL: SEGREDO_SINTETICO},
                ),
            ),
        ]
        for codigo, (nome, ambiente, parametros, environ) in casos:
            with self.subTest(codigo=codigo):
                with self.assertRaises(ErroExecutor) as contexto:
                    executar(nome, registro, ambiente, parametros, environ=environ)
                self.assertEqual(contexto.exception.codigo, codigo)
                self.assertNotIn(SEGREDO_SINTETICO, str(contexto.exception))

    def test_registro_invalido_falha_fechado(self):
        invalidos = [
            _operacao(conta_servico="samuel-pessoal"),
            _operacao(conta_servico="svc-vtx-core-prod-executor"),
            _operacao(conta_servico="svc-outro-projeto-dev-executor"),
            _operacao(escopo=["admin:tudo"]),
            _operacao(escopo=["desafio:assinar", "presenca:verificar"]),
            _operacao(nome="executar-shell", escopo=["shell:executar"]),
            _operacao(revisao_ate="2026-01-01"),
            _operacao(ambiente="prod"),
            _operacao(variavel="PATH"),
            {**_operacao(), "valor": SEGREDO_SINTETICO},
            {**_operacao(), "comando": "env"},
        ]
        for operacao in invalidos:
            with self.subTest(operacao=operacao.get("nome")):
                with self.assertRaises(ErroExecutor):
                    _registro([operacao])
        with self.assertRaises(ErroExecutor):
            _registro([_operacao(), _operacao()])

    def test_prod_com_aprovacao_registrada_e_aceito(self):
        registro = _registro(
            [_operacao(ambiente="prod", aprovacao="A2-exemplo-registrada", conta_servico="svc-vtx-core-prod-executor")]
        )
        self.assertEqual(registro["assinar-desafio"].ambiente, "prod")

    def test_registro_de_referencia_do_repositorio_e_valido(self):
        registro = carregar_registro(
            RAIZ / "scripts/executor_seguro_registro.json", hoje=HOJE
        )
        self.assertEqual(
            set(registro), {"verificar-presenca", "assinar-desafio"}
        )
        for operacao in registro.values():
            self.assertIn("nenhuma conta", operacao.origem)
            self.assertTrue(operacao.conta_servico.startswith("svc-"))

    def test_cli_nao_imprime_valor_e_nega_sem_ambiente(self):
        # A CLI lê o registro de referência do repositório.
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            codigo = main(
                [
                    "verificar-presenca",
                    "--ambiente",
                    "dev",
                ],
                environ={"VTX_EXECUTOR_SMOKE_TOKEN": SEGREDO_SINTETICO},
            )
        self.assertEqual(codigo, 0)
        self.assertNotIn(SEGREDO_SINTETICO, saida.getvalue())
        self.assertEqual(json.loads(saida.getvalue())["resultado"], "sucesso")

        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            codigo = main(
                ["verificar-presenca"],
                environ={"VTX_EXECUTOR_SMOKE_TOKEN": SEGREDO_SINTETICO},
            )
        self.assertEqual(codigo, 2)
        self.assertNotIn(SEGREDO_SINTETICO, erro.getvalue())
        self.assertEqual(
            json.loads(erro.getvalue())["codigo"], "ambiente_divergente"
        )

    def test_cli_subprocesso_saida_sanitizada(self):
        processo = subprocess.run(
            [
                sys.executable,
                str(RAIZ / "scripts/executor_seguro.py"),
                "assinar-desafio",
                "--ambiente",
                "dev",
                "--desafio",
                "desafio-sintetico-0123456789",
            ],
            capture_output=True,
            text=True,
            check=False,
            env={**os.environ, "VTX_EXECUTOR_SMOKE_TOKEN": SEGREDO_SINTETICO},
        )
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertNotIn(SEGREDO_SINTETICO, processo.stdout + processo.stderr)
        self.assertEqual(json.loads(processo.stdout)["resultado"], "sucesso")

    def test_cli_nao_aceita_registro_arbitrario(self):
        # Quem invoca não pode trocar a allowlist versionada por um
        # registro próprio apontando para outra variável do executor.
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as contexto:
                main(
                    ["verificar-presenca", "--registro", "/tmp/x.json"],
                    environ={"VTX_EXECUTOR_SMOKE_TOKEN": SEGREDO_SINTETICO},
                )
        self.assertEqual(contexto.exception.code, 2)

    def test_sanitizar_remove_valor_e_padrao_de_credencial(self):
        texto = f"falha com {SEGREDO_SINTETICO} no meio"
        self.assertNotIn(SEGREDO_SINTETICO, sanitizar(texto, SEGREDO_SINTETICO))
        padrao = "ghp_" + "A" * 24
        self.assertNotIn(padrao, sanitizar(f"token {padrao} vazou"))


if __name__ == "__main__":
    unittest.main()
