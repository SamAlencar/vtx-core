# VTX-300 — lote 62: evidência retrospectiva verificável (2026-12-16)

Base: `9f5e4354dce44b577327179c52be6d47954cce4c` (44 pendentes no ROADMAP).
Produtor não mescla nem revisa o próprio PR.

## Decisão e critério

Decisão A2-2026-003 de Samuel em 2026-12-16, registrada em
`backlog/decisoes.yaml`: evidência retrospectiva verificável em lotes, sem
inventar proprietário, datas ou maturidade e sem critério frouxo.

Cada registro promovido neste lote tem, já existentes na árvore:

- o documento catalogado;
- a origem PR/merge ou commit já registrada no próprio catálogo;
- um teste existente referenciado no registro;
- este arquivo de evidência, gerado no lote citando origem e teste.

A curadoria é ato datado de 2026-12-16: proprietário `agente-orquestrador`,
maturidade `experimental` com limite nomeado por registro,
`revisado_em: 2026-12-16` e intervalo de revisão de 30 dias. Nenhum
metadado foi inferido da origem: a origem comprova proveniência, o teste
comprova contrato existente e o limite nomeado mantém o registro
experimental. Nenhuma tarefa foi citada como origem destes 10 registros,
porque nenhum entregável de tarefa concluída mapeia estas fichas de
ferramentas; a proveniência é o PR/commit já registrado no catálogo.

## Promovidos da fila pendente (10)

| Documento | Origem já registrada no catálogo | Teste existente | Limite nomeado |
|---|---|---|---|
| `knowledge/ferramentas/README.md` | sem tarefa de origem mapeável pelo entregável; origem PR #3 (merge 21647ba) | `tests/test_catalogo_coringa.py` | matriz ferramenta × fluxo de referência; não aprova ferramenta concreta nem autoriza conta, custo ou deploy |
| `knowledge/ferramentas/backend/appwrite.md` | sem tarefa de origem mapeável pelo entregável; origem commit f7c94d9 | `tests/test_catalogo_coringa.py` | ficha de avaliação do Appwrite; não prova adoção nem autoriza conta, custo ou dado pessoal |
| `knowledge/ferramentas/backend/firebase.md` | sem tarefa de origem mapeável pelo entregável; origem commit 36b5bb1 | `tests/test_catalogo_coringa.py` | ficha de avaliação do Firebase; não prova adoção nem autoriza conta, custo ou dado pessoal |
| `knowledge/ferramentas/backend/supabase.md` | sem tarefa de origem mapeável pelo entregável; origem commit d721845 | `tests/test_catalogo_coringa.py` | ficha de avaliação do Supabase; não prova persistência real nem autoriza conta, chave ou custo |
| `knowledge/ferramentas/ci-cd/cloudflare.md` | sem tarefa de origem mapeável pelo entregável; origem commit 6e178a8 | `tests/test_catalogo_coringa.py` | ficha de avaliação da Cloudflare; não autoriza conta, DNS, deploy ou publicação |
| `knowledge/ferramentas/ci-cd/docker.md` | sem tarefa de origem mapeável pelo entregável; origem commit 6e178a8 | `tests/test_catalogo_coringa.py` | ficha de avaliação do Docker; não prova isolamento real nem substitui ensaio com Docker Engine |
| `knowledge/ferramentas/comunicacao/google-workspace.md` | sem tarefa de origem mapeável pelo entregável; origem commit 4391123 | `tests/test_catalogo_coringa.py` | ficha de comunicação e gestão Google; não autoriza conta, acesso a dado pessoal ou custo |
| `knowledge/ferramentas/design/figma.md` | sem tarefa de origem mapeável pelo entregável; origem commit 4391123 | `tests/test_catalogo_coringa.py` | ficha de avaliação do Figma; não substitui teste com usuários nem autoriza conta ou custo |
| `knowledge/ferramentas/hospedagem/vercel.md` | sem tarefa de origem mapeável pelo entregável; origem commit 8b67e78 | `tests/test_catalogo_coringa.py` | ficha de avaliação da Vercel; não autoriza conta, deploy, domínio ou publicação |
| `knowledge/ferramentas/ia-dev/cursor.md` | sem tarefa de origem mapeável pelo entregável; origem commit 16d411d | `tests/test_catalogo_coringa.py` | ficha do Cursor e regras de tokens; não prova piloto real no editor nem autoriza conta ou custo |

## Exclusões nomeadas (não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora:
  `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md` (VTX-146),
  `graphify.md`, `piloto-trail-code.md` (VTX-186),
  `plataforma-acompanhamento.md` e `competencias-especializadas.md` — a
  exclusão registrada não foi revogada pela decisão A2-2026-003.
- Registros de tarefas não concluídas no status efetivo não promovem:
  fluxo entre agentes (VTX-010), backup e restauração (VTX-251), sandbox
  de código (VTX-147), contas de serviço (VTX-292), golden paths
  (VTX-285) e LGPD e compliance (VTX-031, `a fazer`).
- Os demais 8 pendentes com origem registrada ficam para o próximo lote
  retrospectivo, sem promoção em massa: pagamentos, Expo, Sentry,
  Stripe/Mercado Pago, radar de ferramentas, revisão periódica do
  catálogo, papéis de agentes e pesquisa de domínio.

## Contagens

- Antes (base `9f5e435`): 134 registros, 104 completos, 30 pendentes, 0 sem registro.
- Depois: **134 registros, 114 completos, 20 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 20 pendentes, 6 promovidos no lote 53, 7 no lote 54, 9 no lote 55,
  2 no lote 56, 10 no lote 57, 10 no lote 58, 10 no lote 59, 10 no
  lote 60, 10 no lote 61 e 10 no lote 62. Testes históricos atualizados
  para essa igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 20 registros continuam pendentes
  (6 exclusões de escopo, 6 de tarefas não concluídas e 8 para o próximo
  lote retrospectivo com origem e teste verificáveis).
- Maturidade `experimental` não alega adoção nem operação real de nenhuma
  ferramenta: cada evidência nomeia o limite que mantém a ficha
  experimental, sem autorizar conta, custo, deploy ou publicação.
- Sem custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py`; neste lote o status da
  VTX-300 não muda e o backlog segue com 44 pendentes, sem diff de ROADMAP.
