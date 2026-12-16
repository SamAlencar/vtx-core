"""Gate de licenças VTX-273: allowlist permissiva, exceção A2 e NOTICE."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from validar_licencas_supply_chain import expressao_permitida, gerar_notice, validar

PERMITIDAS = {"MIT", "Apache-2.0", "BSD-3-Clause", "CC0-1.0"}


class TestExpressaoSpdx(unittest.TestCase):
    def test_permissiva_e_composta(self):
        self.assertTrue(expressao_permitida("MIT", PERMITIDAS))
        self.assertTrue(expressao_permitida("Apache-2.0 AND MIT", PERMITIDAS))
        self.assertTrue(expressao_permitida("(MIT OR CC0-1.0)", PERMITIDAS))

    def test_copyleft_desconhecida_e_ausente_bloqueiam(self):
        self.assertFalse(expressao_permitida("GPL-3.0-only", PERMITIDAS))
        self.assertFalse(
            expressao_permitida("Apache-2.0 AND LGPL-3.0-or-later", PERMITIDAS)
        )
        self.assertFalse(expressao_permitida("LicenseRef-Proprietaria", PERMITIDAS))
        self.assertFalse(expressao_permitida("", PERMITIDAS))


class TestGateNoRepositorio(unittest.TestCase):
    def test_inventario_atual_passa_e_notice_confere(self):
        pacotes, erros, politica = validar(RAIZ)
        self.assertEqual(erros, [])
        self.assertGreater(len(pacotes), 1000)
        self.assertEqual(politica["decisao"], "A2-2026-004")
        self.assertEqual(
            (RAIZ / "NOTICE").read_text(encoding="utf-8"), gerar_notice(pacotes)
        )

    def test_excecoes_sao_nominais_e_com_decisao(self):
        politica = json.loads(
            (RAIZ / "knowledge/seguranca/politica-licencas.json").read_text(
                encoding="utf-8"
            )
        )
        for excecao in politica["excecoes_a2"]:
            self.assertEqual(excecao["decisao"], "A2-2026-004")
            self.assertTrue(excecao["nome"])
            self.assertTrue(excecao["revisao"])


class TestPacoteNovoBloqueia(unittest.TestCase):
    def test_npm_gpl_sem_excecao_falha(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "knowledge/seguranca").mkdir(parents=True)
            (raiz / "knowledge/seguranca/politica-licencas.json").write_text(
                json.dumps(
                    {
                        "decisao": "A2-2026-004",
                        "licencas_permitidas_spdx": ["MIT"],
                        "excecoes_a2": [],
                    }
                ),
                encoding="utf-8",
            )
            (raiz / "knowledge/seguranca/licencas-python.json").write_text(
                json.dumps({"pacotes": []}), encoding="utf-8"
            )
            (raiz / "uv.lock").write_text(
                '[[package]]\nname = "vtx-core"\nversion = "0.1.0"\n',
                encoding="utf-8",
            )
            (raiz / "package-lock.json").write_text(
                json.dumps(
                    {
                        "packages": {
                            "": {"dependencies": {"novo": "1.0.0"}},
                            "node_modules/novo": {
                                "version": "1.0.0",
                                "license": "GPL-3.0-only",
                            },
                        }
                    }
                ),
                encoding="utf-8",
            )
            _, erros, _ = validar(raiz)
            self.assertTrue(any("novo" in e and "GPL-3.0-only" in e for e in erros))


if __name__ == "__main__":
    unittest.main()
