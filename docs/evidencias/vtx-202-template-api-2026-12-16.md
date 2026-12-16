# VTX-202 — evidência do template de API

Data da inspeção: 2026-12-16. Base inspecionada e sincronizada: `main` em `b2c37ccc32cd49af365813b92363725ddd9430ff`.

## Critérios e evidências observadas

| Critério do backlog | Evidência no repositório |
|---|---|
| Template de API disponível pelo bootstrap | `scripts/bootstrap_projeto.sh` aceita `--tipo api`, resolve `templates/api`, copia o esqueleto e valida o projeto gerado com `scripts/validar_templates.py`. |
| OpenAPI gerado | `templates/api/src/contrato/openapi.ts` produz OpenAPI 3.1 a partir da tabela de rotas e schemas; `scripts/gerar-openapi.ts` gera ou verifica `openapi.json`. |
| Validação com Zod | `templates/api/src/contrato/schemas.ts` define schemas Zod para entrada, saída, parâmetros, paginação, idempotência e Problem Details. |
| Teste de contrato | `templates/api/tests/contrato.test.ts` compara o documento versionado com o gerado, valida OpenAPI com Swagger Parser e confronta respostas reais do app com os schemas via Ajv; cobre sucesso, autenticação, validação, idempotência e erros HTTP. |
| CI do template e do projeto gerado | `.github/workflows/testes.yml` contém jobs `api` e `api-gerado`; ambos executam lint, typecheck, testes, `openapi:check` e build. O job gerado chama `scripts/bootstrap_projeto.sh --tipo api`; também há auditoria npm do diretório. |

## Estado desta entrega

A implementação já estava presente na main; este pacote registra a verificação documental e torna explícito o mapeamento entre o aceite da VTX-202 e os arquivos/gates existentes. Nenhum comportamento do template foi alterado.

A inspeção pelo conector GitHub não executa comandos localmente. Na HEAD anterior `d62a30a593e6eef63a422e035fbac9ee1739efad`, os 19/19 checks reportaram sucesso; esse resultado não substitui a CI após sincronização. A nova execução na HEAD sincronizada é o gate para confirmar lint, tipos, testes, OpenAPI, build e projeto gerado. A tarefa permanece `em andamento` até a CI concluir e a revisão independente emitir veredito na HEAD exata.

## Limites

- Não foram usados segredos, credenciais, serviços externos ou dados pessoais.
- A inspeção comprova a presença e o encadeamento dos arquivos e comandos, não uma execução local.
- Não houve publicação, deploy, merge ou alteração de política.
