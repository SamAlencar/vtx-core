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

500 traz `traceId` na resposta; procurar o mesmo `traceId` no log (JSON em stderr). O log não leva corpo de requisição. SEV1/SEV2 geram postmortem curto em `docs/postmortems/AAAA-MM-DD-titulo.md` (criar a pasta no primeiro).

## Dependências

`npm audit --omit=dev` sem alerta antes de cada entrega, ou alerta registrado aqui com motivo e prazo.
