"""VTX-261: template de estimativa e escopo técnico e proposta simulada."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE = RAIZ / "templates/proposta-tecnica.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-261-proposta-simulada-2026-12-15.md"

SECOES = (
    "## Fronteira deste documento",
    "## 1. Identificação",
    "## 2. Problema e objetivo",
    "## 3. Escopo",
    "## 4. Fora de escopo",
    "## 5. Premissas e dependências",
    "## 6. Abordagem e marcos",
    "## 7. Estimativa em horas",
    "## 8. Prazo",
    "## 9. Mudança de escopo",
    "## 10. Aceite por marco",
    "## 11. Checklist antes de enviar",
    "## 12. Registro de revisão",
)


def _numero(texto: str) -> float:
    return float(texto.strip().strip("*").replace(",", "."))


def _linhas_estimativa(texto: str) -> list[list[str]]:
    linhas = []
    for linha in texto.splitlines():
        if re.match(r"\| \d+ \|", linha):
            linhas.append([celula.strip() for celula in linha.strip("|").split("|")])
    return linhas


class TestTemplatePropostaTecnica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = TEMPLATE.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")

    def test_secoes_obrigatorias_na_ordem(self):
        posicoes = [self.template.index(secao) for secao in SECOES]
        self.assertEqual(posicoes, sorted(posicoes))

    def test_fronteira_tecnica_sem_valor_monetario(self):
        self.assertIn("escopo, fora de escopo, prazo, premissas e estimativa em horas", self.template)
        self.assertIn("Preço, condições comerciais, contrato e negociação ficam fora", self.template)
        for texto in (self.template, self.evidencia):
            self.assertNotRegex(texto, r"R\$\s*\d")
            self.assertNotRegex(texto.lower(), r"\bpreço de\b|\bvalor total\b")

    def test_metodo_interno_referenciado_e_horas_separadas(self):
        self.assertIn("../knowledge/gestao/estimativas.md", self.template)
        self.assertTrue((RAIZ / "knowledge/gestao/estimativas.md").is_file())
        self.assertIn("Horas do Samuel (à parte)", self.template)
        self.assertIn("nunca um ponto só", self.template)

    def test_template_tem_campos_e_checklist(self):
        self.assertGreaterEqual(self.template.count("{{"), 10)
        checklist = self.template.split("## 11. Checklist antes de enviar", 1)[1]
        self.assertGreaterEqual(checklist.count("- [ ]"), 6)

    def test_simulacao_preenchida_sem_campos_restantes(self):
        proposta = self.evidencia.split("## Proposta simulada preenchida", 1)[1]
        self.assertNotIn("{{", proposta)
        for trecho in ("### 3. Escopo", "### 4. Fora de escopo", "### 5. Premissas",
                       "### 7. Estimativa em horas", "### 8. Prazo"):
            self.assertIn(trecho, proposta)

    def test_simulacao_somas_e_pert_conferem(self):
        secao = self.evidencia.split("### 7. Estimativa em horas", 1)[1].split("### 8.", 1)[0]
        linhas = _linhas_estimativa(secao)
        self.assertGreaterEqual(len(linhas), 4)
        somas = [0.0, 0.0, 0.0, 0.0]
        for celulas in linhas:
            otimista, provavel, pessimista, pert = (_numero(c) for c in celulas[2:6])
            self.assertLessEqual(otimista, provavel)
            self.assertLessEqual(provavel, pessimista)
            self.assertAlmostEqual(pert, round((otimista + 4 * provavel + pessimista) / 6, 1), places=1)
            for indice, valor in enumerate((otimista, provavel, pessimista, pert)):
                somas[indice] += valor
        total = next(linha for linha in self.evidencia.splitlines() if "Total de horas de execução" in linha)
        celulas_total = [c.strip() for c in total.strip("|").split("|")]
        for indice, soma in enumerate(somas):
            self.assertAlmostEqual(_numero(celulas_total[2 + indice]), round(soma, 1), places=1)
        self.assertIn(f"{int(somas[1])} a {int(somas[2])} horas de execução", self.evidencia)

    def test_revisao_do_samuel_pendente_nomeada(self):
        self.assertIn("revisão do Samuel", self.evidencia)
        self.assertIn("segue pendente e nomeada", self.evidencia)
        self.assertIn("parcial nomeada", self.evidencia)


if __name__ == "__main__":
    unittest.main()
