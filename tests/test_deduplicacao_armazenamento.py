"""Testes da deduplicação SHA-256 isolada por projeto (VTX-154)."""
from __future__ import annotations

import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))

from vtx_ifc.armazenamento import IndiceDeduplicacaoProjeto


class TestIndiceDeduplicacaoProjeto(unittest.TestCase):
    def setUp(self):
        self.indice = IndiceDeduplicacaoProjeto()

    def test_hash_sha256_deterministico_e_tamanho(self):
        conteudo = b"modelo IFC sintetico"
        resultado = self.indice.registrar("projeto-a", conteudo)
        self.assertEqual(resultado["sha256"], hashlib.sha256(conteudo).hexdigest())
        self.assertEqual(resultado["tamanho_bytes"], len(conteudo))
        self.assertFalse(resultado["duplicado"])

    def test_repeticao_no_mesmo_projeto_e_deduplicada(self):
        primeira = self.indice.registrar("projeto-a", b"IFC sintetico")
        segunda = self.indice.registrar("projeto-a", b"IFC sintetico")
        self.assertFalse(primeira["duplicado"])
        self.assertTrue(segunda["duplicado"])
        self.assertEqual(primeira["sha256"], segunda["sha256"])

    def test_mesmo_hash_em_projetos_diferentes_nao_e_duplicidade(self):
        conteudo = b"modelo compartilhado sintetico"
        projeto_a = self.indice.registrar("projeto-a", conteudo)
        projeto_b = self.indice.registrar("projeto-b", conteudo)
        self.assertEqual(projeto_a["sha256"], projeto_b["sha256"])
        self.assertFalse(projeto_a["duplicado"])
        self.assertFalse(projeto_b["duplicado"])
        self.assertTrue(self.indice.registrar("projeto-a", conteudo)["duplicado"])
        self.assertTrue(self.indice.registrar("projeto-b", conteudo)["duplicado"])

    def test_conteudos_diferentes_no_mesmo_projeto_nao_sao_duplicados(self):
        a = self.indice.registrar("projeto-a", b"modelo A")
        b = self.indice.registrar("projeto-a", b"modelo B")
        self.assertNotEqual(a["sha256"], b["sha256"])
        self.assertFalse(b["duplicado"])

    def test_rejeita_identificador_de_projeto_vazio(self):
        for projeto_id in ("", "   ", None):
            with self.subTest(projeto_id=projeto_id):
                with self.assertRaises(ValueError):
                    self.indice.registrar(projeto_id, b"conteudo")

    def test_rejeita_conteudo_que_nao_seja_bytes(self):
        for conteudo in ("texto", bytearray(b"bytes"), None):
            with self.subTest(conteudo=conteudo):
                with self.assertRaises(TypeError):
                    self.indice.registrar("projeto-a", conteudo)


if __name__ == "__main__":
    unittest.main()
