# __NOME_DO_PROJETO__

API HTTP gerada pelo template de API da VTX (`scripts/bootstrap_projeto.sh --tipo api`).

- Node 24, TypeScript strict, Zod 4 na borda, OpenAPI 3.1 gerado do Zod (`zod-openapi`).
- Sem framework HTTP: o app é um fetch handler padrão Web; roda no Node, num Route Handler do Next ou numa Edge Function (ver [arquitetura](docs/arquitetura.md)).
- Exemplo `itens`: `GET /v1/saude`, `POST /v1/itens` (idempotente com `Idempotency-Key`), `GET /v1/itens` (cursor), `GET /v1/itens/{id}`.

## Comandos

```bash
npm ci
npm run dev            # http://127.0.0.1:3000/v1/saude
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
| Dados (troque a memória por Supabase) | `src/itens/repositorio.ts` |

Agentes: leia [AGENTS.md](AGENTS.md).
