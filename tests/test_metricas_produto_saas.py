"""VTX-165: métricas de produto SaaS com eventos sintéticos."""

import json
import unittest
from fractions import Fraction
from pathlib import Path

from core.metricas_saas import (
    CAMPOS_PESSOAIS_PROIBIDOS,
    TIPOS_EVENTO,
    EventoInvalido,
    calcular_metricas,
    validar_evento,
)

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge" / "operacao" / "metricas-produto-saas.md"

INICIO = "2026-12-01T00:00:00Z"
FIM = "2027-01-01T00:00:00Z"


def evento(evento_id, tipo, quando, conta="conta-a", **extra):
    return {
        "evento_id": evento_id,
        "tipo": tipo,
        "ocorrido_em": quando,
        "conta_id": conta,
        **extra,
    }


def cenario():
    return [
        # Duas pagantes antes do período; uma cancela dentro dele.
        evento("e01", "assinatura_iniciada", "2026-11-10T12:00:00Z",
               plano="pro", valor_mensal_centavos=4900),
        evento("e02", "assinatura_iniciada", "2026-11-15T12:00:00Z",
               conta="conta-b", plano="premium", valor_mensal_centavos=14900),
        evento("e03", "assinatura_cancelada", "2026-12-20T12:00:00Z", plano="pro"),
        # Uma nova pagante no período e uma conta free que não conta.
        evento("e04", "assinatura_iniciada", "2026-12-05T12:00:00Z",
               conta="conta-c", plano="pro", valor_mensal_centavos=4900),
        evento("e05", "conta_criada", "2026-12-06T12:00:00Z",
               conta="conta-d", plano="free"),
        # Receita, falha e custo de IA por projeto.
        evento("e06", "pagamento_confirmado", "2026-12-05T13:00:00Z",
               conta="conta-c", valor_centavos=4900, moeda="BRL"),
        evento("e07", "pagamento_confirmado", "2026-12-15T13:00:00Z",
               conta="conta-b", valor_centavos=14900, moeda="BRL"),
        evento("e08", "pagamento_falhou", "2026-12-10T13:00:00Z",
               valor_centavos=4900, moeda="BRL"),
        evento("e09", "uso_ia_registrado", "2026-12-07T09:00:00Z",
               conta="conta-c", projeto_id="proj-1", custo_centavos=300, tokens=12000),
        evento("e10", "uso_ia_registrado", "2026-12-08T09:00:00Z",
               conta="conta-b", projeto_id="proj-2", custo_centavos=700, tokens=30000),
        evento("e11", "uso_ia_registrado", "2026-12-09T09:00:00Z",
               conta="conta-c", projeto_id="proj-1", custo_centavos=200, tokens=8000),
    ]


class TestMetricas(unittest.TestCase):
    def test_cenario_completo(self):
        m = calcular_metricas(cenario(), INICIO, FIM)
        self.assertEqual(m["pagantes_inicio"], 2)
        self.assertEqual(m["pagantes_fim"], 2)
        self.assertEqual(m["novos_pagantes"], 1)
        self.assertEqual(m["cancelamentos_pagantes"], 1)
        self.assertEqual(m["churn"], Fraction(1, 2))
        self.assertEqual(m["mrr_centavos"], 14900 + 4900)
        self.assertEqual(m["arpa_centavos"], Fraction(19800, 2))
        self.assertEqual(m["receita_centavos"], 19800)
        self.assertEqual(m["pagamentos_falhos"], 1)
        self.assertEqual(m["custo_ia_centavos"], 1200)
        self.assertEqual(
            m["custo_ia_por_projeto_centavos"], {"proj-1": 500, "proj-2": 700}
        )
        self.assertEqual(m["custo_ia_medio_por_projeto_centavos"], Fraction(1200, 2))
        self.assertEqual(m["tokens_ia"], 50000)
        self.assertEqual(m["margem_apos_ia_centavos"], 19800 - 1200)
        self.assertEqual(m["razao_custo_ia_receita"], Fraction(1200, 19800))

    def test_sem_base_taxa_e_none_nunca_zero(self):
        m = calcular_metricas([], INICIO, FIM)
        self.assertEqual(m["pagantes_inicio"], 0)
        self.assertIsNone(m["churn"])
        self.assertIsNone(m["arpa_centavos"])
        self.assertIsNone(m["razao_custo_ia_receita"])
        self.assertIsNone(m["custo_ia_medio_por_projeto_centavos"])

    def test_periodo_e_meio_aberto(self):
        eventos = [
            evento("e1", "pagamento_confirmado", INICIO,
                   valor_centavos=100, moeda="BRL"),
            evento("e2", "pagamento_confirmado", FIM,
                   valor_centavos=999, moeda="BRL"),
        ]
        self.assertEqual(calcular_metricas(eventos, INICIO, FIM)["receita_centavos"], 100)

    def test_cancelamento_de_quem_nunca_foi_pagante_nao_e_churn(self):
        eventos = [
            evento("e1", "conta_criada", "2026-11-01T00:00:00Z", plano="free"),
            evento("e2", "assinatura_cancelada", "2026-12-10T00:00:00Z", plano="free"),
        ]
        m = calcular_metricas(eventos, INICIO, FIM)
        self.assertEqual(m["cancelamentos_pagantes"], 0)
        self.assertIsNone(m["churn"])

    def test_troca_de_plano_atualiza_mrr_sem_novo_pagante(self):
        eventos = [
            evento("e1", "assinatura_iniciada", "2026-11-01T00:00:00Z",
                   plano="pro", valor_mensal_centavos=4900),
            evento("e2", "assinatura_iniciada", "2026-12-10T00:00:00Z",
                   plano="premium", valor_mensal_centavos=14900),
        ]
        m = calcular_metricas(eventos, INICIO, FIM)
        self.assertEqual(m["novos_pagantes"], 0)
        self.assertEqual(m["mrr_centavos"], 14900)


