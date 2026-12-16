# Versões e documentação oficial pinadas por stack

**Baseline conferido em 2026-12-15** contra a `main` vigente. Este documento registra o que os templates e manifests do repositório realmente declaram; não afirma que essas sejam as versões mais recentes do mercado. A tabela de cada template lista **todas** as dependências diretas do manifesto com a resolução do lockfile, e `tests/test_versoes_pinadas.py` deriva a expectativa dos próprios manifests: a tabela de cada template é comparada exatamente com o manifesto e o lockfile daquele template, de modo que dependência direta ausente, linha obsoleta ou duplicada quebra o teste.

## Regra de fonte de verdade

1. O manifesto (package.json ou pyproject.toml) declara o intervalo permitido ou a versão exata.
2. O lockfile registra a resolução exata de dependências npm. Instalações reproduzíveis usam npm ci, nunca npm install como atualização incidental.
3. O campo packageManager fixa a versão do npm; os templates Node usam Node 24.x.
4. Python usa pyproject.toml para pins diretos e uv.lock para congelar a resolução das dependências de runtime e desenvolvimento, com hashes SHA-256. A versão de patch do interpretador não está fixada. Os requisitos PEP 517 de [build-system] não são cobertos por uv.lock.
5. Atualização exige PR próprio, alteração coordenada de manifesto/lockfile/documento e CI verde. Consultar a documentação da versão instalada, não a página latest como prova de compatibilidade.

## Baseline dos templates Node

Os três templates declaram Node 24.x (`engines.node`), `packageManager: npm@11.21.1` e `package-lock.json` com lockfileVersion 3. A versão de Node continua como faixa major 24.x, não como patch exato; o CI instala Node 24 para os três templates. Divergência conhecida e intencional nesta baseline: o template Site já está em Next 16.5.1, enquanto o Web Next.js permanece em Next 15.5.29 (o salto major do Web Next.js é trabalho próprio, com migração por template e CI verde, não uma atualização incidental desta baseline).

### API (`templates/api`)

| Dependência | Tipo | Faixa declarada | Resolução no lockfile |
|---|---|---|---|
| jose | runtime | ^6.3.1 | 6.3.1 |
| pg | runtime | ^8.23.1 | 8.23.1 |
| pino | runtime | ^10.4.0 | 10.4.0 |
| zod | runtime | ^4.6.7 | 4.6.7 |
| zod-openapi | runtime | ^6.0.3 | 6.0.3 |
| @apidevtools/swagger-parser | dev | ^13.1.0 | 13.1.0 |
| @eslint/js | dev | ^10.0.1 | 10.0.1 |
| @types/node | dev | ^26.6.12 | 26.6.12 |
| @types/pg | dev | ^8.23.1 | 8.23.1 |
| ajv | dev | ^8.20.0 | 8.20.0 |
| ajv-formats | dev | ^3.0.1 | 3.0.1 |
| eslint | dev | ^10.16.0 | 10.16.0 |
| globals | dev | ^17.15.0 | 17.15.0 |
| typescript | dev | ~6.0.3 | 6.0.3 |
| typescript-eslint | dev | ^8.75.0 | 8.75.0 |
| vitest | dev | ^5.1.2 | 5.1.2 |

### Web Next.js (`templates/web-next`)

| Dependência | Tipo | Faixa declarada | Resolução no lockfile |
|---|---|---|---|
| @supabase/supabase-js | runtime | ^2.120.0 | 2.120.0 |
| ai | runtime | ^7.1.4 | 7.1.4 |
| next | runtime | ^15.5.29 | 15.5.29 |
| react | runtime | ^19.3.1 | 19.3.1 |
| react-dom | runtime | ^19.3.1 | 19.3.1 |
| server-only | runtime | ^0.0.1 | 0.0.1 |
| zod | runtime | ^4.6.7 | 4.6.7 |
| @eslint/eslintrc | dev | ^3.3.7 | 3.3.7 |
| @playwright/test | dev | ^1.66.0 | 1.66.0 |
| @types/node | dev | ^26.6.12 | 26.6.12 |
| @types/react | dev | ^19.3.3 | 19.3.3 |
| @types/react-dom | dev | ^19.3.0 | 19.3.0 |
| autoprefixer | dev | ^10.7.1 | 10.7.1 |
| eslint | dev | ^9.39.5 | 9.39.5 |
| eslint-config-next | dev | ^15.5.29 | 15.5.29 |
| postcss | dev | ^8.5.34 | 8.5.34 |
| tailwindcss | dev | ^3.4.19 | 3.4.19 |
| typescript | dev | ^6.0.3 | 6.0.3 |
| vitest | dev | ^5.1.2 | 5.1.2 |

### Site (`templates/site`)

