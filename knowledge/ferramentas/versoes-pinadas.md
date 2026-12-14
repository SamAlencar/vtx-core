# Versões e documentação oficial pinadas por stack

**Baseline conferido em 2026-12-13.** Este documento registra o que os templates e manifests do repositório realmente declaram; não afirma que essas sejam as versões mais recentes do mercado.

## Regra de fonte de verdade

1. O manifesto (package.json ou pyproject.toml) declara o intervalo permitido ou a versão exata.
2. O lockfile registra a resolução exata de dependências npm. Instalações reproduzíveis usam npm ci, nunca npm install como atualização incidental.
3. O campo packageManager fixa a versão do npm; os templates Node usam Node 24.x.
4. Python não tem lockfile no pacote raiz: as dependências diretas estão fixadas com == no pyproject.toml, mas a versão de patch do interpretador não está fixada.
5. Atualização exige PR próprio, alteração coordenada de manifesto/lockfile/documento e CI verde. Consultar a documentação da versão instalada, não a página latest como prova de compatibilidade.

## Baseline dos templates Node

| Stack/template | Runtime e gerenciador | Manifesto (faixa declarada) | Resolução atual no lockfile |
|---|---|---|---|
| API | Node 24.x · npm 11.21.1 · lockfile v3 | jose ^6.3.1; pg ^8.23.1; pino ^10.4.0; Zod ^4.6.7; zod-openapi ^6.0.3; TypeScript ~6.0.3; Vitest ^5.1.2 | jose 6.3.1; pg 8.23.1; pino 10.4.0; Zod 4.6.7; zod-openapi 6.0.3; TypeScript 6.0.3; Vitest 5.1.2 |
| Web Next.js | Node 24.x · npm 11.21.1 · lockfile v3 | Next ^15.5.29; React/React DOM ^19.3.1; Supabase JS ^2.120.0; Zod ^4.6.7; TypeScript ^6.0.3; Playwright ^1.65.2; Vitest ^5.1.2 | Next 15.5.29; React/React DOM 19.3.1; Supabase JS 2.120.0; Zod 4.6.7; TypeScript 6.0.3; Playwright 1.65.2; Vitest 5.1.2 |
| Site | Node 24.x · npm 11.21.1 · lockfile v3 | Next ^15.5.29; React/React DOM ^19.3.1; Zod ^4.6.7; TypeScript ^6.0.3; Vitest ^5.1.1 | Next 15.5.29; React/React DOM 19.3.1; Zod 4.6.7; TypeScript 6.0.3; Vitest 5.1.2 |

Os três templates usam package-lock.json com lockfileVersion 3. API e Site foram alinhados ao mesmo packageManager npm@11.21.1 que já era declarado pelo template Web Next.js. A versão de Node continua como faixa major 24.x, não como patch exato.

## Python do vtx-core

Fonte: pyproject.toml.

- Interpretador: requires-python = ">=3.12"; o patch do Python não está fixado.
- Runtime: PyYAML 6.0.4, IfcOpenShell 0.9.0.post1, IfcTester 0.9.0 e jsonschema 4.26.0 (pins exatos ==).
- Desenvolvimento: Ruff 0.17.7, mypy 2.4.1 e types-jsonschema 4.26.0.20261006 (pins exatos).
- Não existe lockfile Python no pacote raiz nesta baseline. Portanto, a lista acima cobre dependências diretas, não uma resolução transitiva completa.

## Superfícies sem pin adotado

- **Expo / React Native:** não há template Expo/React Native nesta baseline; não declarar SDK ou versão adotada. Consultar a documentação oficial ao abrir uma tarefa específica.
- **MCP e ferramentas externas:** a versão/pin e a data de auditoria ficam no registro individual em knowledge/ferramentas/recursos.yaml; o catálogo não substitui a documentação oficial nem a revisão de segurança.

## Documentação oficial

- [Node.js](https://nodejs.org/docs/latest/api/) · [npm](https://docs.npmjs.com/)
- [Next.js](https://nextjs.org/docs) · [React](https://react.dev/learn) · [TypeScript](https://www.typescriptlang.org/docs/)
- [Zod](https://zod.dev/) · [Supabase JavaScript](https://supabase.com/docs/reference/javascript)
- [Playwright](https://playwright.dev/docs/intro) · [Vitest](https://vitest.dev/guide/)
- [Python](https://docs.python.org/3/) · [IfcOpenShell](https://docs.ifcopenshell.org/)

## Verificação

Execute python -m unittest tests.test_versoes_pinadas -v. Os testes comparam cada manifesto Node com o bloco raiz e as versões resolvidas do lockfile, verificam runtime/gerenciador e conferem os pins Python. Eles não consultam a internet nem afirmam que uma versão upstream continua sendo a mais recente.
