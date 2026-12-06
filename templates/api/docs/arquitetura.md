# Arquitetura — __NOME_DO_PROJETO__

Visão e decisões (Arquiteto). ADRs em [0000-modelo.md](adr/0000-modelo.md).

## Stack

- Node 24 + TypeScript strict, sem framework HTTP: o app é um *fetch handler* padrão Web (`(Request) => Promise<Response>`).
- Contrato em [`src/contrato/rotas.ts`](../src/contrato/rotas.ts): cada rota declara método, caminho, schemas Zod e handler. A mesma lista gera o [`openapi.json`](../openapi.json) (OpenAPI 3.1, `zod-openapi`) e alimenta o roteador (`src/http/app.ts`).
- Erros RFC 9457 (`application/problem+json`); 500 com `traceId` no log, sem detalhe na resposta.
- Autenticação ([`src/http/auth.ts`](../src/http/auth.ts)): toda rota exige o access token do Supabase (`Authorization: Bearer`), salvo `publica: true`. Assinatura pelo JWKS do projeto (`jose`), emissor `<SUPABASE_URL>/auth/v1`, audiência `authenticated`. Sem token ou token ruim → 401 com `WWW-Authenticate`; sessão anônima (`is_anonymous`) → 403, salvo `aceitaAnonimo: true`. Item de outro usuário → 404, como a RLS (não revela o id).
- CORS ([`src/http/cors.ts`](../src/http/cors.ts)) só para `CORS_ORIGENS`; rate limit ([`src/http/limite.ts`](../src/http/limite.ts)) por usuário em memória, por instância. Limite por IP e no login fica com o WAF gratuito da hospedagem.
- Testes: Vitest (comportamento) e teste de contrato (respostas reais validadas com Ajv contra o `openapi.json`).

## Onde roda (mesmo handler)

| Alvo | Como |
|---|---|
| Node (padrão) | `src/servidor.ts` (`npm run dev` / `npm start`) |
| Route Handler do Next | `export const GET = app.fetch; export const POST = app.fetch;` |
| Edge Function do Supabase | `Deno.serve(app.fetch)` (trocar `node:crypto` por `crypto` global, se preciso) |

Trocar de alvo, banco ou framework (ex.: Hono) é ADR.

## Pendências do template

Repositório Supabase/Postgres com RLS (`dono_id = auth.uid()`), logs pino com `trace_id`.
