"""Testes sintéticos do planejador de reconciliação VTX-154."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from vtx154_reconciliacao import (
    ObjetoFisico,
    ObjetoLogico,
    planejar_reconciliacao,
)

HASH_A = "a" * 64
HASH_B = "b" * 64


class TestPlanejarReconciliacao(unittest.TestCase):
    def test_snapshots_iguais_nao_geram_achados(self):
        fisico = [ObjetoFisico("projeto-x/obj-1", 12, HASH_A)]
        logico = [ObjetoLogico("projeto-x/obj-1", 12, HASH_A)]
        self.assertEqual(planejar_reconciliacao(fisico, logico), ())

    def test_classifica_orfaos_e_divergencias_sem_acao_destrutiva(self):
        fisicos = [
            ObjetoFisico("fisico-sem-metadado", 4, HASH_A),
            ObjetoFisico("tamanho-divergente", 9, HASH_A),
            ObjetoFisico("hash-divergente", 4, HASH_B),
        ]
        logicos = [
            ObjetoLogico("metadado-sem-fisico", 4, HASH_A),
            ObjetoLogico("tamanho-divergente", 4, HASH_A),
            ObjetoLogico("hash-divergente", 4, HASH_A),
        ]
        achados = planejar_reconciliacao(fisicos, logicos)
        self.assertEqual(
            [(item.chave, item.tipo) for item in achados],
            [
                ("fisico-sem-metadado", "objeto_fisico_sem_metadado"),
                ("hash-divergente", "divergencia_sha256"),
                ("metadado-sem-fisico", "metadado_sem_objeto_fisico"),
                ("tamanho-divergente", "divergencia_tamanho"),
            ],
        )
        self.assertTrue(all(not hasattr(item, "acao") for item in achados))

    def test_resultado_tem_ordem_deterministica(self):
        a = [ObjetoFisico("z", 1, HASH_A), ObjetoFisico("a", 1, HASH_A)]
        self.assertEqual(
            [item.chave for item in planejar_reconciliacao(a, [])],
            ["a", "z"],
        )

    def test_rejeita_chaves_duplicadas(self):
        fisicos = [ObjetoFisico("duplicada", 1, HASH_A)] * 2
        with self.assertRaisesRegex(ValueError, "duplicadas"):
            planejar_reconciliacao(fisicos, [])

    def test_rejeita_chaves_vazias_ou_de_tipo_invalido(self):
        for chave in ("", 123, [], None):
            with self.subTest(chave=chave):
                with self.assertRaisesRegex(ValueError, "chave"):
                    planejar_reconciliacao(
                        [ObjetoFisico(chave, 1, HASH_A)], []
                    )

    def test_rejeita_tamanho_booleano_negativo_ou_nao_inteiro(self):
        for tamanho in (True, -1, 1.5, "12"):
            with self.subTest(tamanho=tamanho):
                with self.assertRaises(ValueError):
                    planejar_reconciliacao(
                        [ObjetoFisico("obj", tamanho, HASH_A)], []
                    )

    def test_rejeita_hash_nao_textual(self):
        for sha256 in (None, 123):
            with self.subTest(sha256=sha256):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    planejar_reconciliacao(
                        [ObjetoFisico("obj", 1, sha256)], []
                    )

    def test_rejeita_hash_malformado(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            planejar_reconciliacao(
                [ObjetoFisico("obj", 1, "A" * 64)], []
            )


if __name__ == "__main__":
    unittest.main()
