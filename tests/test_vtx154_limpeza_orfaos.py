"""VTX-154: contrato da limpeza física de órfãos (parcial nomeada).

A execução real no bucket depende do projeto Supabase Free de
desenvolvimento ainda não identificado por Samuel; este contrato trava o
código fail-closed, a documentação e a reconciliação sem alegar
persistência real.
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULO = ROOT / "templates/api/src/armazenamento/limpeza-orfaos.ts"
TESTE_TS = ROOT / "templates/api/tests/limpeza-orfaos-vtx154.test.ts"
DOC = ROOT / "docs/operacao/armazenamento-arquivos-grandes.md"
RUNBOOK = ROOT / "templates/api/docs/runbook.md"
EVIDENCIA = (
    ROOT / "docs/evidencias/vtx-154-limpeza-orfaos-2026-12-17.md"
)
EVIDENCIA_ENDURECIMENTO = (
    ROOT
    / "docs/evidencias/vtx-154-endurecimento-limpeza-orfaos-2026-12-17.md"
)


class TestLimpezaOrfaosVTX154(unittest.TestCase):
    def test_modulo_fail_closed(self):
        fonte = MODULO.read_text(encoding="utf-8")
        for trecho in (
            "RETENCAO_MINIMA_ORFAO_MS = (7_200 + 900) * 1_000",
            "RETENCAO_PADRAO_ORFAO_MS = 24 * 60 * 60 * 1_000",
            "LIMITE_MAXIMO_LIMPEZA_ORFAOS = 1_000",
            "metadado_logico_presente",
            "reserva_pendente_valida",
            "reserva_confirmada",
            "chave_fora_do_padrao",
            "retencao_nao_vencida",
            "limite_do_lote",
            "confirmação explícita",
            "service_role",
            "TAMANHO_MAXIMO_OBJETO_BYTES = 50_000_000",
            "toLowerCase()",
            "Leitura única",
        ):
            self.assertIn(trecho, fonte)
        # Sem cliente criado, ambiente lido ou agendamento embutido.
        for proibido in ("createClient", "process.env", "setInterval"):
            self.assertNotIn(proibido, fonte)

    def test_testes_sinteticos_cobrem_plano_e_execucao(self):
        fonte = TESTE_TS.read_text(encoding="utf-8")
        for trecho in (
            "planejarLimpezaOrfaos",
            "executarLimpezaOrfaos",
            "dry-run",
            "idempotente",
            "snapshot malformado",
            "outra caixa",
            "getter que troca",
            "mutação do array",
            "iterador divergente do length",
        ):
            self.assertIn(trecho, fonte)

    def test_documentacao_e_evidencia_nomeiam_o_restante(self):
        for caminho in (DOC, RUNBOOK, EVIDENCIA):
            texto = caminho.read_text(encoding="utf-8")
            self.assertIn("limpeza", texto.lower())
            self.assertIn("órfão", texto.lower())
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("parcial nomeada", evidencia)
        self.assertIn("Samuel", evidencia)
        self.assertIn("Declaração de reuso", evidencia)
        endurecimento = EVIDENCIA_ENDURECIMENTO.read_text(encoding="utf-8")
        self.assertIn("parcial nomeada", endurecimento)
        self.assertIn("Samuel", endurecimento)
        self.assertIn("Declaração de reuso", endurecimento)

    def test_backlog_mantem_parcial_sem_fechamento(self):
        mestre = (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")
        inicio = mestre.index("- id: VTX-154")
        fim = mestre.index("- id: VTX-155", inicio)
        bloco = mestre[inicio:fim]
        self.assertIn("status: em andamento", bloco)
        self.assertIn("limpeza-orfaos.ts", bloco)
        diario = (ROOT / "backlog/2026-12-17.yaml").read_text(
            encoding="utf-8"
        )
        self.assertEqual(diario.count("- id: VTX-154"), 1)
        self.assertIn('status: "em andamento"', diario)


if __name__ == "__main__":
    unittest.main()
