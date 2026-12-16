"""VTX-155: assinaturas SaaS BR — política pura e contrato documental.

Tudo sintético e em modo de teste simulado: nenhum gateway, conta, chave,
dado pessoal ou dinheiro real. O segredo de webhook é montado em tempo de
execução (regra de valor sintético, VTX-206).
"""

import json
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from core.assinaturas import (
    PACOTES_CREDITOS,
    PLANOS,
    AssinaturaErro,
    ContaAssinatura,
    aplicar_evento,
    assinar_payload,
    avancar_relogio,
    processar_webhook,
)

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge" / "engenharia" / "assinaturas-saas-br.md"
T0 = datetime(2026, 12, 16, 12, 0, 0)


def evento(event_id, tipo, quando=T0, **extra):
    return {"event_id": event_id, "tipo": tipo, "ocorrido_em": quando, **extra}


def conta_pro():
    conta = ContaAssinatura()
    aplicar_evento(
        conta,
        evento(
            "evt-1",
            "assinatura.ativada",
            plano="pro",
            metodo="pix_recorrente",
            ciclo_termina_em=T0 + timedelta(days=30),
        ),
    )
    return conta


class TestPlanosECreditos(unittest.TestCase):
    def test_planos_free_pro_premium(self):
        self.assertEqual(set(PLANOS), {"free", "pro", "premium"})
        self.assertEqual(PLANOS["free"]["preco_centavos"], 0)
        self.assertLess(
            PLANOS["pro"]["creditos_ciclo"], PLANOS["premium"]["creditos_ciclo"]
        )

    def test_ativacao_repoe_franquia_e_consumo_usa_ciclo_antes_dos_extras(self):
        conta = conta_pro()
        aplicar_evento(
            conta,
            evento(
                "evt-2",
                "creditos.comprados",
                quando=T0 + timedelta(hours=1),
                creditos=100,
                valor_centavos=PACOTES_CREDITOS[100],
            ),
        )
        conta.consumir(PLANOS["pro"]["creditos_ciclo"] + 10)
        self.assertEqual(conta.creditos_ciclo, 0)
        self.assertEqual(conta.creditos_extras, 90)

    def test_consumo_sem_saldo_e_recusado_sem_alterar(self):
        conta = conta_pro()
        with self.assertRaises(AssinaturaErro):
            conta.consumir(conta.saldo_creditos() + 1)
        self.assertEqual(conta.saldo_creditos(), PLANOS["pro"]["creditos_ciclo"])

    def test_compra_de_creditos_exige_pacote_e_valor_exatos(self):
        conta = conta_pro()
        with self.assertRaises(AssinaturaErro):
            aplicar_evento(
                conta,
                evento("evt-x", "creditos.comprados", creditos=100, valor_centavos=1),
            )
        with self.assertRaises(AssinaturaErro):
            aplicar_evento(
                conta,
                evento(
                    "evt-y", "creditos.comprados", creditos=7, valor_centavos=100
                ),
            )
        self.assertEqual(conta.creditos_extras, 0)

    def test_extras_nao_expiram_na_renovacao_e_downgrade_vale_no_ciclo(self):
        conta = conta_pro()
        aplicar_evento(
            conta,
            evento(
                "evt-2",
                "creditos.comprados",
                quando=T0 + timedelta(hours=1),
                creditos=100,
                valor_centavos=PACOTES_CREDITOS[100],
            ),
        )
        aplicar_evento(
            conta,
            evento(
                "evt-3",
                "plano.downgrade_agendado",
                quando=T0 + timedelta(hours=2),
                plano="free",
            ),
        )
        self.assertEqual(conta.plano, "pro")  # ainda no ciclo pago
        aplicar_evento(
            conta,
            evento(
                "evt-4",
                "assinatura.renovada",
                quando=T0 + timedelta(days=30),
                ciclo_termina_em=T0 + timedelta(days=60),
            ),
        )
        self.assertEqual(conta.plano, "free")
        self.assertEqual(conta.creditos_ciclo, PLANOS["free"]["creditos_ciclo"])
        self.assertEqual(conta.creditos_extras, 100)


class TestPixRecorrenteECarencia(unittest.TestCase):
    def test_falha_abre_carencia_sem_cortar_e_regularizacao_restaura(self):
        conta = conta_pro()
        aplicar_evento(
            conta, evento("evt-2", "pagamento.falhou", quando=T0 + timedelta(days=30))
        )
        self.assertEqual(conta.estado, "carencia")
        conta.consumir(1)  # acesso mantido na carência
        aplicar_evento(
            conta,
            evento(
                "evt-3", "pagamento.regularizado", quando=T0 + timedelta(days=32)
            ),
        )
        self.assertEqual(conta.estado, "ativa")

    def test_carencia_esgotada_suspende_e_bloqueia_consumo(self):
        conta = conta_pro()
        aplicar_evento(
            conta, evento("evt-2", "pagamento.falhou", quando=T0 + timedelta(days=30))
        )
        self.assertEqual(
            avancar_relogio(conta, T0 + timedelta(days=38)), "suspensa"
        )
        with self.assertRaises(AssinaturaErro):
            conta.consumir(1)

    def test_cancelamento_vale_ate_fim_do_ciclo_e_depois_free(self):
        conta = conta_pro()
        aplicar_evento(
            conta,
            evento("evt-2", "assinatura.cancelada", quando=T0 + timedelta(days=5)),
        )
        conta.consumir(1)  # ciclo pago continua válido
        self.assertEqual(avancar_relogio(conta, T0 + timedelta(days=31)), "free")
        self.assertEqual(conta.plano, "free")