class TestValidacaoFailClosed(unittest.TestCase):
    def test_dado_pessoal_recusado_sem_ecoar_valor(self):
        bruto = evento("e1", "conta_criada", INICIO, plano="free")
        campo = sorted(CAMPOS_PESSOAIS_PROIBIDOS)[0]
        bruto[campo] = "valor-sintetico"
        with self.assertRaises(EventoInvalido) as ctx:
            validar_evento(bruto)
        self.assertNotIn("valor-sintetico", str(ctx.exception))

    def test_tipo_fora_do_plano_e_campo_desconhecido(self):
        with self.assertRaises(EventoInvalido):
            validar_evento(evento("e1", "clique_botao", INICIO))
        bruto = evento("e1", "conta_criada", INICIO, plano="free", campanha="x")
        with self.assertRaises(EventoInvalido):
            validar_evento(bruto)

    def test_campo_obrigatorio_ausente(self):
        with self.assertRaises(EventoInvalido):
            validar_evento(evento("e1", "assinatura_iniciada", INICIO, plano="pro"))

    def test_valores_invalidos(self):
        for valor in (-1, True, 49.0, "4900"):
            bruto = evento("e1", "pagamento_confirmado", INICIO,
                           valor_centavos=valor, moeda="BRL")
            with self.assertRaises(EventoInvalido):
                validar_evento(bruto)

    def test_assinatura_paga_zero_e_free_com_valor(self):
        with self.assertRaises(EventoInvalido):
            validar_evento(evento("e1", "assinatura_iniciada", INICIO,
                                  plano="pro", valor_mensal_centavos=0))
        with self.assertRaises(EventoInvalido):
            validar_evento(evento("e1", "assinatura_iniciada", INICIO,
                                  plano="free", valor_mensal_centavos=100))

    def test_timestamp_exige_utc_com_z(self):
        for quando in ("2026-12-01T00:00:00-03:00", "2026-12-01", "ontem"):
            with self.assertRaises(EventoInvalido):
                validar_evento(evento("e1", "conta_criada", quando, plano="free"))

    def test_evento_id_duplicado_recusado(self):
        eventos = [
            evento("e1", "pagamento_confirmado", INICIO, valor_centavos=1, moeda="BRL"),
            evento("e1", "pagamento_confirmado", INICIO, valor_centavos=1, moeda="BRL"),
        ]
        with self.assertRaises(EventoInvalido):
            calcular_metricas(eventos, INICIO, FIM)

    def test_periodo_invertido_recusado(self):
        with self.assertRaises(EventoInvalido):
            calcular_metricas([], FIM, INICIO)


class TestDocumento(unittest.TestCase):
    def test_plano_e_consultas_no_documento(self):
        texto = DOC.read_text(encoding="utf-8")
        for tipo in TIPOS_EVENTO:
            self.assertIn(f"`{tipo}`", texto)
        for trecho in (
            "plano de eventos",
            "eventos_produto",
            "churn",
            "custo de IA por projeto",
            "sem dado pessoal",
            "grátis ou auto-hospedada",
            "reconciliada",
            "core/metricas_saas.py",
        ):
            self.assertIn(trecho.lower(), texto.lower())

    def test_index_e_roteamento(self):
        indice = (RAIZ / "knowledge" / "INDEX.md").read_text(encoding="utf-8")
        self.assertIn("operacao/metricas-produto-saas.md", indice)
        roteamento = json.loads(
            (RAIZ / "knowledge" / "roteamento.json").read_text(encoding="utf-8")
        )
        caminhos = [d["caminho"] for d in roteamento["documentos"]]
        self.assertIn("knowledge/operacao/metricas-produto-saas.md", caminhos)
        esperados = [i["esperado"] for i in roteamento["intencoes"]]
        self.assertIn("knowledge/operacao/metricas-produto-saas.md", esperados)


if __name__ == "__main__":
    unittest.main()
