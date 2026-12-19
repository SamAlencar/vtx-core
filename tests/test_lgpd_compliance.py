"""VTX-031: guia técnico de LGPD e checklist aplicado ao PRD do med-hub."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from verificar_links import verificar

DOC = RAIZ / "knowledge/seguranca/lgpd-compliance.md"
INDEX = RAIZ / "knowledge/INDEX.md"
PRD = RAIZ / "projects/med-hub/docs/produto/PRD.md"


def _texto() -> str:
    return DOC.read_text(encoding="utf-8")


class TestLgpdCompliance(unittest.TestCase):
    def test_documento_e_indice(self):
        self.assertTrue(DOC.is_file())
        self.assertRegex(
            INDEX.read_text(encoding="utf-8"),
            r"\| 65 \| \[LGPD e compliance técnico\]\(seguranca/lgpd-compliance.md\) \| Segurança \|",
        )

    def test_formato_padrao(self):
        texto = _texto()
        for secao in ("## 1. Conceitos", "## 2. Metodologia", "## 3. Exemplo", "## 4. Checklist", "## 5. Fontes"):
            self.assertIn(secao, texto)

    def test_temas_do_pedido(self):
        lower = _texto().lower()
        for trecho in (
            "não é parecer jurídico",
            "a2",
            "controlador",
            "operador",
            "encarregado",
            "dado pessoal sensível",
            "art. 7º",
            "art. 11",
            "art. 18",
            "art. 19",
            "art. 16",
            "art. 46",
            "art. 48",
            "art. 33",
            "resolução cd/anpd nº 15/2024",
            "resolução cd/anpd nº 19/2024",
            "três dias úteis",
            "cinco anos",
            "rls",
            "cpf",
            "vtx-150",
            "privacy by design",
        ):
            self.assertTrue(trecho in lower, trecho)

    def test_fontes_oficiais(self):
        texto = _texto()
        self.assertIn("https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm", texto)
        self.assertIn("https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2014/lei/l12965.htm", texto)
        self.assertRegex(texto, r"https://www\.gov\.br/anpd/")

    @unittest.skipUnless(
        PRD.is_file(),
        "PRD migrado em 2026-12-19 (VTX-187) para o repositório privado "
        "SamAlencar/4medco-med-hub; conteúdo conferido lá e no manifesto",
    )
    def test_med_hub_base_legal_por_dado(self):
        texto = _texto()
        self.assertIn("SamAlencar/4medco-med-hub", texto)
        secao = texto.split("## 3. Exemplo", 1)[1].split("## 4.", 1)[0]
        self.assertIn("Base legal", secao)
        # Uma linha por dado da tabela §8 do PRD (primeira coluna, sem negrito).
        prd = PRD.read_text(encoding="utf-8").split("## 8.", 1)[1].split("## 9.", 1)[0]
        dados = [
            re.sub(r"\*", "", linha.split("|")[1]).strip()
            for linha in prd.splitlines()
            if linha.startswith("|") and not linha.startswith("| Dado |") and not linha.startswith("|---")
        ]
        self.assertGreaterEqual(len(dados), 9)
        for dado in dados:
            self.assertIn(dado.split(" (")[0], secao, dado)

    def test_links_relativos(self):
        erros = [e for e in verificar(str(RAIZ)) if "lgpd-compliance.md" in e]
        self.assertEqual(erros, [])


if __name__ == "__main__":
    unittest.main()
