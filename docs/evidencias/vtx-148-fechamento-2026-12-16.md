# VTX-148 — fechamento da orquestração de LLM (16/12/2026)

## Aceite

Guia com critérios de roteamento e exemplo independente de provedor
(`knowledge/engenharia/ia/orquestracao-llm.md`), apoiado no harness do
template. Os incrementos anteriores entregaram roteamento puro
(`rotearModelo`), contrato de streaming seguro (`iterarTextoSeguro`) e
transporte SSE (`criarRespostaSseTexto`); este pacote fecha os itens que o
checklist do guia ainda nomeava abertos.

## O que fecha neste pacote

- **Streaming no harness:** `transmitirTextoAgente`
  (`templates/web-next/src/agentes/harness/streaming-texto.ts`) usa
  `streamText` sem tools e sem efeitos, `maxRetries: 0`, prazo total e
  cancelamento externo por `AbortSignal`, fragmentos filtrados por
  `iterarTextoSeguro`. Depois da primeira emissão, falha, timeout ou
  cancelamento encerram a resposta como incompleta
  (`StreamingInterrompidoError` com a contagem emitida), sem fallback nem
  retry concatenados; erro do modelo vira `ErroAgente` genérico, sem
  mensagem do provedor. Exemplo/teste sem rede com
  `modeloFalsoTextoStream` (`modelo-falso.ts`).
- **Retry com jitter e `Retry-After`:** `calcularAtrasoRetryMs` mantém o
  backoff curto `10 * 2 ** n` ms com jitter de metade do valor e respeita o
  `Retry-After` do provedor (segundos ou data HTTP) quando maior, com teto
  de 60 s; continua limitado a até 3 tentativas e ao prazo da execução.
- **Fallback só autorizado:** o tipo passa a `FallbackAgente`
  (`modelo` + `autorizacao` com classe de dados, região, retenção e
  orçamento). Autorização ausente ou incompleta é recusada com
  `REGRA_VIOLADA` antes de qualquer chamada ao modelo, em `executarAgente`
  e em `retomarAgente`. O disjuntor de 401/403 e a separação
  retry/fallback/cascata por schema permanecem.
- **Limite de tokens de saída:** `maxTokensSaida` no pedido vira
  `maxOutputTokens` na chamada (o orçamento da rota, `rota.maxTokens`),
  validado como inteiro positivo; passos seguem limitados por
  `maxIteracoes` e o prazo por `AGENT_TIMEOUT_MS`.
- **Checklist do guia fechado** (9/9), com a regra de A2 para provedor novo
  registrada como vigente.

## Testes

- Vitest: `tests/unit/streaming-texto.test.ts` (ordem dos fragmentos,
  falha no meio como incompleta sem reinício, cancelamento com contagem
  emitida) e novos casos em `tests/unit/harness.test.ts` (fallback sem
  autorização recusado antes da chamada; jitter e `Retry-After` em
  segundos/data com teto), além dos casos existentes de fallback
  autorizado, disjuntor 401 e retry transitório.
- Contrato documental: `tests/test_orquestracao_llm_doc.py` (checklist sem
  item aberto, gaps implementados) e `tests/test_orquestracao_llm.py`.
- Validação local não executada neste ambiente (produtor opera só pela
  API); Vitest, typecheck, lint, build e unittest ficam para o CI na HEAD
  exata, com revisão independente antes do merge. ROADMAP só pelo gerador
  oficial, sem edição manual.

## Limites preservados

- Nenhum provedor, conta, credencial, rede ou plano pago conectado;
  provedor novo e envio de dados seguem sujeitos a A2 (VTX-150 trata da
  privacidade/LGPD nos prompts; VTX-149, da medição/franquia; VTX-163,
  dos evals).
- Roteamento continua heurística configurável, sem benchmark de latência,
  custo, qualidade ou tokens; caracteres não são tokens.
- Sem rota Next.js/cliente de streaming no template: o chamador conecta
  `transmitirTextoAgente` ao transporte SSE quando o produto precisar.

VTX-148 `concluído` no mestre e no diário (uma entrada), pendente só de CI
verde na HEAD exata, revisão independente e merge sequencial.
