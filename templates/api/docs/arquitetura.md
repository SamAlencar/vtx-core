# Arquitetura — __NOME_DO_PROJETO__

Visão e decisões (Arquiteto). ADRs em [0000-modelo.md](adr/0000-modelo.md).

## Stack

- Node 24 + TypeScript strict, sem framework HTTP: o app é um *fetch handler* padrão Web (`(Request) => Promise<Response>`).
- Contrato em [`src/contrato/rotas.ts`](../src/contrato/rotas.ts): cada rota declara método, caminho, schemas Zod e handler. A mesma lista gera o [`openapi.json`](../openapi.json) (OpenAPI 3.1, `zod-openapi`) e alimenta o roteador (`src/http/app.ts`).
- Erros RFC 9457 (`application/problem+json`); 500 com `traceId` no log, sem detalhe na resposta.
- Testes: Vitest (comportamento) e teste de contrato (respostas reais validadas com Ajv contra o `openapi.json`).

## Onde roda (mesmo handler)

| Alvo | Como |
|---|---|
| Node (padrão) | `src/servidor.ts` (`npm run dev` / `npm start`) |
| Route Handler do Next | `export const GET = app.fetch; export const POST = app.fetch;` |
| Edge Function do Supabase | `Deno.serve(app.fetch)` (trocar `node:crypto` por `crypto` global, se preciso) |

Trocar de alvo, banco ou framework (ex.: Hono) é ADR.

## Pendências do template (recorte 2)

Autenticação (JWT do Supabase → 401/403), rate limit e CORS por domínio, repositório Supabase/Postgres com RLS, logs pino com `trace_id`.