| Dependência | Tipo | Faixa declarada | Resolução no lockfile |
|---|---|---|---|
| next | runtime | ^16.5.1 | 16.5.1 |
| react | runtime | ^19.3.1 | 19.3.1 |
| react-dom | runtime | ^19.3.1 | 19.3.1 |
| zod | runtime | ^4.6.7 | 4.6.7 |
| @lhci/cli | dev | ^0.17.0 | 0.17.0 |
| @types/node | dev | ^26.6.12 | 26.6.12 |
| @types/react | dev | ^19.3.1 | 19.3.3 |
| @types/react-dom | dev | ^19.3.0 | 19.3.0 |
| autoprefixer | dev | ^10.7.0 | 10.7.1 |
| eslint | dev | ^10.16.0 | 10.16.0 |
| eslint-config-next | dev | ^16.5.1 | 16.5.1 |
| postcss | dev | ^8.5.33 | 8.5.34 |
| tailwindcss | dev | ^3.4.19 | 3.4.19 |
| typescript | dev | ^6.0.3 | 6.0.3 |
| vitest | dev | ^5.1.1 | 5.1.2 |

## Python do vtx-core

Fonte: pyproject.toml.

- Interpretador: requires-python = ">=3.12"; o patch do Python não está fixado.
- Runtime: PyYAML 6.0.4, IfcOpenShell 0.9.0.post1, IfcTester 0.9.0 e jsonschema 4.26.0 (pins exatos ==).
- Desenvolvimento: Ruff 0.17.7, mypy 2.4.1, types-jsonschema 4.26.0.20261006 e coverage 7.18.0 (pins exatos).
- O uv.lock congela a resolução transitiva e os hashes SHA-256 das dependências de runtime e desenvolvimento, sem alterar os pins diretos do pyproject.toml.
- CI usa uv sync --locked --extra dev para rejeitar divergência entre manifesto e lockfile; uv run --locked executa testes e validadores Python no ambiente sincronizado. Dependabot usa o ecossistema uv para atualizar o lockfile junto ao manifesto.
- **Limite conhecido — backend de build PEP 517:** pyproject.toml declara setuptools>=68 em [build-system]. O uv.lock não inclui requisitos de build-system; durante a construção/instalação, o frontend PEP 517 cria ambiente isolado e resolve o setuptools dentro dessa faixa. Portanto, a versão efetiva do backend de build não é reproduzida pelo uv.lock. Esse limite é intencionalmente explícito e coberto por teste de contrato; não se afirma que o lockfile congele o ambiente de build.
- **Limite conhecido — pre-commit:** a validação do hook permanece fora do uv.lock. O CLI é instalado com versão direta pinada (pre-commit==4.7.0), mas suas dependências transitivas e os ambientes dos hooks são gerenciados pelo próprio pre-commit e não são cobertos pelo lockfile Python.

## Superfícies sem pin adotado

- **Expo / React Native:** não há template Expo/React Native nesta baseline; não declarar SDK ou versão adotada. Consultar a documentação oficial ao abrir uma tarefa específica.
- **MCP e ferramentas externas:** a versão/pin e a data de auditoria ficam no registro individual em knowledge/ferramentas/recursos.yaml; o catálogo não substitui a documentação oficial nem a revisão de segurança.

## Documentação oficial

- [Node.js](https://nodejs.org/docs/latest/api/) · [npm](https://docs.npmjs.com/)
- [Next.js](https://nextjs.org/docs) · [React](https://react.dev/learn) · [TypeScript](https://www.typescriptlang.org/docs/)
- [Zod](https://zod.dev/) · [Supabase JavaScript](https://supabase.com/docs/reference/javascript)
- [Playwright](https://playwright.dev/docs/intro) · [Vitest](https://vitest.dev/guide/)
- [Python](https://docs.python.org/3/) · [IfcOpenShell](https://docs.ifcopenshell.org/)
- [uv](https://docs.astral.sh/uv/) · [pre-commit](https://pre-commit.com/)

## Verificação

Execute uv lock --check e uv sync --locked --extra dev. Para a verificação local do catálogo, execute uv run --locked python -m unittest tests.test_versoes_pinadas -v. Os testes comparam manifestos Node, exigem que a tabela de cada template liste exatamente as dependências diretas dele (nome, tipo, faixa e resolução, sem linha obsoleta ou duplicada), que os pins diretos Python do manifesto constem neste documento e que os links oficiais estejam presentes; verificam ainda hashes SHA-256, comandos Python lockados no CI, ecossistema uv do Dependabot, os limites conhecidos de build-system e pre-commit, instalação pip sem versões livres e ausência de template Expo/React Native. Eles não consultam a internet nem afirmam que uma versão upstream continua sendo a mais recente.
