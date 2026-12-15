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
        self.assertIn("não declara streaming operacional", self.texto)


if __name__ == "__main__":
    unittest.main()
