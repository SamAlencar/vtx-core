# Runbook — __NOME_DO_PROJETO__

Operação da API (DevOps/SRE).

## Rodar

- Local: `npm run dev` (porta `PORT`, padrão 3000). Produção: `npm run build && npm start`.
- Saúde: `GET /v1/saude` → 200 `{"status":"ok"}` sem autenticação. Contrato: `GET /openapi.json`.

## Contrato

- Mudou rota ou schema: `npm run openapi:gerar` e commitar o `openapi.json` no mesmo PR. O CI roda `openapi:check` e o teste de contrato.
- Só mudança aditiva (campo novo opcional). Quebra → `/v2` com prazo de desativação.

## Publicar

Preview e produção são A2 (Samuel): hospedagem, custo e quem recebe dado pessoal. Nada é publicado por este template.

## Incidentes

500 traz `traceId` na resposta; procurar o mesmo `traceId` no log (JSON em stderr). O log não leva corpo de requisição. SEV1/SEV2 geram postmortem curto em `docs/postmortems/AAAA-MM-DD-titulo.md` (criar a pasta no primeiro).

## Dependências

`npm audit --omit=dev` sem alerta antes de cada entrega, ou alerta registrado aqui com motivo e prazo.
