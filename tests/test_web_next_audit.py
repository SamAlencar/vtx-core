"""VTX-208/VTX-201: os templates web-next e site não levam postcss vulnerável (GHSA-qx2v-qp2m-jg93).

O Next 15 fixa postcss@8.4.31; o override do npm faz o Next usar o postcss de topo.
Retirar o override quando o Next trouxer postcss >= 8.5.23 (ver docs/runbook.md).
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
WEB = RAIZ / "templates" / "web-next"
SITE = RAIZ / "templates" / "site"
MINIMO = (8, 5, 23)


def _versao(texto: str) -> tuple[int, ...]:
    return tuple(int(p) for p in texto.split("-")[0].split(".")[:3])


class TestWebNextAudit(unittest.TestCase):
    PASTA = WEB

    def setUp(self) -> None:
        self.pkg = json.loads((self.PASTA / "package.json").read_text(encoding="utf-8"))
        self.lock = json.loads((self.PASTA / "package-lock.json").read_text(encoding="utf-8"))

    def test_override_do_postcss_no_next(self) -> None:
        self.assertEqual(self.pkg.get("overrides", {}).get("next", {}).get("postcss"), "$postcss")

    def test_lock_sem_postcss_vulneravel(self) -> None:
        achados = {
            caminho: dados["version"]
            for caminho, dados in self.lock["packages"].items()
            if caminho.endswith("node_modules/postcss") and "version" in dados
        }
        self.assertIn("node_modules/postcss", achados)
        velhos = {c: v for c, v in achados.items() if _versao(v) < MINIMO}
        self.assertEqual(velhos, {}, f"postcss abaixo de {MINIMO} no lock")


class TestSiteAudit(TestWebNextAudit):
    """VTX-201: o template de site usa o mesmo override do postcss."""

    PASTA = SITE


if __name__ == "__main__":
    unittest.main()
