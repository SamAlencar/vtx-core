"""VTX-148: guia de orquestração de LLM coerente com o harness do template."""

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/engenharia/ia/orquestracao-llm.md"
INDEX = RAIZ / "knowledge/INDEX.md"
HARNESS = RAIZ / "templates/web-next/src/agentes/harness/executar.ts"


class TestOrquestracaoLlm(unittest.TestCase):
    def test_documento_e_indice(self):
        self.assertTrue(DOC.is_file())
        self.assertRegex(
            INDEX.read_text(encoding="utf-8"),
            r"\| 70 \| \[Orquestração de LLM: roteamento, streaming e fallback\]"
            r"\(engenharia/ia/orquestracao-llm\.md\) \| Engenharia \|",
        )

    def test_secoes_e_criterios(self):
        texto = DOC.read_text(encoding="utf-8")
        for secao in (
            "## 1. Conceitos",
            "## 2. Metodologia",
            "## 3. Exemplo",
            "## 4. Checklist",
            "## 5. Fontes",
        ):
            self.assertIn(secao, texto)
        for termo in ("Cascata", "Streaming", "Fallback", "429", "401", "jitter"):
            self.assertIn(termo, texto)
        self.assertIn("LanguageModel", texto.split("## 3. Exemplo", 1)[1])

    def test_coerente_com_o_harness(self):
        harness = HARNESS.read_text(encoding="utf-8")
        texto = DOC.read_text(encoding="utf-8")
        self.assertIn("maxRetries: 0", harness)
        self.assertIn("maxRetries: 0", texto)
        self.assertIn("TENTATIVAS_TRANSITORIAS = 3", harness)
        self.assertIn("até 3 tentativas", texto)
        self.assertIn("AGENT_TIMEOUT_MS", harness)
        self.assertIn("AGENT_TIMEOUT_MS", texto)
        # O fallback do harness não cobre saída fora do schema: a cascata é de quem chama.
        self.assertIn("validarSaida", harness)
        self.assertIn('new ErroAgente("ERRO_INTERNO"', harness)
        self.assertIn("não saída fora do schema", texto)
        self.assertNotIn("a falha sobe para o grande", texto)

    def test_fontes(self):
        fontes = DOC.read_text(encoding="utf-8").split("## 5. Fontes", 1)[1]
        for url in (
            "ai-sdk.dev",
            "arxiv.org/abs/2406.18665",
            "arxiv.org/abs/2305.05176",
        ):
            self.assertIn(url, fontes)


if __name__ == "__main__":
    unittest.main()
