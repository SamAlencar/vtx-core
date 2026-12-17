"""Contrato de rastreabilidade complementar da VTX-248."""
import json
import unittest
from pathlib import Path

from scripts.arsenal.medir_uso import validar_registro_acesso

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "registro/frequencia-acesso/2026-12.jsonl"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-248-previsao-roadmap-2026-12-15.md"
DIARIO = RAIZ / "backlog/2026-12-17.yaml"


class TestVTX248Rastreabilidade(unittest.TestCase):
    def test_frequencia_declarada_e_valida_e_unica(self):
        itens = [
            json.loads(linha)
            for linha in REGISTRO.read_text(encoding="utf-8").splitlines()
            if linha.strip()
        ]
        ids = [item["id"] for item in itens]
        self.assertEqual(len(ids), len(set(ids)))
        encontrados = [item for item in itens if item.get("tarefa") == "VTX-248"]
        self.assertEqual(
            {item["papel"] for item in encontrados}, {"produtor", "revisor"}
        )
        for registro in encontrados:
            self.assertEqual(validar_registro_acesso(registro), [])
            self.assertEqual(registro["origem"], "declarado")
            self.assertEqual(registro["data"], "2026-12-17")
            self.assertEqual(registro["pr"], 662)
        produtor = next(
            item for item in encontrados if item["papel"] == "produtor"
        )
        self.assertIn(
            "scripts/arsenal/medir_uso.py",
            {arquivo["caminho"] for arquivo in produtor["arquivos"]},
        )

    def test_evidencia_contem_declaracao_de_reuso_e_limite_historico(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("### Declaração de reuso", texto)
        self.assertIn("não reconstrói", texto)
        self.assertIn("os acessos históricos da implementação", texto)
        self.assertIn("scripts/gerar_roadmap.py", texto)
        self.assertIn("Fora dos pilotos (F11/F13)", texto)

    def test_diario_reconcilia_sem_reabrir_tarefa(self):
        texto = DIARIO.read_text(encoding="utf-8")
        self.assertIn("id: VTX-248", texto)
        self.assertIn('status: "concluído"', texto)
        self.assertIn("não reabre nem", texto)
