# VTX-276 — evidência de fechamento das versões pinadas por stack

- Data: 2026-12-15
- Base: main `d2fd752b9558dc1e78a2a2131ee67c06f3a6cc61`
- Entregável: `knowledge/ferramentas/versoes-pinadas.md`

## O que estava aberto

A baseline anterior (2026-12-13, PR #273) estava desatualizada contra a main vigente: o template Site já estava em Next 16.5.1 (documento dizia 15.5.29), o Playwright do Web Next.js já era 1.66.0 (documento dizia 1.65.2) e várias dependências diretas novas (por exemplo `ai` 7.1.4, `eslint` 10.16.0 na API, `@lhci/cli` 0.17.0 no Site) não constavam, porque a tabela antiga listava só um subconjunto e o teste só conferia trechos fixos. A tarefa seguia `em andamento` aguardando revisão independente e avaliação dos limites parciais.

## Aceite e evidência

| Critério | Evidência |
|---|---|
| Pacote de contexto gerado com critério explícito | VTX-276 classificada `médio` em `scripts/pacote_contexto.py` e na matriz de capacidade, com justificativa alinhada entre código, documento e testes (evidência da VTX-271) |
| Baseline Node/npm de API, Web Next e Site | Documento atualizado em 2026-12-15: Node 24.x, `packageManager npm@11.21.1`, lockfileVersion 3 e tabela completa de dependências diretas (faixa declarada e resolução do lockfile) dos três templates; divergência Site Next 16.5.1 × Web Next.js Next 15.5.29 nomeada como intencional, salto major do Web Next.js é migração própria |
| Pins diretos Python | pyproject.toml com pins exatos de runtime e desenvolvimento listados no documento; teste confere manifesto × `PYTHON_PINS` × uv.lock |
| uv.lock com transitivas e hashes SHA-256 | Teste exige artefato com hash `sha256:` para todo pacote de registry do uv.lock e `requires-python` igual ao manifesto |
| CI e Dependabot sincronizados | Teste confere `uv sync --locked --extra dev`, `uv run --locked` nos validadores, ecossistema `uv` no Dependabot (sem `pip`) e instalação pip só com pin exato |
| Links oficiais | Seção de documentação oficial do documento (Node, npm, Next, React, TypeScript, Zod, Supabase JS, Playwright, Vitest, Python, IfcOpenShell, uv, pre-commit); teste confere os links âncora |
| Limites conhecidos sem afirmar cobertura inexistente | Expo/React Native sem template; backend PEP 517 `setuptools>=68` fora do uv.lock (ambiente isolado); pre-commit==4.7.0 com transitivas/ambientes de hooks fora do lock; patch de Node e de Python não fixados |
| Sem atualizar pins diretos | Nenhum manifesto ou lockfile alterado neste PR; só documento, teste, evidência e reconciliação do backlog |
| Drift futuro falha fechado | Teste novo deriva a expectativa dos manifests e compara exatamente a tabela de cada template (nome, tipo, faixa e resolução, sem linha obsoleta ou duplicada; endurecido na revisão independente, pois a presença da linha em outro template mascarava ausência); pins diretos Python derivados do manifesto e links oficiais também conferidos |

## Limites nomeados (não bloqueiam esta tarefa)

Os limites acima são o estado real e declarado, não pendência desta tarefa: fechar o backend PEP 517 ou os ambientes do pre-commit no lock, fixar patch de Node/Python, criar template Expo ou migrar o Web Next.js para Next 16 são decisões/tarefas próprias, com PR e CI próprios. O registro individual de MCP/ferramentas externas segue no catálogo da VTX-266 (`knowledge/ferramentas/recursos.yaml`), que esta tarefa não altera. Sem A2, custo, publicação, deploy, segredo, dado pessoal ou alteração administrativa. O produtor não mescla o próprio PR.
