"""VTX-029: guia de gestão de projetos, riscos e comunicação com cliente."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from verificar_links import verificar

DOC = RAIZ / "knowledge/gestao/gestao-de-projetos.md"
INDEX = RAIZ / "knowledge/INDEX.md"


def _texto() -> str:
    return DOC.read_text(encoding="utf-8")


class TestGestaoProjetos(unittest.TestCase):
    def test_documento_e_indice(self):
        self.assertTrue(DOC.is_file())
        self.assertRegex(
            INDEX.read_text(encoding="utf-8"),
            r"\| 66 \| \[Gestão de projetos, riscos e comunicação com cliente\]"
            r"\(gestao/gestao-de-projetos.md\) \| Gestão \|",
        )

    def test_formato_padrao(self):
        texto = _texto()
        for secao in ("## 1. Conceitos", "## 2. Metodologia", "## 3. Exemplo", "## 4. Checklist", "## 5. Fontes"):
            self.assertIn(secao, texto)

    def test_temas(self):
        lower = _texto().lower()
        for trecho in (
            "plano de base",
            "status semanal",
            "registro de riscos",
            "probabilidade",
            "impacto",
            "pedido de mudança",
            "a2",
            "samuel envia",
            "rascunho",
        ):
            self.assertIn(trecho, lower)

    def test_fora_de_escopo_comercial(self):
        # Preço, contrato e NFS-e são de outros agentes: aparecem só na frase de fronteira.
        lower = _texto().lower()
        self.assertIn("fora do vtx-core", lower)
        self.assertLessEqual(lower.count("preço"), 1)
        self.assertLessEqual(lower.count("nfs-e"), 1)
        # contrato e cobrança: só na fronteira e no item do checklist (seção 4).
        self.assertLessEqual(lower.count("contrato"), 2)
        self.assertLessEqual(lower.count("cobrança"), 2)

    def test_exemplo_med_hub(self):
        texto = _texto()
        secao = texto.split("## 3. Exemplo", 1)[1].split("## 4.", 1)[0]
        self.assertIn("projects/med-hub/docs/plano.md", secao)
        self.assertIn("VTX-197", secao)

    def test_fontes_conferidas(self):
        fontes = _texto().split("## 5. Fontes", 1)[1]
        self.assertIn("Conferidas em 05/12/2026", fontes)
        self.assertGreaterEqual(len(re.findall(r"https://\S+", fontes)), 4)

    def test_links_relativos(self):
        erros = [e for e in verificar(str(RAIZ)) if "gestao-de-projetos.md" in e]
        self.assertEqual(erros, [])


if __name__ == "__main__":
    unittest.main()
