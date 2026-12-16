"""Testes dos limiares determinísticos de cota da VTX-154."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))

from concurrent.futures import ThreadPoolExecutor

from vtx_ifc.armazenamento import (
    RegistroReservasMemoria,
    avaliar_nova_carga,
    calcular_limiar_alerta,
)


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

    def test_preflight_autoriza_carga_que_cabe_na_cota(self):
        resultado = avaliar_nova_carga(700, 1000, 100)
        self.assertEqual(resultado, {"autorizado": True, "bytes_disponiveis": 300, "uso_projetado_bytes": 800, "limiar_alerta_projetado": 70})

    def test_preflight_rejeita_carga_que_ultrapassa_cota(self):
        resultado = avaliar_nova_carga(900, 1000, 101)
        self.assertFalse(resultado["autorizado"])
        self.assertEqual(resultado["bytes_disponiveis"], 100)
        self.assertEqual(resultado["uso_projetado_bytes"], 1001)
        self.assertEqual(resultado["limiar_alerta_projetado"], 95)

    def test_preflight_bloqueia_uso_ja_acima_da_cota(self):
        resultado = avaliar_nova_carga(1100, 1000, 0)
        self.assertFalse(resultado["autorizado"])
        self.assertEqual(resultado["bytes_disponiveis"], 0)

    def test_preflight_aceita_zero_bytes_no_limite_exato(self):
        resultado = avaliar_nova_carga(1000, 1000, 0)
        self.assertTrue(resultado["autorizado"])
        self.assertEqual(resultado["bytes_disponiveis"], 0)

    def test_preflight_rejeita_tipos_e_valores_invalidos(self):
        for valores in ((True, 100, 1), (0, 100, False), (0.0, 100, 1)):
            with self.subTest(valores=valores), self.assertRaises(TypeError):
                avaliar_nova_carga(*valores)
        for valores in ((-1, 100, 1), (0, 0, 1), (0, 100, -1)):
            with self.subTest(valores=valores), self.assertRaises(ValueError):
                avaliar_nova_carga(*valores)


    def test_reserva_reduz_disponibilidade_ate_liberacao(self):
        registro = RegistroReservasMemoria()
        primeira = registro.reservar("p1", 0, 100, 60)
        segunda = registro.reservar("p1", 0, 100, 50)
        self.assertTrue(primeira["autorizado"])
        self.assertFalse(segunda["autorizado"])
        self.assertIsNone(segunda["reserva_id"])
        self.assertTrue(registro.liberar(primeira["reserva_id"]))
        terceira = registro.reservar("p1", 0, 100, 50)
        self.assertTrue(terceira["autorizado"])

    def test_reservas_sao_isoladas_por_projeto(self):
        registro = RegistroReservasMemoria()
        primeira = registro.reservar("p1", 0, 100, 80)
        segunda = registro.reservar("p2", 0, 100, 80)
        self.assertTrue(primeira["autorizado"])
        self.assertTrue(segunda["autorizado"])

    def test_reservas_concorrentes_nao_ultrapassam_a_cota(self):
        registro = RegistroReservasMemoria()
        with ThreadPoolExecutor(max_workers=10) as executor:
            resultados = list(
                executor.map(
                    lambda _: registro.reservar("p1", 0, 100, 30),
                    range(10),
                )
            )
        self.assertEqual(
            sum(resultado["autorizado"] for resultado in resultados), 3
        )
        self.assertEqual(
            sum(
                registro.liberar(resultado["reserva_id"])
                for resultado in resultados
                if resultado["reserva_id"] is not None
            ),
            3,
        )

    def test_liberacao_repetida_e_segura_e_id_validado(self):
        registro = RegistroReservasMemoria()
        reserva = registro.reservar("p1", 0, 100, 10)["reserva_id"]
        self.assertTrue(registro.liberar(reserva))
        self.assertFalse(registro.liberar(reserva))
        with self.assertRaises(TypeError):
            registro.liberar(True)
        with self.assertRaises(ValueError):
            registro.reservar(" ", 0, 100, 1)


if __name__ == "__main__":
    unittest.main()
