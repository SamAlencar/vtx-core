"""VTX-154: contrato do endurecimento da URL assinada e do adaptador.

A persistência real depende do projeto Supabase Free de desenvolvimento
ainda não identificado por Samuel; este contrato trava o código
fail-closed, a documentação e a reconciliação sem alegar persistência
real nem emissão de URL fora do projeto autorizado.
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORQUESTRACAO = ROOT / "templates/api/src/armazenamento/url-assinada.ts"
ADAPTADOR = ROOT / "templates/api/src/armazenamento/supabase-adapter.ts"
TESTE_URL = ROOT / "templates/api/tests/url-assinada-vtx154.test.ts"
TESTE_ADAPTADOR = ROOT / "templates/api/tests/supabase-adapter-vtx154.test.ts"
DOC = ROOT / "docs/operacao/armazenamento-arquivos-grandes.md"
EVIDENCIA = (
    ROOT / "docs/evidencias/vtx-154-endurecimento-url-assinada-2026-12-17.md"
)


class TestUrlAssinadaVTX154(unittest.TestCase):
    def test_modulos_fail_closed(self):
        for caminho in (ORQUESTRACAO, ADAPTADOR):
            fonte = caminho.read_text(encoding="utf-8")
            for trecho in (
                "uma única",
                "instanteSegundos",
                "50_000_000",
            ):
                self.assertIn(trecho, fonte)
            # Sem cliente criado, ambiente lido ou agendamento embutido.
            for proibido in ("createClient", "process.env", "setInterval"):
                self.assertNotIn(proibido, fonte)
        adaptador = ADAPTADOR.read_text(encoding="utf-8")
        self.assertIn("opções do adaptador inválidas", adaptador)
        self.assertIn("lerEnvelope", adaptador)

    def test_testes_sinteticos_cobrem_as_variantes(self):
        fonte_url = TESTE_URL.read_text(encoding="utf-8")
        for trecho in (
            "getter que troca valor entre validação e uso",
            "fora do formato HTTPS completo",
            "relógio malformado não desliga",
            "content-type com CR/LF",
            "não cunha download de outro projeto",
        ):
            self.assertIn(trecho, fonte_url)
        fonte_adaptador = TESTE_ADAPTADOR.read_text(encoding="utf-8")
        for trecho in (
            "não autoriza upload de viewer",
            "não devolve objeto de outro projeto",
            "bucket fora do padrão",
            "relógio malformado falha fechado",
        ):
            self.assertIn(trecho, fonte_adaptador)

    def test_documentacao_e_evidencia_nomeiam_o_restante(self):
        texto = DOC.read_text(encoding="utf-8")
        self.assertIn("url assinada", texto.lower())
        self.assertIn("1.11.3", texto)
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
        self.assertIn("url-assinada.ts", bloco)
        diario = (ROOT / "backlog/2026-12-17.yaml").read_text(
            encoding="utf-8"
        )
        self.assertEqual(diario.count("- id: VTX-154"), 1)


if __name__ == "__main__":
    unittest.main()
