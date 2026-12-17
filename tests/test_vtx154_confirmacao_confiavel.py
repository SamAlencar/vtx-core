"""VTX-154: contrato do endurecimento da confirmação confiável.

A persistência real depende do projeto Supabase Free de desenvolvimento
ainda não identificado por Samuel; este contrato trava o código
fail-closed, a documentação e a reconciliação sem alegar persistência
real nem envio de chave a qualquer origem.
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULO = ROOT / "templates/api/src/armazenamento/confirmacao-confiavel.ts"
TESTE_TS = ROOT / "templates/api/tests/confirmacao-confiavel-vtx154.test.ts"
DOC = ROOT / "docs/operacao/armazenamento-arquivos-grandes.md"
RUNBOOK = ROOT / "templates/api/docs/runbook.md"
EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-154-endurecimento-confirmacao-2026-12-17.md"
)


class TestConfirmacaoConfiavelVTX154(unittest.TestCase):
    def test_modulo_fail_closed(self):
        fonte = MODULO.read_text(encoding="utf-8")
        for trecho in (
            "TAMANHO_MAXIMO_OBJETO_BYTES = 50_000_000",
            "origemSupabase",
            "loopback",
            'redirect: "error"',
            "getReader",
            "instanceof ArrayBuffer",
            "content-type inválido",
            "resposta inválida da confirmação de upload",
            "lido uma única vez",
            "service_role",
        ):
            self.assertIn(trecho, fonte)
        # Sem cliente criado, ambiente lido ou agendamento embutido.
        for proibido in ("createClient", "process.env", "setInterval"):
            self.assertNotIn(proibido, fonte)

    def test_testes_sinteticos_cobrem_as_variantes(self):
        fonte = TESTE_TS.read_text(encoding="utf-8")
        for trecho in (
            "não envia a chave service_role",
            "getter que troca valor",
            "acima do teto do bucket",
            "fora do contrato de uma linha",
            "normalizado sem ecoar",
            "variantes da resposta injetada",
        ):
            self.assertIn(trecho, fonte)

    def test_documentacao_e_evidencia_nomeiam_o_restante(self):
        for caminho in (DOC, RUNBOOK):
            texto = caminho.read_text(encoding="utf-8")
            self.assertIn("confirmação confiável", texto.lower())
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("parcial nomeada", evidencia)
        self.assertIn("Samuel", evidencia)
        self.assertIn("Declaração de reuso", evidencia)

    def test_backlog_mantem_parcial_sem_fechamento(self):
        mestre = (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")
        inicio = mestre.index("- id: VTX-154")
        fim = mestre.index("- id: VTX-155", inicio)
        bloco = mestre[inicio:fim]
        self.assertIn("status: em andamento", bloco)
        self.assertIn("confirmacao-confiavel.ts", bloco)
        diario = (ROOT / "backlog/2026-12-17.yaml").read_text(
            encoding="utf-8"
        )
        self.assertEqual(diario.count("- id: VTX-154"), 1)


if __name__ == "__main__":
    unittest.main()
