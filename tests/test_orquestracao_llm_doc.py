"""VTX-148: contrato documental de roteamento, retry, fallback e streaming."""
from __future__ import annotations

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/engenharia/ia/orquestracao-llm.md"
PROJETO = ROOT / "backlog/projeto.yaml"
ROTEAMENTO = ROOT / "templates/web-next/src/agentes/harness/roteamento.ts"


class TestOrquestracaoLLM(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.backlog = yaml.safe_load(PROJETO.read_text(encoding="utf-8"))
        cls.tarefas = {item["id"]: item for item in cls.backlog["tarefas"]}

    def test_dependencia_interna_concluida_e_vinculo_preservado(self):
        self.assertEqual(self.tarefas["VTX-023"]["status"], "concluído")
        self.assertEqual(self.tarefas["VTX-148"]["depende_de"], ["VTX-023"])

    def test_roteamento_tem_matriz_e_heuristica_nao_benchmark(self):
        self.assertIn("| Sinal do pedido | Rota inicial |", self.texto)
        self.assertIn("abaixo de 4.000 caracteres", self.texto)
        self.assertIn("não são propriedades universais de modelos", self.texto)
        self.assertIn("caracteres não são equivalentes a tokens", self.texto)

    def test_retry_e_fallback_separam_falhas_transitorias_e_permanentes(self):
        for termo in ("429", "5xx", "Retry-After", "jitter", "até 3 tentativas"):
            self.assertIn(termo, self.texto)
        for termo in ("400/401/403", "não devem gerar retry transitório", "nunca trocar silenciosamente"):
            self.assertIn(termo, self.texto)

    def test_efeitos_exigem_idempotencia_e_validacao_completa(self):
        self.assertIn("chave de idempotência", self.texto)
        self.assertIn("resposta completa", self.texto)
        self.assertIn("Nunca repetir tool não idempotente", self.texto)

    def test_streaming_nao_reinicia_apos_conteudo_emitido(self):
        self.assertIn("Depois de emitir conteúdo, não reiniciar transparentemente", self.texto)
        self.assertIn("resposta como incompleta", self.texto)
        self.assertIn("propagar cancelamento", self.texto)

    def test_limites_logs_e_estado_nao_alegam_integracao(self):
        self.assertIn("Timeout de ponta a ponta", self.texto)
        self.assertIn("Logs e métricas não devem permitir reconstruir prompt", self.texto)
        self.assertIn("Não importa SDK nem chama provedor", ROTEAMENTO.read_text(encoding="utf-8"))
        self.assertIn("Não há provedor conectado", self.texto)

    def test_exemplo_executavel_e_independente_de_provedor_tem_funcao_testada(self):
        codigo = ROTEAMENTO.read_text(encoding="utf-8")
        self.assertIn("export function rotearModelo", codigo)
        self.assertIn("ModelosRoteamento", codigo)
        # Fechamento VTX-148: streaming no harness, sem rota/cliente/provedor.
        self.assertIn("transmitirTextoAgente", self.texto)
        self.assertIn("Não há rota Next.js, cliente nem provedor conectado", self.texto)


class TestFechamentoVTX148(unittest.TestCase):
    """Fechamento: checklist sem item aberto e gaps do harness implementados."""

    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        raiz = ROOT
        cls.executar = (
            raiz / "templates/web-next/src/agentes/harness/executar.ts"
        ).read_text(encoding="utf-8")
        cls.streaming = (
            raiz / "templates/web-next/src/agentes/harness/streaming-texto.ts"
        ).read_text(encoding="utf-8")

    def test_checklist_sem_item_aberto(self):
        checklist = self.texto.split("## 4. Checklist", 1)[1].split("## 5. Fontes", 1)[0]
        self.assertNotIn("- [ ]", checklist)
        self.assertGreaterEqual(checklist.count("- [x]"), 9)

    def test_retry_com_jitter_e_retry_after(self):
        self.assertIn("calcularAtrasoRetryMs", self.executar)
        self.assertIn("retry-after", self.executar)
        self.assertIn("calcularAtrasoRetryMs", self.texto)

    def test_fallback_exige_autorizacao_explicita(self):
        self.assertIn("FallbackAgente", self.executar)
        self.assertIn("validarFallback", self.executar)
        for campo in ("classeDados", "regiao", "retencao", "orcamento"):
            self.assertIn(campo, self.executar)

    def test_streaming_no_harness_sem_fallback(self):
        self.assertIn("streamText", self.streaming)
        self.assertIn("maxRetries: 0", self.streaming)
        self.assertIn("iterarTextoSeguro", self.streaming)
        # Sem fallback/retry no código (comentários podem nomear a regra).
        codigo = self.streaming
        while "/*" in codigo:
            inicio = codigo.index("/*")
            fim = codigo.index("*/", inicio) + 2
            codigo = codigo[:inicio] + codigo[fim:]
        codigo = "\n".join(
            linha for linha in codigo.splitlines()
            if not linha.lstrip().startswith("//")
        )
        self.assertNotIn("fallback", codigo.lower())
        self.assertNotIn("FallbackAgente", codigo)

    def test_limite_de_tokens_de_saida(self):
        self.assertIn("maxTokensSaida", self.executar)
        self.assertIn("maxOutputTokens", self.executar)
        # O streaming textual aceita o mesmo teto da rota.
        self.assertIn("maxTokensSaida", self.streaming)
        self.assertIn("maxOutputTokens", self.streaming)

    def test_endurecimento_runtime_sem_coercao(self):
        raiz = ROOT
        roteamento = (
            raiz / "templates/web-next/src/agentes/harness/roteamento.ts"
        ).read_text(encoding="utf-8")
        seguro = (
            raiz / "templates/web-next/src/agentes/harness/streaming-seguro.ts"
        ).read_text(encoding="utf-8")
        sse = (
            raiz / "templates/web-next/src/agentes/harness/streaming-sse.ts"
        ).read_text(encoding="utf-8")
        self.assertIn("deve ser booleano", roteamento)
        self.assertIn("tokensPequeno deve ser menor ou igual a tokensGrande", roteamento)
        self.assertIn("obterIteradorTexto", seguro)
        self.assertIn("validarSignal", seguro)
        self.assertIn("Falha ao ler o fluxo de streaming", seguro)
        self.assertIn("HEARTBEAT_MAX_MS", sse)
        self.assertIn("sem coerção", self.texto)


if __name__ == "__main__":
    unittest.main()