class TestWebhooks(unittest.TestCase):
    def _payload(self, dados):
        return json.dumps(dados).encode()

    def test_webhook_assinado_aplica_e_repetido_e_idempotente(self):
        conta = conta_pro()
        segredo = "segredo-" + "sintetico"  # montado em tempo de execução
        payload = self._payload(
            {
                "event_id": "evt-9",
                "tipo": "creditos.comprados",
                "ocorrido_em": (T0 + timedelta(hours=1)).isoformat(),
                "creditos": 100,
                "valor_centavos": PACOTES_CREDITOS[100],
            }
        )
        agora = int(T0.timestamp())
        cabecalho = assinar_payload(payload, segredo, agora)
        self.assertEqual(
            processar_webhook(conta, payload, cabecalho, segredo, agora),
            "aplicado",
        )
        self.assertEqual(
            processar_webhook(conta, payload, cabecalho, segredo, agora),
            "duplicado",
        )
        self.assertEqual(conta.creditos_extras, 100)  # creditou uma vez só

    def test_assinatura_invalida_ou_expirada_nao_altera_estado(self):
        conta = conta_pro()
        segredo = "segredo-" + "sintetico"
        payload = self._payload(
            {
                "event_id": "evt-9",
                "tipo": "creditos.comprados",
                "ocorrido_em": T0.isoformat(),
                "creditos": 100,
                "valor_centavos": PACOTES_CREDITOS[100],
            }
        )
        agora = int(T0.timestamp())
        adulterado = payload.replace(b"100", b"500", 1)
        cabecalho = assinar_payload(payload, segredo, agora)
        self.assertEqual(
            processar_webhook(conta, adulterado, cabecalho, segredo, agora),
            "assinatura_invalida",
        )
        velho = assinar_payload(payload, segredo, agora - 3600)
        self.assertEqual(
            processar_webhook(conta, payload, velho, segredo, agora),
            "assinatura_invalida",
        )
        self.assertEqual(conta.creditos_extras, 0)

    def test_evento_fora_de_ordem_nao_regride_estado(self):
        conta = conta_pro()
        aplicar_evento(
            conta,
            evento(
                "evt-5", "pagamento.regularizado", quando=T0 + timedelta(days=2)
            ),
        )
        desfecho = aplicar_evento(
            conta, evento("evt-4", "pagamento.falhou", quando=T0 + timedelta(days=1))
        )
        self.assertEqual(desfecho, "fora_de_ordem")
        self.assertEqual(conta.estado, "ativa")


class TestReembolso(unittest.TestCase):
    def test_reembolso_revoga_nao_consumido_e_devedor_bloqueia(self):
        conta = conta_pro()
        aplicar_evento(
            conta,
            evento(
                "evt-2",
                "creditos.comprados",
                quando=T0 + timedelta(hours=1),
                creditos=100,
                valor_centavos=PACOTES_CREDITOS[100],
            ),
        )
        conta.consumir(PLANOS["pro"]["creditos_ciclo"] + 40)
        aplicar_evento(
            conta,
            evento(
                "evt-3",
                "creditos.reembolsados",
                quando=T0 + timedelta(hours=2),
                creditos=100,
            ),
        )
        self.assertEqual(conta.creditos_extras, 0)
        self.assertEqual(conta.saldo_devedor, 40)
        with self.assertRaises(AssinaturaErro):
            conta.consumir(1)
        aplicar_evento(
            conta,
            evento(
                "evt-4", "pagamento.regularizado", quando=T0 + timedelta(hours=3)
            ),
        )
        self.assertEqual(conta.saldo_devedor, 0)

    def test_reembolso_nao_positivo_e_recusado_sem_cunhar_creditos(self):
        conta = conta_pro()
        conta.creditos_extras = 10
        for creditos in (0, -100, True):
            with self.subTest(creditos=creditos):
                with self.assertRaises(AssinaturaErro):
                    aplicar_evento(
                        conta,
                        evento(
                            f"evt-reembolso-{creditos}",
                            "creditos.reembolsados",
                            quando=T0 + timedelta(hours=1),
                            creditos=creditos,
                        ),
                    )
                self.assertEqual(conta.creditos_extras, 10)
                self.assertEqual(conta.saldo_devedor, 0)


class TestContratoDocumental(unittest.TestCase):
    def test_documento_cobre_aceite_e_limites(self):
        texto = DOC.read_text(encoding="utf-8")
        for trecho in (
            "Free",
            "Pro",
            "Premium",
            "créditos pré-pagos",
            "Pix recorrente",
            "idempotente",
            "carência",
            "modo de teste",
            "ADR do projeto",
            "dinheiro real",
            "core/assinaturas.py",
            "tests/test_assinaturas_saas_br.py",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)

    def test_index_liga_o_documento(self):
        index = (ROOT / "knowledge" / "INDEX.md").read_text(encoding="utf-8")
        self.assertIn("engenharia/assinaturas-saas-br.md", index)


if __name__ == "__main__":
    unittest.main()
