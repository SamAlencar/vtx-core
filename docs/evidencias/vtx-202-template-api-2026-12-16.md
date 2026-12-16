# VTX-202 — evidência do template de API

Data da inspeção: 2026-12-16. Base inspecionada e sincronizada: `main` em `b2c37ccc32cd49af365813b92363725ddd9430ff`.

## Critérios e evidências observadas

| Critério do backlog | Evidência no repositório |
|---|---|
| Template de API disponível pelo bootstrap | `scripts/bootstrap_projeto.sh` aceita `--tipo api`, resolve `templates/api`, copia o esqueleto e valida o projeto gerado com `scripts/validar_templates.py`. |
| OpenAPI gerado | `templates/api/src/contrato/openapi.ts` produz OpenAPI 3.1 a partir da tabela de rotas e schemas; `scripts/gerar-openapi.ts` gera ou verifica `openapi.json`. |
| Validação com Zod | `templates/api/src/contrato/schemas.ts` define schemas Zod para entrada, saída, parâmetros, paginação, idempotência e Problem Details. |
| Teste de contrato | `templates/api/tests/contrato.test.ts` compara o documento versionado com o gerado, valida OpenAPI com Swagger Parser e confronta respostas reais do app com os schemas via Ajv; cobre sucesso, autenticação, validação, idempotência e erros HTTP. |
| Persistência Postgres/Supabase com RLS (recorte 3) | `supabase/migrations/20261211010000_itens.sql` liga e força RLS com políticas por dono; `src/itens/repositorio-postgres.ts` roda cada operação em transação com `set local role authenticated`; `scripts/teste-postgres.sh` é a prova ao vivo local. |
| Logs estruturados (recorte 3) | `src/log.ts` usa pino, uma linha JSON por requisição com `trace_id` e redact de campos sensíveis; `tests/log.test.ts` cobre o formato. |
| CI do template e do projeto gerado | `.github/workflows/testes.yml` contém jobs `api` e `api-gerado`; ambos executam lint, typecheck, testes, `openapi:check` e build. O job gerado chama `scripts/bootstrap_projeto.sh --tipo api`; também há auditoria npm do diretório. |

## Estado desta entrega

A implementação já estava presente na main, entregue nos três recortes registrados nos diários: recorte 1 no PR #58 (05/12/2026, contrato/OpenAPI/Zod/bootstrap), recorte 2 no PR #70 (06/12/2026, autenticação JWT, CORS e rate limit) e recorte 3 no PR #86 (mesclado em 11/12/2026, squash `280085a`, CI 22/22, prova ao vivo 7/7 em Postgres 17: repositório Postgres/Supabase com RLS e logs pino). O diário de 11/12 já registrava a VTX-202 como `concluído`, com o aceite do mestre atendido; o que faltava era reconciliar o mestre, que seguia `a fazer`. Este pacote faz essa reconciliação (mestre e diário de 16/12 como `concluído`, tamanho G pelos três recortes) e torna explícito o mapeamento entre o aceite e os arquivos/gates existentes. Nenhum comportamento do template foi alterado. Publicar segue A2 e não faz parte da tarefa.

## Limites

- Não foram usados segredos, credenciais, serviços externos ou dados pessoais.
- A inspeção comprova a presença e o encadeamento dos arquivos e comandos, não uma execução local.
- Não houve publicação, deploy, merge ou alteração de política.
