# Regras do Cursor (padrão VTX)

Base criada pelo Samuel em 20/10/2026. Todo repositório de projeto da VTX recebe na raiz:
- `.cursorignore` → raiz do repo.
- [`eficiencia-de-tokens.mdc`](../../../.cursor/rules/eficiencia-de-tokens.mdc) → `.cursor/rules/` (formato atual do Cursor; o `.cursorrules` na raiz é legado, mas o conteúdo é o mesmo).

Adaptações feitas pelo Sys (conservadoras): modo autônomo para as regras que pedem "pergunte/aguarde Ok"; `*.svg` liberado em projetos web; `.next/` incluído; exceção `!arquivo` para CSV/PDF que sejam insumo. Já aplicado no próprio vtx-core.

Em cada repositório de projeto também entram, sob demanda (não always-on):
- `docs/CODEBASE_MAP.md` — [mapa de codebase](../../engenharia/mapa-de-codebase.md).
- `docs/memoria/` — [memory bank](../memoria-projeto/README.md); o ponteiro vai no `AGENTS.md` ou numa regra curta.
- [`economia-de-contexto.mdc`](../../../.cursor/rules/economia-de-contexto.mdc) → `.cursor/rules/` (sob demanda, `alwaysApply: false`) — filtrar logs, rg em vez de ler arquivo, resumir JSON e diffs (VTX-133).

O repositório de cliente gerado pelo [template de projeto](../projeto.md) (`scripts/bootstrap_projeto.sh`) já recebe essas regras em `.cursor/rules/`.

A fonte única das regras de tokens/contexto é `.cursor/rules/` no vtx-core (VTX-188): esta pasta não guarda cópia, só o `.cursorignore` e este README. `scripts/bootstrap_projeto.sh` copia as duas regras da raiz para o repositório do cliente; `tests/test_bootstrap_projeto.py` confere que a cópia em `templates/projeto/.cursor/rules/` é igual à fonte e que nenhuma cópia volta para cá. Citações em crase nessas regras precisam existir também no projeto gerado.

## Regras por stack (VTX-138)

Em `.cursor/rules/stacks/`, todas sob demanda (`alwaysApply: false`, entram por glob): `comum.mdc` (forma, erros e fluxo para qualquer linguagem), `typescript.mdc`, `react.mdc`, `react-native.mdc` e `python.mdc`. Segurança, testes e APIs ficam nas regras por assunto em `.cursor/rules/assuntos/` (VTX-057/058), sem repetir aqui.

Base: [affaan-m/ECC](https://github.com/affaan-m/ECC/tree/90606c8) (MIT, Copyright (c) Affaan Mustafa), pin `90606c8`, pastas `rules/common` e `.cursor/rules`. As regras foram reescritas em pt-BR e ajustadas ao padrão VTX; nenhum trecho foi copiado literalmente. Ficaram fora: seleção de modelos de um fornecedor, envelope próprio de resposta de API (a VTX usa Problem Details), black/isort (a VTX usa ruff format), "clonar projeto-esqueleto" (o esqueleto é o `scripts/bootstrap_projeto.sh`) e hooks (VTX-139). React e React Native não existem no ECC e saíram de `knowledge/tecnologia/`. O bootstrap e a [ressincronização](../projeto.md#ressincronizar-vtx-061) (VTX-061) levam essas regras e as de `assuntos/` ao projeto do cliente na versão própria do cliente (VTX-236), cuja fonte fica em `templates/projeto/.cursor/rules/stacks/` e `templates/projeto/.cursor/rules/assuntos/`, sem caminhos do vtx-core; as da raiz mantêm os ponteiros para `knowledge/`. Limite conhecido: telas Expo em `app/**/*.tsx` casam com `react.mdc`, não com `react-native.mdc` (que entra por `app.json`, `eas.json`, `metro.config.*` e `apps/mobile/**`); por isso os itens exclusivos do Next em `react.mdc` estão marcados "Só Next".

## Hooks locais (VTX-139)

Os hooks mínimos de shell, leitura de arquivos e formatação estão em
[`hooks.md`](hooks.md), com configuração em `.cursor/hooks.json` e scripts
em `scripts/hooks/`. São guardrails locais, não sandbox; não instalam
dependências nem configuram o Cursor globalmente.
