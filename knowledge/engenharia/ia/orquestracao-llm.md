# Orquestração de LLM: roteamento por modelo, streaming e fallback

> VTX-148 · Fase F13 · Engenharia. Guia de orquestração de LLM independente de provedor, com o harness de referência em `templates/web-next/src/agentes/harness/executar.ts` (VTX-177). Modelos dos agentes de desenvolvimento são outro assunto: [topologia de agentes](../../processos/topologia-de-agentes.md).

## 1. Conceitos

- **Roteamento:** selecionar uma classe/modelo por sinais do pedido. Modelo pequeno pode reduzir latência/custo em tarefas simples; modelo maior atende contexto, raciocínio ou ferramentas mais exigentes. É hipótese a medir, não economia comprovada.
- **Cascata:** validar a resposta completa contra schema e regras determinísticas. A cascata por schema pertence a quem chama o harness; não é executada automaticamente pelo fallback do harness.
- **Streaming:** entregar tokens progressivamente para leitura humana (por exemplo, SSE). Reduz o tempo até o primeiro conteúdo, não o custo por si só. Saídas estruturadas que controlam ações devem ser validadas integralmente antes de qualquer efeito.
- **Fallback:** modelo alternativo explicitamente configurado quando a chamada principal falha. É distinto do retry transitório.
- **Limites:** passos, prazo total, tokens e cota por usuário/projeto. A medição e pausa de franquia pertencem à VTX-149.

## 2. Metodologia

1. **Classificar sem LLM quando possível.** Use tipo de tarefa, ferramentas necessárias e tamanho do contexto. A matriz abaixo é heurística inicial; os limiares não são propriedades universais de modelos e não constituem benchmark.
2. **Roteamento inicial.**

   | Sinal do pedido | Rota inicial | Observação |
   |---|---|---|
   | Classificação/extração curta, estruturada, sem tool ou com uma tool | modelo pequeno | Validar schema e regras no servidor |
   | Várias tools, raciocínio em etapas, contexto longo ou saída complexa | modelo maior | Aplicar limites de contexto, passos e tokens |
   | Saída estruturada que controla ação/alteração | classe escolhida pelo risco | Nunca executar com base em tokens parciais |
   | Pedido ambíguo ou fora da matriz | rota conservadora ou esclarecimento | Não presumir economia ou qualidade |

   Exemplo de regra inicial: considerar simples pedido estruturado com no máximo uma tool e entrada abaixo de 4.000 caracteres. O limiar é configurável; caracteres não são equivalentes a tokens. Não registrar essa heurística como benchmark ou garantia de qualidade.
3. **Modelos por configuração.** Use a interface `LanguageModel` do AI SDK; mantenha identificadores de modelo em configuração validada, não em regra de negócio.
4. **Retry transitório.** Falhas transitórias 429, 5xx e timeout podem ser repetidas dentro do orçamento. O harness limita a até 3 tentativas (`TENTATIVAS_TRANSITORIAS = 3`) e desliga retry interno do SDK (`maxRetries: 0`) para evitar multiplicação. O atraso (`calcularAtrasoRetryMs`) é backoff exponencial curto (`10 * 2 ** n` ms) com jitter de metade do valor e respeita o `Retry-After` do provedor — segundos ou data HTTP — quando ele for maior, com teto de 60 s e sempre limitado pelo prazo total da execução.
5. **Falhas permanentes e fallback.** 400/401/403 não devem gerar retry transitório. O harness tenta o fallback após falha da chamada principal, inclusive autenticação; em 401/403 marca o principal inválido para não insistir nele na mesma execução. O fallback só existe com autorização explícita registrada (`FallbackAgente.autorizacao`: mesma classificação de dados, região, retenção e orçamento); autorização ausente ou incompleta é recusada com `REGRA_VIOLADA` antes de qualquer chamada ao modelo — nunca trocar silenciosamente para contornar credencial inválida ou autorização ausente.
6. **Prazo de ponta a ponta.** Timeout de ponta a ponta: o harness usa `AGENT_TIMEOUT_MS` e `AbortSignal` para limitar a execução inteira, inclusive tools. O timeout cancela a execução e sinaliza às tools.
7. **Cascata por schema separada do fallback.** `validarSaida` valida a saída completa e lança `ErroAgente("ERRO_INTERNO", ...)`. O fallback do harness cobre falha na chamada ao modelo, não saída fora do schema. A aplicação chamadora pode decidir uma cascata controlada depois da validação, sem repetir efeitos externos. O harness não implementa subida automática de schema: não saída fora do schema.
8. **Streaming e efeitos.** Streaming serve a texto para pessoa. Para JSON/tool-calling que altera estado, aguarde resposta completa, valide schema, autorização e regras de domínio. Depois de emitir conteúdo, não reiniciar transparentemente a resposta; abortar, marcar a resposta como incompleta e exigir nova tentativa explícita.
9. **Retry seguro e idempotência.** Nunca repetir tool não idempotente por timeout ambíguo. Exigir chave de idempotência ou prova de ausência de efeito. Orçamento total deve incluir chamadas, esperas e tools; propagar cancelamento.
10. **Observabilidade.** Registrar metadados mínimos (trace_id, modelo configurado, tokens quando disponíveis, latência, tentativas e fallback), sem prompt, resposta sensível, segredo ou dado pessoal. Logs e métricas não devem permitir reconstruir prompt.

