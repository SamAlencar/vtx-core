"""Testes dos limiares determinísticos de cota da VTX-154."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))

from vtx_ifc.armazenamento import calcular_limiar_alerta


class TestCalcularLimiarAlerta(unittest.TestCase):
    def test_abaixo_do_primeiro_limiar_nao_alerta(self):
        self.assertIsNone(calcular_limiar_alerta(699, 1000))

    def test_limiar_70_inclusivo(self):
        self.assertEqual(calcular_limiar_alerta(700, 1000), 70)

    def test_limiar_85_substitui_70(self):
        self.assertEqual(calcular_limiar_alerta(850, 1000), 85)

    def test_limiar_95_substitui_85(self):
        self.assertEqual(calcular_limiar_alerta(950, 1000), 95)

    def test_acima_da_cota_permanece_no_limiar_critico(self):
        self.assertEqual(calcular_limiar_alerta(1200, 1000), 95)

    def test_comparacao_exata_sem_arredondamento(self):
        self.assertIsNone(calcular_limiar_alerta(70, 101))
        self.assertEqual(calcular_limiar_alerta(71, 101), 70)

    def test_rejeita_booleanos_e_tipos_nao_inteiros(self):
        for uso, cota in ((True, 100), (1.0, 100), (1, False), (1, 100.0)):
            with self.subTest(uso=uso, cota=cota):
                with self.assertRaises(TypeError):
                    calcular_limiar_alerta(uso, cota)

    def test_rejeita_valores_fora_do_dominio(self):
        for uso, cota in ((-1, 100), (0, 0), (0, -1)):
            with self.subTest(uso=uso, cota=cota):
                with self.assertRaises(ValueError):
                    calcular_limiar_alerta(uso, cota)


if __name__ == "__main__":
    unittest.main()
