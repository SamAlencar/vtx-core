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

## Persistência (VTX-202 recorte 3)

- Com `DATABASE_URL`, `src/servidor.ts` usa `RepositorioItensPostgres` (`src/itens/repositorio-postgres.ts`, driver `pg`); sem ela, memória.
- Migração [`supabase/migrations/20261211010000_itens.sql`](../supabase/migrations/20261211010000_itens.sql): `public.itens` e `public.itens_idempotencia`, RLS ligada e forçada, políticas por operação só para `authenticated` com `dono_id = (select auth.uid())`; `anon` e `public` sem acesso; `authenticated` só lê e insere.
- Cada operação roda numa transação com `set local role authenticated` e `request.jwt.claims` com o `sub` do JWT já validado, então a RLS vale no banco. As consultas também filtram por `dono_id`.
- O papel de login deve ser membro de `authenticated`, `noinherit`, sem BYPASSRLS e sem ser dono das tabelas. Não use `service_role` nem `postgres`: eles ignoram a RLS e, se algum caminho esquecer o `set local role`, vazariam dados entre usuários.
- Idempotência: a chave fica em `itens_idempotencia`, por dono; criações simultâneas com a mesma chave são serializadas por `pg_advisory_xact_lock`.
- Cursor: codifica a coluna `ordem` (ordem de criação), opaco como antes.

## Logs (VTX-202 recorte 3)

- `src/log.ts` (pino): JSON com `level`, `ts`, `service`, `env`; uma linha por requisição com `trace_id`, método, caminho sem query, status, `duracao_ms` e `user_ref` (id do usuário). O `trace_id` volta no cabeçalho `x-trace-id` e, no 500, no corpo (`traceId`). `traceparent` válido é reaproveitado.
- `redact` cobre `authorization`, `cookie`, senha, CPF, e-mail e token. Corpo da requisição nunca é registrado. Nível por `LOG_LEVEL`.

## Pendências do template

Nenhuma de código. Publicar (preview ou produção) é A2.

## Contrato de qualidade VTX

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: aplicavel
responsavel: "Arquiteto"
evidencia: "Diagrama e decisões registrados neste documento e nos ADRs."
gate: "Revisão de arquitetura antes da primeira implementação."
-->
