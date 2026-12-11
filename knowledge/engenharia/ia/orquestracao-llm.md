# Orquestração de LLM: roteamento por modelo, streaming e fallback

> VTX-148 · Fase F13 · Engenharia. Como um produto da VTX chama modelos de linguagem: qual modelo atende cada pedido, como a resposta chega ao usuário e o que acontece quando o provedor falha. Código de referência: `templates/web-next/src/agentes/harness/executar.ts` (harness da VTX-177, com timeout, retry e fallback). Modelos dos agentes de desenvolvimento são outro assunto: [topologia de agentes](../../processos/topologia-de-agentes.md).

## 1. Conceitos

- **Roteamento:** escolher o modelo por pedido. A maioria é simples (classificar, extrair, resumir curto) e cabe num modelo pequeno, mais barato e rápido; só o resto vai ao grande. RouteLLM e FrugalGPT mostram que é possível manter a qualidade com corte relevante de custo.
- **Cascata:** tentar primeiro o pequeno e subir para o grande só quando a saída falha numa checagem determinística (schema Zod, regra de domínio, IDS no IFC). É mais simples de auditar que um roteador treinado.
- **Streaming:** mandar os tokens conforme chegam (SSE). Baixa o tempo até a primeira palavra, mas não o custo. Serve para texto mostrado a pessoa, não para saída estruturada que será validada inteira.
- **Fallback:** modelo ou provedor alternativo quando o principal falha. Erro transitório (429, 5xx, timeout) tenta de novo com espera crescente; erro permanente (401, 403, pedido inválido) troca na hora ou falha.
- **Limites:** passos do agente, prazo total, tokens de saída e pedidos por usuário. Sem limite, um laço de tool ou um usuário abusivo consome a franquia ([VTX-149](../../../backlog/projeto.yaml) trata medição e pausa).

## 2. Metodologia

1. **Classificar o pedido sem LLM quando der:** regra por tipo de tarefa (rota, tool pedida, tamanho da entrada). Pedido estruturado curto vai ao modelo pequeno; raciocínio longo, várias tools ou documento grande, ao grande.
2. **Cascata com verificação, feita por quem chama:** saída do pequeno passa no schema e nas regras; se falhar, quem chama captura o `ERRO_INTERNO` do schema e roda `executarAgente` de novo com o grande, com o erro anexado. A subida por schema não é automática: o `fallback` do harness só cobre erro na chamada ao modelo, não saída fora do schema. Registre quantas vezes subiu: se passar de ~30 %, o roteamento está errado.
3. **Modelos por configuração, não no código:** nome do modelo principal, do pequeno e do fallback em variável de ambiente validada na subida. Provedor independente: use a interface do AI SDK (`LanguageModel`), e nada de chamar o SDK de um fornecedor direto na regra de negócio.
4. **Retry só no transitório:** até 3 tentativas com espera exponencial e jitter; respeite `retry-after` quando vier. O harness hoje espera 10 × 2ⁿ ms, sem jitter; com vários workers chamando o mesmo provedor, acrescente jitter. Desligue o retry interno do SDK (`maxRetries: 0`) para não multiplicar tentativas, como o harness já faz.
5. **Prazo de ponta a ponta:** um `AbortSignal` para a execução inteira, tools incluídas (`AGENT_TIMEOUT_MS`). Prazo vencido devolve erro claro e não deixa job preso.
6. **Streaming no texto para pessoa:** `streamText` na rota que alimenta a tela; `generateText` com schema quando a saída alimenta código. Ao cancelar (usuário fecha a aba), o servidor aborta a chamada.
7. **Observar:** log por chamada com `trace_id`, modelo, tokens de entrada/saída, latência, tentativa e se houve fallback; nunca o prompt com dado pessoal ([privacidade em IA, VTX-150](../../../backlog/projeto.yaml)).
8. **Testar sem rede:** modelo falso (`AGENT_MODELO_FALSO`) para o caso feliz, 429 seguido de sucesso, 401 com fallback, timeout e saída fora do schema que sobe na cascata.

## 3. Exemplo (independente de provedor)

```ts
import type { LanguageModel } from "ai";

type Rota = { modelo: LanguageModel; fallback?: LanguageModel; maxTokens: number };

export function rotear(p: { tools: number; caracteres: number; estruturado: boolean }, m: {
  pequeno: LanguageModel; grande: LanguageModel;
}): Rota {
  const simples = p.estruturado && p.tools <= 1 && p.caracteres < 4_000;
  return simples
    ? { modelo: m.pequeno, fallback: m.grande, maxTokens: 800 }
    : { modelo: m.grande, fallback: m.pequeno, maxTokens: 4_000 };
}
```

A rota vai ao harness como `modelo` e `fallback`, que cobre só erro na chamada (429, 5xx, 401). Saída fora do schema vira `ERRO_INTERNO` sem trocar de modelo; a subida para o grande é a cascata do passo 2, feita por quem chama. No caminho complexo, o pequeno como `fallback` só é aceitável para texto lido por pessoa; saída estruturada complexa deve falhar em vez de descer (passe `fallback` indefinido).

## 4. Checklist

- [ ] Critério de roteamento escrito e testado (tabela pedido → modelo).
- [ ] Modelos em variável de ambiente; nenhum nome de modelo na regra de negócio.
- [ ] Retry só em 429/5xx/timeout, no máximo 3, com jitter; retry do SDK desligado.
- [ ] Prazo total com `AbortSignal` cobrindo as tools; limite de passos e de tokens de saída.
- [ ] Fallback testado com erro permanente e transitório.
- [ ] Streaming só onde a saída vai para pessoa; cancelamento aborta no servidor.
- [ ] Log com modelo, tokens, latência e fallback; sem dado pessoal no log.
- [ ] Provedor novo ou plano pago é A2 ([governança](../../processos/governanca-e-aprovacoes.md)).

## 5. Fontes

- AI SDK, geração e streaming de texto: https://ai-sdk.dev/docs/ai-sdk-core/generating-text
- AI SDK, referência de `generateText` (`maxRetries`, `abortSignal`): https://ai-sdk.dev/docs/reference/ai-sdk-core/generate-text
- Ong et al., RouteLLM: Learning to Route LLMs with Preference Data (2024): https://arxiv.org/abs/2406.18665
- Chen, Zaharia e Zou, FrugalGPT (2023): https://arxiv.org/abs/2305.05176
- AWS Architecture Blog, Exponential Backoff and Jitter: https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/
- Limites de taxa: Anthropic https://docs.anthropic.com/en/api/rate-limits e OpenAI https://platform.openai.com/docs/guides/rate-limits
- MDN, Server-sent events: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events
