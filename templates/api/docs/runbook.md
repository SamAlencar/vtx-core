# Runbook — __NOME_DO_PROJETO__

Operação da API (DevOps/SRE).

## Rodar

- Local: `npm run dev` (porta `PORT`, padrão 3000). Produção: `npm run build && npm start`.
- Exige `SUPABASE_URL` (ver `.env.example`); sem ela o processo sai com código 1 (`src/config.ts`). `AUTH_DESATIVADA=1` só vale com `HOST` em loopback e fora de `NODE_ENV=production`. `PORT` e `LIMITE_POR_MINUTO` inválidos também impedem a subida (falha fechada).
- Falha ao baixar o JWKS do Supabase vira 500 com `traceId` (não 401); conferir rede e se o projeto usa chaves assimétricas (o JWKS vem vazio com o segredo legado).
- Saúde: `GET /v1/saude` → 200 `{"status":"ok"}` sem autenticação. Contrato: `GET /openapi.json`.

## Contrato

- Mudou rota ou schema: `npm run openapi:gerar` e commitar o `openapi.json` no mesmo PR. O CI roda `openapi:check` e o teste de contrato.
- Só mudança aditiva (campo novo opcional). Quebra → `/v2` com prazo de desativação.

## Publicar

Preview e produção são A2 (Samuel): hospedagem, custo e quem recebe dado pessoal. Nada é publicado por este template.

## Proteção

- CORS: só as origens de `CORS_ORIGENS`. Rate limit: `LIMITE_POR_MINUTO` por usuário, em memória e por instância; 429 traz `Retry-After`.
- Com mais de uma instância ou em serverless, o contador não é global: ligue a regra de rate limit gratuita do WAF da hospedagem (por IP, inclusive no login).

## Incidentes

500 traz `traceId` na resposta; toda resposta traz `x-trace-id`. Procurar o mesmo valor em `trace_id` no log (JSON do pino em stdout, uma linha por requisição). O log não leva corpo de requisição, query string nem Authorization.
- Banco: aplique `supabase/migrations/*.sql` no projeto (SQL editor ou CLI do Supabase) antes de ligar `DATABASE_URL`. Erro de conexão ou de permissão no banco vira 500 com `traceId`; confira `DATABASE_URL`, se o papel é membro de `authenticated` e se a migração foi aplicada. `permission denied for table itens` indica papel de login sem `grant authenticated`. SEV1/SEV2 geram postmortem curto em `docs/postmortems/AAAA-MM-DD-titulo.md` (criar a pasta no primeiro).

## Dependências

`npm audit --omit=dev` sem alerta antes de cada entrega, ou alerta registrado aqui com motivo e prazo.

## Contrato de qualidade VTX

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: nao_aplicavel
justificativa: "Operação ainda não iniciada; instruções serão revistas antes do go-live."
responsavel: "DevOps/SRE"
evidencia: "Critérios de ativação e operação serão conferidos no primeiro go-live."
gate: "Revisar e aprovar o runbook antes de habilitar ambiente operacional."
-->
