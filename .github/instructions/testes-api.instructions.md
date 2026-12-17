---
name: "testes-api"
description: "Testes e APIs (contrato, autorização, erros, regressão) — VTX-057 — espelho Copilot VTX-238"
applyTo: "**/tests/**,**/testes/**,**/__tests__/**,**/e2e/**,**/*.test.ts,**/*.test.tsx,**/*.test.js,**/*.test.jsx,**/*.test.mjs,**/*.test.cjs,**/*.test.mts,**/*.test.cts,**/*.spec.ts,**/*.spec.tsx,**/*.spec.js,**/*.spec.jsx,**/*.spec.mjs,**/*.spec.cjs,**/*.spec.mts,**/*.spec.cts,**/test_*.py,**/*_test.py,**/conftest.py,**/app/api/**,**/route.ts,**/route.js,**/src/http/**,**/lib/http/**,**/src/contrato/**,**/*openapi*"
---

# Testes e APIs

Aplique ao escrever ou mudar teste, rota de API ou contrato. Resumo dos checklists; o detalhe está em `knowledge/engenharia/testes-e-qualidade.md`, `knowledge/tecnologia/design-de-apis.md` e `knowledge/seguranca/desenvolvimento-seguro.md`. No template web, `.github/instructions/ do template web, quando existir` vale por cima desta.

## Testes

- Cada critério de aceite tem teste; regra nova nasce com TDD: rode e veja falhar antes de implementar.
- Defeito corrigido vem com teste de regressão que falha sem a correção.
- Integração usa banco real local (Postgres), não mock do banco. E2E só nos fluxos críticos.
- Asserção forte: verifique o valor, não só que "não deu erro". Cobertura ≥ 80 % nos módulos de regra.
- Teste instável não é ignorado em silêncio: vira issue. Teste não chama serviço pago nem rede externa.
- Sem segredo ou dado pessoal real em fixture; use dado fictício e monte em tempo de execução qualquer valor sintético com formato de credencial, nunca como literal (o scanner de segredos varre o histórico inteiro).

## APIs

- Contrato primeiro: schema de entrada e de saída (Zod), status e exemplo; OpenAPI gerado do schema.
- Valide na borda: 400 para corpo malformado, 422 para campo inválido, erro em Problem Details (RFC 9457), sem stack trace.
- Autorize no servidor (dono ou papel), nunca no cliente. Teste negativo obrigatório: usuário A tentando ler dado de B (403/404).
- RLS ligado em tabela exposta; `service_role` só no servidor. SQL só parametrizado.
- POST sensível idempotente; lista paginada por cursor com limite máximo; rate limit e CORS nas rotas públicas.
- Mudança só aditiva; quebra de contrato vira versão nova com prazo de desativação.
- Testes mínimos por endpoint: contrato (saída valida no schema), caso feliz, 401/403, 422 e repetição idempotente.
- 500 logado com `trace_id`, sem segredo nem dado pessoal no log.
