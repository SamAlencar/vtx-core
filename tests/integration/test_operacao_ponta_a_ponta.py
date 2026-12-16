"""VTX-295: integração ponta a ponta da operação reproduzível.

Cenário limpo em CI (descoberto pelo ``unittest discover -s tests`` oficial)
e falhas injetadas com diagnóstico esperado por etapa. Não duplica os
testes unitários de cada script nem os artefatos dos golden paths: compõe
bootstrap, contexto, execução, verificações, revisão e preparação de merge.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    from integration.harness import (
        ETAPAS,
        FalhaEtapa,
        executar_cenario,
        preparar_merge,
    )
except ModuleNotFoundError:  # execução a partir da raiz do repositório
    from tests.integration.harness import (
        ETAPAS,
        FalhaEtapa,
        executar_cenario,
        preparar_merge,
    )

RAIZ = Path(__file__).resolve().parents[2]


class TestCenarioLimpo(unittest.TestCase):
    def test_cenario_limpo_reproduzivel_com_evidencia_por_etapa(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "demo-e2e"
            evidencias = executar_cenario(destino, RAIZ)
            self.assertEqual([etapa.nome for etapa in evidencias], list(ETAPAS))
            for etapa in evidencias:
                with self.subTest(etapa=etapa.nome):
                    self.assertIn(etapa.status, ("passou", "parcial"))
                    self.assertTrue(etapa.evidencia.strip())
            # Só a verificação de ruff pode ficar parcial (não medido) quando
            # o binário não existe no ambiente; em CI ele está instalado.
            parciais = [e.nome for e in evidencias if e.status == "parcial"]
            self.assertTrue(set(parciais) <= {"verificacoes"})
            self.assertTrue((destino / "src" / "saudacao.py").is_file())

    def test_ruff_exigido_sem_binario_falha_em_vez_de_parcial(self):
        # Em CI o documento promete ruff exigido: sem o binário, a etapa
        # verificacoes falha localizada, nunca passa como parcial verde.
        with tempfile.TemporaryDirectory() as tmp:
            modulo_harness = sys.modules[executar_cenario.__module__]
            with mock.patch.object(
                modulo_harness, "_localizar_ruff", return_value=None
            ):
                with self.assertRaises(FalhaEtapa) as contexto:
                    executar_cenario(
                        Path(tmp) / "demo-e2e", RAIZ, exigir_ruff=True
                    )
        self.assertEqual(contexto.exception.etapa, "verificacoes")
        self.assertIn("ruff exigido", contexto.exception.diagnostico)
        self.assertEqual(
            [e.nome for e in contexto.exception.evidencias],
            ["bootstrap", "contexto", "execucao"],
        )

    def test_descoberta_pelo_comando_oficial_e_documento(self):
        workflow = (RAIZ / ".github" / "workflows" / "testes.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("unittest discover -s tests", workflow)
        self.assertTrue((RAIZ / "tests" / "integration" / "__init__.py").is_file())
        documento = (
            RAIZ / "knowledge" / "engenharia" / "testes-ponta-a-ponta.md"
        ).read_text(encoding="utf-8")
        for etapa in ETAPAS:
            self.assertIn(etapa, documento)
        for limite in ("VTX-277", "VTX-279", "VTX-285"):
            self.assertIn(limite, documento)


class TestFalhasInjetadas(unittest.TestCase):
    def _falha(self, falha: str) -> FalhaEtapa:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FalhaEtapa) as contexto:
                executar_cenario(Path(tmp) / "demo-e2e", RAIZ, falha=falha)
        return contexto.exception

    def test_falha_bootstrap_destino_nao_vazio(self):
        erro = self._falha("bootstrap")
        self.assertEqual(erro.etapa, "bootstrap")
        self.assertIn("bootstrap_projeto.sh", erro.diagnostico)
        self.assertEqual(erro.evidencias, [])

    def test_falha_contexto_tarefa_inexistente(self):
        erro = self._falha("contexto")
        self.assertEqual(erro.etapa, "contexto")
        self.assertIn("VTX-999", erro.diagnostico)
        self.assertEqual([e.nome for e in erro.evidencias], ["bootstrap"])

    def test_falha_verificacao_teste_vermelho_no_projeto_gerado(self):
        erro = self._falha("verificacao")
        self.assertEqual(erro.etapa, "verificacoes")
        self.assertIn("falha injetada", erro.diagnostico)
        self.assertEqual(
            [e.nome for e in erro.evidencias],
            ["bootstrap", "contexto", "execucao"],
        )

    def test_falha_revisao_handoff_sem_dono(self):
        erro = self._falha("revisao")
        self.assertEqual(erro.etapa, "revisao")
        self.assertIn("dono", erro.diagnostico)
        self.assertEqual(
            [e.nome for e in erro.evidencias],
            ["bootstrap", "contexto", "execucao", "verificacoes"],
        )

    def test_falha_merge_veredito_em_outra_head(self):
        erro = self._falha("merge")
        self.assertEqual(erro.etapa, "preparacao_merge")
        self.assertIn("HEAD exata", erro.diagnostico)
        self.assertEqual(len(erro.evidencias), 5)

    def test_portao_de_merge_recusa_ci_vermelho_e_veredito_invalido(self):
        head = "a" * 40
        with self.assertRaisesRegex(FalhaEtapa, "CI não está verde"):
            preparar_merge(head, f"**Veredito: Aprovado** (HEAD `{head}`)",
                           ci_verde=False)
        with self.assertRaisesRegex(FalhaEtapa, "formato reconhecido"):
            preparar_merge(head, "aprovado, pode mesclar", ci_verde=True)
        with self.assertRaisesRegex(FalhaEtapa, "não aprovado"):
            preparar_merge(
                head,
                f"**Veredito: Mudanças necessárias** (HEAD `{head}`)",
                ci_verde=True,
            )


if __name__ == "__main__":
    unittest.main()
