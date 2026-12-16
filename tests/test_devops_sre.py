"""VTX-231: rollback do devops-sre.md alinhado ao padrão Cloudflare Pages.

Trava o aceite da tarefa: o documento não apresenta a Vercel como caminho
padrão de rollback/hospedagem; o padrão Cloudflare (Pages/Workers, plano
Free com uso comercial permitido) e a ressalva do Vercel Hobby ficam
explícitos; links relativos e o INDEX continuam válidos.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/operacao/devops-sre.md"
INDEX = RAIZ / "knowledge/INDEX.md"


class TestDevopsSreRollbackCloudflare(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.lower = cls.texto.lower()

    def test_padrao_cloudflare_explicito(self) -> None:
        self.assertIn("hospedagem padrão: **cloudflare**", self.lower)
        self.assertIn("plano free, uso comercial permitido", self.lower)
        # Ambientes de homologação/produção no padrão Cloudflare.
        self.assertIn("cloudflare *preview*", self.lower)
        self.assertIn("cloudflare *production*", self.lower)

    def test_rollback_e_na_cloudflare(self) -> None:
        self.assertIn("rollback na cloudflare para o deploy anterior", self.lower)
        # Fontes de rollback apontam para a Cloudflare (Pages e Workers).
        self.assertIn("developers.cloudflare.com/pages/configuration/rollbacks", self.lower)
        self.assertIn("developers.cloudflare.com/workers/configuration/versions-and-deployments/rollbacks", self.lower)

    def test_vercel_nao_e_o_padrao_e_tem_ressalva(self) -> None:
        # Vercel só com Pro aprovado (A2); Hobby é uso pessoal não comercial.
        self.assertIn("**vercel** só com plano pro aprovado (a2)", self.lower)
        self.assertIn("hobby é para uso pessoal não comercial", self.lower)
        # Nenhum trecho apresenta rollback/deploy padrão na Vercel.
        self.assertNotRegex(self.lower, r"rollback (na|no|pela|via) vercel")
        self.assertNotRegex(self.lower, r"hospedagem padrão: \*\*vercel\*\*")

    def test_links_relativos_resolvem(self) -> None:
        alvos = re.findall(r"\]\(([^)]+)\)", self.texto)
        relativos = [a for a in alvos if not a.startswith(("http://", "https://", "#"))]
        self.assertTrue(relativos, "documento sem links relativos")
        for alvo in relativos:
            caminho = (DOC.parent / alvo.split("#")[0]).resolve()
            self.assertTrue(caminho.is_file(), f"link relativo quebrado: {alvo}")

    def test_index_aponta_para_o_documento(self) -> None:
        index = INDEX.read_text(encoding="utf-8")
        self.assertIn("operacao/devops-sre.md", index)


if __name__ == "__main__":
    unittest.main()
