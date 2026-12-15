# VTX-148 — roteamento de modelos e orquestração (14/12/2026)

## Escopo entregue neste incremento

- `templates/web-next/src/agentes/harness/roteamento.ts` contém `rotearModelo`, função pura e independente de SDK/provedor.
- Pedidos estruturados com no máximo uma tool e abaixo do limiar configurado seguem para classe pequena; pedidos não estruturados, longos, com várias tools, raciocínio em etapas, saída complexa ou fora do limiar seguem para classe grande.
- A função retorna classe, referência de modelo, orçamento máximo de saída e motivo. Não instancia cliente, não chama rede, não escolhe fallback e não infere autorização.
- `tests/unit/roteamento.test.ts` cobre decisão simples, fronteira exclusiva, critérios conservadores, configuração e rejeição de métricas/configurações inválidas.
- O teste documental `tests/test_orquestracao_llm_doc.py` verifica o vínculo entre guia e função executável.

## Limites preservados

- O harness existente continua usando `generateText`; não há streaming operacional demonstrado por este PR.
- Não foi conectado provedor, conta, chave ou serviço externo. Não há benchmark de latência, custo, qualidade ou tokens.
- Fallback continua separado: só pode ser injetado pelo chamador após autorização explícita para a mesma classe de dados, região, retenção e orçamento.
- A política de roteamento é heurística configurável, não promessa de economia ou qualidade. Caracteres não são tokens.

## Validação

A validação local não foi executada neste ambiente porque o clone do repositório não pôde resolver `github.com`. A suíte Vitest, typecheck/build e teste documental ficam cobertos pelo CI do PR; os resultados só serão registrados após execução na HEAD exata. O job oficial `qualidade` deve regenerar/verificar o ROADMAP; não houve edição manual do ROADMAP.

VTX-148 permanece em andamento até CI integral verde e revisão independente na HEAD exata.

## Incremento adicional — contrato de streaming textual seguro

- `templates/web-next/src/agentes/harness/streaming-seguro.ts` define `iterarTextoSeguro`, adaptador puro de `AsyncIterable<string>`: preserva ordem, ignora fragmentos vazios e rejeita valores não textuais.
- O cancelamento é observado em fronteiras de fragmentos e lança `StreamingInterrompidoError` com `chunksEmitidos`; isso permite ao consumidor distinguir resposta completa de parcial/incompleta.
- O contrato não aceita tool calls, não executa efeitos e não concatena fallback/retry. Após primeira emissão, falha/cancelamento exige encerrar a resposta incompleta.
- `templates/web-next/tests/unit/streaming-seguro.test.ts` cobre ordem, fragmentos vazios, cancelamento antes/depois da primeira emissão e rejeição de valor não textual.
- Limite explícito: o harness ainda usa `generateText`; não foi integrado `streamText`, rota SSE, cliente ou provedor. O cancelamento é observado na próxima fronteira de fragmento, não interrompe uma fonte bloqueada que não produza novo fragmento. Não há teste de rede, provedor ou runtime.
- Validação local não executada: checkout sem DNS. Vitest/typecheck/lint/build ficam para CI nesta PR; registrar somente resultados efetivos na HEAD exata.
