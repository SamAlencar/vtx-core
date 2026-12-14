# Orquestração de LLM: roteamento por modelo, streaming e fallback

> VTX-148 · Fase F13 · Engenharia. Guia técnico independente de provedor para decidir qual classe de modelo atende cada pedido, entregar texto progressivamente e tratar falhas sem duplicar efeitos. Código de referência futuro: `templates/web-next/src/agentes/harness/executar.ts` (VTX-177). Modelos dos agentes de desenvolvimento são outro assunto: [topologia de agentes](../../processos/topologia-de-agentes.md).

## 1. Conceitos e fronteiras

- **Roteamento:** selecionar uma classe de modelo a partir de sinais observáveis do pedido. Modelo pequeno pode reduzir latência e custo em tarefas simples; modelo maior fica reservado a raciocínio, contexto ou uso de ferramentas mais exigentes. Isso é uma hipótese de projeto a medir, não uma economia já comprovada.
- **Cascata:** após a resposta do modelo pequeno, validar schema e regras determinísticas antes de aceitar. Uma resposta inválida pode motivar uma nova chamada ao modelo maior, desde que a operação ainda não tenha produzido efeitos externos.
- **Streaming:** entregar texto incrementalmente para uma pessoa. Reduz o tempo até o primeiro conteúdo, mas não reduz por si só tokens nem custo. Não usar como substituto da validação integral de saídas estruturadas.
- **Retry:** repetir uma chamada que falhou por condição transitória, respeitando orçamento e possibilidade segura de repetição.
- **Fallback:** usar alternativa explicitamente configurada quando a política permitir. Não é sinônimo de retry nem deve esconder credencial inválida, pedido malformado ou falha de autorização.
- **Limites:** prazo total, tentativas, passos/ferramentas, tokens de entrada e saída e cota por usuário/projeto. A medição e pausa de franquia pertencem à VTX-149.

## 2. Roteamento inicial (heurísticas, não benchmark)

Começar por regras determinísticas e configuráveis; não treinar roteador nem alegar qualidade/custo medidos sem dataset e avaliação. Os números abaixo são limites iniciais de engenharia para teste, não propriedades universais de modelos.

| Sinal do pedido | Rota inicial | Observação |
|---|---|---|
| Texto curto, classificação ou extração simples, sem tool ou com uma tool, saída curta | modelo pequeno | Só aceitar após validação determinística quando houver schema |
| Várias tools, raciocínio em etapas, contexto longo ou saída estruturada complexa | modelo maior | Aplicar limites de contexto, passos e tokens |
| Saída estruturada que controla ação ou alteração | modelo escolhido pelo risco + validação no servidor | Não executar ação com base em tokens parciais |
| Pedido ambíguo ou fora da matriz | rota conservadora / pedir esclarecimento | Não escolher modelo caro automaticamente sem justificativa |

Exemplo de regra inicial: considerar simples apenas pedido estruturado com no máximo uma tool e entrada abaixo de 4.000 caracteres. O limiar deve ser configurável por projeto e revisado com evals; caracteres não são equivalentes a tokens. Não registrar essa heurística como benchmark ou garantia de qualidade.

## 3. Contrato de retry e fallback

1. **Classificar a falha antes de repetir.** 429, 5xx e timeout podem ser transitórios; respeitar `Retry-After`, aplicar backoff exponencial com jitter e limitar a três tentativas totais por chamada (incluindo a primeira).
2. **Não repetir erro permanente.** 400/401/403, schema inválido, falta de autorização e configuração inválida falham imediatamente e geram diagnóstico sanitizado. Não trocar silenciosamente de provedor para contornar 401/403; corrigir a configuração ou aguardar decisão autorizada.
3. **Fallback é explícito.** Só usar destino alternativo previamente configurado e autorizado para a mesma classificação de dados, região, retenção e orçamento. Uma alternativa não herda automaticamente a autorização do modelo principal.
4. **Repetição segura.** Antes de reexecutar pedido que possa chamar ferramentas, exigir idempotência no comando/efeito (chave de idempotência ou operação comprovadamente sem efeito). Nunca repetir uma ferramenta não idempotente só porque a resposta do modelo expirou.
5. **Cascata por schema é separada.** Se a resposta completa do modelo pequeno falhar na validação, o chamador pode fazer uma nova chamada ao modelo maior, anexando apenas o erro sanitizado. Validar novamente no servidor. Não converter falha de regra de domínio em permissão para executar.
6. **Orçamento único.** Timeout de ponta a ponta cobre chamadas, espera de retry e tools; tentativas internas do SDK ficam desligadas ou coordenadas para não multiplicar retries. Cancelamento propaga `AbortSignal` a todas as etapas.
7. **Streaming não é retomado às cegas.** Antes do primeiro fragmento visível, pode-se selecionar fallback conforme a política. Depois de emitir conteúdo, não reiniciar transparentemente a resposta: abortar, marcar a resposta como incompleta e oferecer nova tentativa explícita, evitando texto duplicado ou contraditório.

