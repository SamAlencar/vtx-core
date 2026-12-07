# __NOME_DO_PROJETO__

API HTTP gerada pelo template de API da VTX (`scripts/bootstrap_projeto.sh --tipo api`).

- Node 24, TypeScript strict, Zod 4 na borda, OpenAPI 3.1 gerado do Zod (`zod-openapi`).
- Sem framework HTTP: o app é um fetch handler padrão Web; roda no Node, num Route Handler do Next ou numa Edge Function (ver [arquitetura](docs/arquitetura.md)).
- Exemplo `itens`: `GET /v1/saude` (pública), `POST /v1/itens` (idempotente com `Idempotency-Key`), `GET /v1/itens` (cursor), `GET /v1/itens/{id}`; cada usuário só vê os seus.
- Autenticação pelo access token do Supabase (JWT verificado pelo JWKS, `jose`); CORS por lista de origens; rate limit por usuário. Configure `SUPABASE_URL` (ver `.env.example`).

## Comandos

```bash
npm ci
AUTH_DESATIVADA=1 npm run dev   # só local; com Supabase: SUPABASE_URL=... npm run dev
npm run lint
npm run typecheck
npm test               # comportamento + teste de contrato
npm run openapi:gerar  # atualiza openapi.json (commitar)
npm run openapi:check  # falha se openapi.json estiver desatualizado
npm run build && npm start
```

## Onde mexer

| O quê | Arquivo |
|---|---|
| Schemas (entrada/saída) | `src/contrato/schemas.ts` |
| Rotas e handlers | `src/contrato/rotas.ts` |
| Roteador, erros, limite de corpo | `src/http/` |
| Autenticação, CORS, rate limit | `src/http/auth.ts`, `cors.ts`, `limite.ts` |
| Dados (troque a memória por Supabase) | `src/itens/repositorio.ts` |

Agentes: leia [AGENTS.md](AGENTS.md).

## Hook de segredos

Instale uma vez: `pip install pre-commit && pre-commit install`. O hook roda [gitleaks](https://github.com/gitleaks/gitleaks) 8.30.1 antes de cada commit (`.pre-commit-config.yaml`). Não use `--no-verify`.
