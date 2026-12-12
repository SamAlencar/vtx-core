---
name: "stack-typescript"
description: "TypeScript (adaptado do ECC ao padrão VTX) — VTX-138, versão do cliente VTX-236 — espelho Copilot do cliente"
applyTo: "**/*.ts,**/*.tsx,**/*.mts,**/*.cts"
---

# TypeScript

Estende `.github/instructions/comum.mdc`. Regra específica deste projeto vale por cima desta.

- `strict: true`; nada de `any` (use `unknown` e estreite) nem `as` para calar o compilador.
- Tipo exportado na fronteira do módulo; o tipo de dado externo vem do schema Zod (`z.infer`), não é escrito à mão em paralelo.
- Atualização sem mutação com espalhamento (`{ ...obj, campo }`, `[...lista, item]`); `readonly` em parâmetros que não mudam.
- `await` dentro de `try` e `catch` só onde há o que fazer com o erro; promessa nunca solta (ESLint `no-floating-promises` quando houver).
- Erro de API em Problem Details (RFC 9457) e lista como `{ itens, proximoCursor }`; não use envelope próprio de sucesso/erro.
- Sem `console.log` em código de produção: use o logger do projeto sem segredo nem dado pessoal.
- Import direto do módulo, sem arquivo barril; respeite a fronteira de camadas do ESLint quando houver (`no-restricted-imports`).
