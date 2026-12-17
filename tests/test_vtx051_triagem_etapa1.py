"""Contrato da etapa 1 de concepção do piloto plataforma-projetos (VTX-051)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.formulario_concepcao_ui import (
    TIPOS_TRIAGEM,
    config_da_etapa,
    gerar_html,
    validar_descoberta,
)

ROOT = Path(__file__).resolve().parents[1]
PASTA = ROOT / "docs/concepcao-ui/plataforma-projetos"
CONFIG = PASTA / "descoberta-etapas.json"
EXEMPLO = PASTA / "exemplo-sintetico-etapa1.md"


class TestVTX051TriagemEtapa1(unittest.TestCase):
    def setUp(self):
        self.descoberta = json.loads(CONFIG.read_text(encoding="utf-8"))

    def test_configuracao_especifica_valida_e_triagem_curta(self):
        validar_descoberta(self.descoberta)
        etapa = self.descoberta["etapas"][0]
        perguntas = [
            pergunta
            for secao in etapa["secoes"]
            for pergunta in secao["perguntas"]
        ]
        self.assertEqual(len(perguntas), 6)
        self.assertTrue({p["tipo"] for p in perguntas} <= TIPOS_TRIAGEM)
        self.assertTrue(all(p["obrigatoria"] for p in perguntas))
        self.assertTrue(all(p["objetivo"] and p["conceito_ux"] for p in perguntas))
        self.assertIn("Samuel", etapa["criterio_saida"])

    def test_gerador_oficial_renderiza_etapa_sem_respostas_predefinidas(self):
        html = gerar_html(config_da_etapa(self.descoberta, "triagem"))
        for trecho in (
            "plataforma-projetos",
            "identidade visual aprovada",
            "smartphone ou tablet",
            "muitos modelos",
            "ferramentas próprias",
            "produtos ou telas",
            "usuário mais frequente",
            "Baixar respostas (JSON)",
            "Baixar respostas (Markdown)",
        ):
            self.assertIn(trecho, html)
        self.assertNotIn('checked="checked"', html)

    def test_cli_do_repositorio_gera_html_em_diretorio_temporario(self):
        with tempfile.TemporaryDirectory() as temporario:
            saida = Path(temporario) / "etapa-1-triagem.html"
            processo = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/formulario_concepcao_ui.py"),
                    str(CONFIG),
                    "--etapa",
                    "triagem",
                    "--saida",
                    str(saida),
                ],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(processo.returncode, 0, processo.stderr)
            self.assertTrue(saida.is_file())
            conteudo = saida.read_text(encoding="utf-8")
            self.assertIn("plataforma-projetos", conteudo)
            self.assertIn("Baixar respostas (JSON)", conteudo)

    def test_exemplo_sintetico_fica_separado_e_nao_e_resposta_do_cliente(self):
        texto = EXEMPLO.read_text(encoding="utf-8")
        self.assertIn("NÃO É RESPOSTA DE SAMUEL", texto)
        self.assertIn("fictício", texto)
        self.assertIn("Não copiar", texto)
        self.assertNotIn("respostas reais", texto.lower())


if __name__ == "__main__":
    unittest.main()