## 3. Exemplo executável e independente de provedor

A política executável fica em `templates/web-next/src/agentes/harness/roteamento.ts`. Ela recebe referências de modelos já configurados e classifica o pedido sem importar SDK, fazer rede ou selecionar silenciosamente provedor. Somente pedidos estruturados, curtos e com zero ou uma tool usam a classe pequena; os demais seguem a rota conservadora grande.

```ts
import { rotearModelo } from "@/src/agentes/harness/roteamento";

const rota = rotearModelo(
  { estruturado: true, tools: 1, caracteres: 1200 },
  { pequeno: modeloPequenoConfigurado, grande: modeloGrandeConfigurado },
);

// O chamador injeta rota.modelo no harness.
// Fallback permanece separado e só é passado se autorizado para os mesmos dados.
const resultado = await executarAgente({
  objetivo,
  tools,
  modelo: rota.modelo,
  maxTokensSaida: rota.maxTokens,
  fallback: {
    modelo: modeloFallbackConfigurado,
    autorizacao: {
      classeDados: "interna",
      regiao: "mesma do principal",
      retencao: "zero",
      orcamento: "mesmo teto do principal",
    },
  },
});
```

A função retorna classe, referência do modelo, orçamento máximo de saída e motivo da decisão. Não há provedor conectado por esta entrega; a função pura não chama provedor. O limiar padrão de 4.000 caracteres é configurável e não equivale a tokens nem constitui benchmark. Não existe fallback padrão nem autorização inferida: quem chama registra a autorização explícita ou o harness recusa o fallback. A validação é também de runtime: flags fora do tipo booleano (por exemplo, `estruturado: "false"` vindo de JSON), modelo ausente e orçamento da classe pequena maior que o da grande são recusados sem coerção, e cada campo é lido uma única vez para um getter não trocar o valor entre a validação e a decisão. Getter que lança, signal falso cujo método lança e modelo ausente disfarçado (`false`/`0`/lista) também são recusados sem ecoar a mensagem.

