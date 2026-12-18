# Template de repositório de cliente

> VTX-170 · Fase F6. Ponteiro para o template usado pelo bootstrap. O PRD e o plano de testes do cliente já trazem o bloco de história de usuário da [VTX-034](historia-de-usuario.md) (VTX-060). Os modelos separados de PRD, ADR, testes e runbook (VTX-033, 035 a 037) foram cancelados: o esqueleto basta. Os [relatórios](relatorios.md) são da operação da VTX e não vão para o cliente.

## Uso

```bash
scripts/bootstrap_projeto.sh [--tipo python|web|site|api] <nome> <destino>
# python (padrão): scripts/bootstrap_projeto.sh demo /tmp/demo
# web (Next.js):   scripts/bootstrap_projeto.sh --tipo web demo /tmp/demo
# site (estático): scripts/bootstrap_projeto.sh --tipo site demo /tmp/demo
# api (HTTP):      scripts/bootstrap_projeto.sh --tipo api demo /tmp/demo
```

- `--tipo python` (padrão) copia [`templates/projeto/`](../../templates/projeto/) e deixa um exemplo `hello` cujo [CI](../../templates/projeto/.github/workflows/ci.yml) roda lint (`compileall`), testes (`unittest`) e build, com `permissions: contents: read`.
- `--tipo web` copia [`templates/web-next/`](../../templates/web-next/) (Next.js, TypeScript, Tailwind, Zod, Vitest, cliente Supabase). O [CI](../../templates/web-next/.github/workflows/ci.yml) roda gitleaks e `npm ci && npm run lint && npm run typecheck && npm test && npm run build`, também com `permissions: contents: read`. O preview comercial fica documentado no runbook (Cloudflare Pages; Vercel Hobby não serve para uso comercial).
- `--tipo site` (VTX-201) copia [`templates/site/`](../../templates/site/): site/landing em Next.js 15 estático (`output: "export"`, gera `out/`), com landing, [formulário de contato](../../templates/site/app/contato/formulario.tsx) validado com Zod (envio para endpoint configurável; destino do dado pessoal é A2), [aviso de privacidade](../../templates/site/app/privacidade/page.tsx) (LGPD, modelo com lacunas), `robots.txt` e `sitemap.xml`. O [CI](../../templates/site/.github/workflows/ci.yml) roda gitleaks, lint, typecheck, test, build e Lighthouse local (`@lhci/cli`, ≥ 90 nas quatro categorias, sem upload). Deploy de preview não vem pronto: é A2, e o caminho (Cloudflare Pages servindo `out/`) está no runbook do template.
- `--tipo api` (VTX-202) copia [`templates/api/`](../../templates/api/): API HTTP em Node 24 + TypeScript, sem framework (fetch handler padrão Web, roda em Node, Route Handler do Next ou Edge Function). O contrato fica em [`src/contrato/rotas.ts`](../../templates/api/src/contrato/rotas.ts): schemas Zod validam a borda e geram o [`openapi.json`](../../templates/api/openapi.json) (OpenAPI 3.1, `zod-openapi`); erros RFC 9457; exemplo `itens` com idempotência e cursor. O [teste de contrato](../../templates/api/tests/contrato.test.ts) valida respostas reais contra o documento (Ajv). O [CI](../../templates/api/.github/workflows/ci.yml) roda gitleaks, lint, typecheck, test, `openapi:check`, build e `npm audit --omit=dev`. Recorte 2 (06/12/2026): JWT do Supabase verificado pelo JWKS com `jose` (401/403, rotas protegidas por padrão), itens isolados por usuário, CORS por lista de origens e rate limit por usuário (429). Banco real com RLS e logs pino ficam para o próximo recorte; publicar é A2.

O destino precisa ficar fora do vtx-core: destino dentro dele (inclusive por link simbólico) é recusado antes de criar ou copiar qualquer coisa. Como a cópia sai da árvore de trabalho do template, artefato só local não vaza para o cliente: `.git` aninhado, `.env` e variantes com valor local — inclusive `.envrc`, caixa alta (`.ENV`) e `*.env` (só `*.example` fica; `.npmrc` fica, pode ser configuração legítima de registro) —, `.venv`, arquivo especial (FIFO/socket) e link simbólico para fora do destino ou quebrado são removidos do projeto gerado, com aviso no caso do link; link interno válido fica. O nome do projeto começa com letra ou número.

## Ressincronizar (VTX-061)

Quando uma regra gerida (tokens/contexto, assuntos, stacks) ou o `.pre-commit-config.yaml` mudar no vtx-core, atualize os repositórios de cliente já criados com:

```bash
python scripts/sincronizar_regras.py --verificar <repo_do_cliente>  # só lista; sai com 1 se estiver desatualizado
python scripts/sincronizar_regras.py <repo_do_cliente>              # copia o que mudou
```

A lista dos arquivos geridos (`GERIDOS`, em [sincronizar_regras.py](../../scripts/sincronizar_regras.py)) é a mesma que o bootstrap usa, e o script não toca outros arquivos. Antes de escrever, ele recusa (código 2, sem escrita parcial) caminho gerido com link simbólico em qualquer componente — mesmo apontando para dentro do cliente, porque a cópia seguiria o link e sobrescreveria outro arquivo —, arquivo gerido com hardlink, diretório/FIFO no lugar do arquivo, componente pai que não é diretório, link simbólico no caminho de backup das divergências (`.vtx/backups/sincronizacao`, mesmo interno) ou arquivo/diretório gerido sem permissão de escrita; corrija o caminho no cliente e rode de novo. A mudança no cliente entra por PR revisado no repositório do cliente. As regras de `assuntos/` e `stacks/` entram na versão própria do cliente (VTX-236), cuja fonte fica em `templates/projeto/.cursor/rules/assuntos/` e `templates/projeto/.cursor/rules/stacks/`, sem caminhos do vtx-core; as da raiz mantêm os ponteiros para `knowledge/`.

## Artefatos

| Caminho no repositório do cliente | Dono |
|---|---|
| `docs/produto/PRD.md` | Produto |
| `docs/arquitetura.md`, `docs/adr/` | Arquiteto |
| `docs/plano.md` | Orquestrador |
| `testes/plano.md` | QA |
| `docs/runbook.md`, `.github/workflows/` | DevOps/SRE |
| `docs/memoria/` (memory bank, todos os tipos; VTX-189) | Quem muda o comportamento, no mesmo commit |

O bootstrap copia os modelos de `docs/memoria/` da fonte única [memoria-projeto](memoria-projeto/README.md) e escreve um README curto próprio do cliente. No vtx-core, os mesmos arquivos ficam dentro de `projects/<proj>/`. Regras do Cursor vêm de [templates/cursor](cursor/README.md) e a superfície VS Code/Copilot do cliente, de `templates/projeto/.github/` (VTX-242), sincronizada pelo mesmo `GERIDOS`.