## 4. Streaming e saídas estruturadas

- Usar streaming somente para texto destinado à leitura humana; expor estado de conclusão/cancelamento e propagar cancelamento do cliente ao servidor.
- Para JSON, tool-calling e qualquer saída que determine alteração, aguardar a resposta completa, validar schema, autorização e regras de domínio no servidor; só então executar.
- Não enviar prompts, tokens, documentos ou dados pessoais a logs. Registrar metadados mínimos: identificador de correlação, classe/modelo configurado, latência, tokens quando disponíveis, tentativas, fallback e resultado sanitizado.
- Logs e métricas não devem permitir reconstruir prompt, resposta sensível ou segredo. Retenção e tratamento de dados dependem da política de privacidade (VTX-150).

## 5. Exemplo de contrato (pseudocódigo independente de provedor)

```ts
type ClasseModelo = "pequeno" | "grande";

type Pedido = {
  tools: number;
  caracteres: number;
  estruturado: boolean;
  efeitoExterno: boolean;
};

type Politica = {
  classe: ClasseModelo;
  maxTokensSaida: number;
  maxTentativas: 3;
  timeoutMs: number;
  fallback?: ClasseModelo;
};

function rotear(p: Pedido): Politica {
  const simples = p.estruturado && p.tools <= 1 && p.caracteres < 4_000;
  return simples
    ? { classe: "pequeno", maxTokensSaida: 800, maxTentativas: 3, timeoutMs: 30_000, fallback: "grande" }
    : { classe: "grande", maxTokensSaida: 4_000, maxTentativas: 3, timeoutMs: 60_000 };
}
```

O exemplo apenas escolhe uma política; não chama provedor, não executa tools e não comprova desempenho. O adaptador concreto deve receber o modelo por configuração e implementar classificação de falhas, orçamento total, cancelamento e validação antes de qualquer efeito.

## 6. Testes mínimos antes de integrar um provedor

- Modelo falso para caso feliz e seleção das duas classes por matriz de pedidos.
- 429 com `Retry-After`, backoff/jitter e sucesso dentro do teto; 5xx e timeout limitados.
- 400/401/403 sem retry nem fallback automático.
- Fallback somente quando configurado e autorizado para a mesma classe de dados.
- Resposta estruturada inválida não executa tool; cascata revalida a resposta completa.
- Ferramenta com efeito não é repetida sem idempotência.
- Cancelamento encerra chamada e tools; timeout total inclui esperas.
- Streaming cancelado antes do primeiro fragmento pode seguir política de fallback; após fragmento emitido não reinicia automaticamente.
- Logs não contêm prompt, resposta sensível, segredo ou dado pessoal.

## 7. Estado e gates

Este documento especifica o contrato; não declara integração de runtime, provedor, streaming em produção, benchmark, evals ou fallback operacional. Não há provedor conectado nem chave configurada por esta tarefa. VTX-149 cobre medição/franquia; VTX-150 cobre privacidade; VTX-163 cobre evals de qualidade. A implementação futura depende dessas políticas e de aprovação específica antes de provedor novo, envio de dados, credencial ou plano pago. Qualquer custo, conta ou publicação permanece A2 do Samuel.

## 8. Fontes

- AI SDK, geração e streaming de texto: https://ai-sdk.dev/docs/ai-sdk-core/generating-text
- AI SDK, referência de `generateText` (`maxRetries`, `abortSignal`): https://ai-sdk.dev/docs/reference/ai-sdk-core/generate-text
- Ong et al., RouteLLM: Learning to Route LLMs with Preference Data (2024): https://arxiv.org/abs/2406.18665
- Chen, Zaharia e Zou, FrugalGPT (2023): https://arxiv.org/abs/2305.05176
- AWS Architecture Blog, Exponential Backoff and Jitter: https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/
- Limites de taxa: Anthropic https://docs.anthropic.com/en/api/rate-limits e OpenAI https://platform.openai.com/docs/guides/rate-limits
- MDN, Server-sent events: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events