O caminho completo do harness usa `generateText` (tools e saída estruturada validadas integralmente). Para texto destinado a pessoa, `transmitirTextoAgente` (`streaming-texto.ts`) usa `streamText` sem tools e sem efeitos, com `maxRetries: 0`, prazo total por `AbortSignal`, cancelamento externo e teto opcional de saída `maxTokensSaida` (o orçamento da rota, repassado como `maxOutputTokens`): cada fragmento passa pelo contrato `iterarTextoSeguro` (filtra vazios, rejeita não textuais, solicita `return()` sem bloquear o consumidor) e, depois da primeira emissão, falha, timeout ou cancelamento encerram a resposta como incompleta (`StreamingInterrompidoError` com a contagem emitida), sem fallback nem retry concatenados. Erros do modelo viram `ErroAgente` genérico, sem propagar mensagem do provedor. O pedido é validado em runtime antes de qualquer chamada: objetivo/sistema textuais não vazios, modelo presente, `timeoutMs` inteiro de 1 a 2.147.483.647 ms (acima disso o temporizador transbordaria para ~1 ms), `maxTokensSaida` inteiro positivo e `signal` válido; no contrato de fragmentos, `done` não booleano não encerra o fluxo como completo e falha da fonte depois da emissão não vaza a mensagem original. O transporte HTTP independente de provedor está em `streaming-sse.ts`: `criarRespostaSseTexto` adapta um `AsyncIterable<string>` a `Response` com `Content-Type: text/event-stream`, serializa cada fragmento como JSON em evento `data` e não interpreta texto como sintaxe SSE. O `AbortSignal` externo produz evento `interrompido` com a contagem já emitida; enquanto a fonte está ociosa, o transporte envia comentários SSE `: keep-alive` a cada 15 s por padrão (intervalo configurável), sem criar eventos de aplicação. Desconexão/cancelamento do leitor aborta a espera pendente, solicita `return()` à fonte e não aguarda um novo fragmento para liberar o consumidor. Erros internos são expostos somente como código genérico `ERRO_STREAMING`, sem propagar mensagens potencialmente sensíveis. Não há rota Next.js, cliente nem provedor conectado: conectar um provedor real continua sujeito a A2, e o exemplo executável usa o modelo falso de streaming (`modeloFalsoTextoStream`), sem rede.

## 4. Checklist

- [x] Critério de roteamento escrito e testado (matriz pedido → classe/modelo), com função pura e testes de fronteira em Vitest.
- [x] Modelos em configuração; nenhum nome de modelo fixo na regra de negócio (o harness recebe referências `LanguageModel`).
- [x] Retry transitório limitado a até 3 tentativas; retry do SDK desligado (`maxRetries: 0`); jitter e `Retry-After` (segundos ou data HTTP, teto de 60 s) implementados em `calcularAtrasoRetryMs` e testados.
- [x] Prazo total com `AbortSignal` cobrindo tools (`AGENT_TIMEOUT_MS`); limites de passos (`maxIteracoes`) e de tokens de saída (`maxTokensSaida`).
- [x] Fallback somente com autorização explícita registrada para a mesma classe de dados, região, retenção e orçamento — recusado antes da chamada se incompleta; 401/403 não repetem o modelo principal na execução.
- [x] Saída estruturada validada integralmente antes de qualquer efeito; fallback de chamada não é cascata de schema.
- [x] Streaming apenas para texto destinado a pessoa (`transmitirTextoAgente`, sem tools/efeitos); cancelamento interrompe a espera pendente do consumidor e solicita o encerramento do iterador; resposta parcial permanece incompleta, sem fallback/retry concatenados; pedido, fonte, iterador e heartbeat SSE validados em runtime sem coerção (flag/`done` não booleano, modelo ausente, prazo/heartbeat fora da faixa do temporizador e orçamento invertido recusados), com `maxTokensSaida` também no streaming.
- [x] Logs sem prompt, segredo ou dado pessoal (o harness só expõe `trace_id` e metadados de execução).
- [x] Provedor novo, credencial, envio de dados ou plano pago sujeitos a A2 ([governança](../../processos/governanca-e-aprovacoes.md)) — regra vigente; nenhum provedor conectado nesta entrega.

## 5. Fontes

- AI SDK, geração e streaming de texto: https://ai-sdk.dev/docs/ai-sdk-core/generating-text
- AI SDK, referência de `generateText` (`maxRetries`, `abortSignal`): https://ai-sdk.dev/docs/reference/ai-sdk-core/generate-text
- Ong et al., RouteLLM: Learning to Route LLMs with Preference Data (2024): https://arxiv.org/abs/2406.18665
- Chen, Zaharia e Zou, FrugalGPT (2023): https://arxiv.org/abs/2305.05176
- AWS Architecture Blog, Exponential Backoff and Jitter: https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/
- Limites de taxa: Anthropic https://docs.anthropic.com/en/api/rate-limits e OpenAI https://platform.openai.com/docs/guides/rate-limits
- MDN, Server-sent events: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events
