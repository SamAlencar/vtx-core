# VTX-300 — lote 55: curadoria com evidência formal (2026-12-16)

Base: `81eacf06896335372a43ecbf7d2f9ba3a548561b` (49 pendentes no ROADMAP,
pós-merges do lote 54/PR #566 e do eslint 10/PR #229).
Produtor não mescla nem revisa o próprio PR.

## Critério (sem inferência)

Mesmo critério dos lotes 53/54: só registros cuja tarefa de origem já está
**concluída com evidência** no mestre ou no diário (documento, testes e
arquivo de evidência nomeados e existentes na árvore), registrando a
curadoria como ato datado de 2026-12-16: proprietário
`agente-orquestrador`, maturidade `experimental` com o limite nomeado na
evidência de cada registro, `revisado_em: 2026-12-16` e intervalo de revisão
(30 dias para processo operacional, 90 para guia/referência). Nenhum registro
sem essa evidência conjunta foi promovido.

## Promovidos da fila pendente (9)

| Documento | Tarefa concluída | Evidência formal |
|---|---|---|
| `knowledge/processos/handoff.md` | VTX-253 (diário 2026-12-15) | schema + validador fail-closed, `tests/test_validar_handoff.py`, `docs/evidencias/vtx-253-fechamento-2026-12-15.md`; handoff só em transferência real |
| `knowledge/processos/operacao-de-agentes.md` | VTX-013 | uso real de prompt/checkpoint, `tests/test_operacao_agentes.py`, `docs/evidencias/vtx-013-uso-real-prompt-checkpoint-2026-12-15.md`; piloto de editor é a VTX-279 |
| `knowledge/operacao/suporte-e-sla.md` | VTX-199 + fechamento VTX-232 | pacote de manutenção/SLA alinhado em 2026-12-16, `tests/test_suporte_sla.py`, `docs/evidencias/vtx-232-fechamento-health-2026-12-16.md`; preço/venda e cliente real fora do aceite |
| `knowledge/processos/scrum-kanban-agentes.md` | VTX-012 | uso real com throughput reproduzido, `tests/test_scrum_kanban_agentes.py`, `docs/evidencias/vtx-012-uso-real-2026-12-15.md`; tempo de ciclo/retrabalho/capacidade não medidos |
| `knowledge/processos/engenharia-de-requisitos.md` | VTX-011 | exercício sintético ponta a ponta, `tests/test_engenharia_requisitos.py`, `docs/evidencias/vtx-011-exercicio-requisitos-2026-12-15.md`; uso real é das tarefas de fluxo |
| `knowledge/engenharia/arquitetura-de-software.md` | VTX-015 | exercício sintético (C4/ADR/riscos), `tests/test_arquitetura_software.py`, `docs/evidencias/vtx-015-exercicio-arquitetura-2026-12-16.md`; exercício fictício |
| `knowledge/engenharia/git-e-ci-cd.md` | VTX-019 | guia alinhado ao workflow real + exercício, `tests/test_git_ci_cd_doc.py`, `docs/evidencias/vtx-019-exercicio-git-ci-cd-2026-12-16.md`; revisão é regra operacional, não do ruleset (VTX-250) |
| `knowledge/operacao/incidentes.md` | VTX-258 (diário 2026-12-15) | runbook dos quatro cenários, `tests/test_vtx258_incidentes.py`, `docs/evidencias/vtx-258-runbook-incidentes-2026-12-15.md`; eficácia não ensaiada, nenhum incidente real |
| `knowledge/ferramentas/versoes-pinadas.md` | VTX-276 | pins derivados dos manifests, `tests/test_versoes_pinadas.py`, `docs/evidencias/vtx-276-versoes-pinadas-2026-12-15.md`; Expo sem template e itens fora do lock nomeados |

## Exclusões nomeadas (não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora, mesmo com
  tarefa concluída e evidência conjunta no caso do piloto Trail-code
  (VTX-186): `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md`
  (VTX-146), `graphify.md`, `piloto-trail-code.md` (VTX-186),
  `plataforma-acompanhamento.md` e `competencias-especializadas.md` — a
  exclusão registrada não foi revogada.
- Tarefas concluídas sem o trio documento + testes + arquivo de evidência
  nomeado no mestre/diário não promovem: por exemplo governança e aprovações
  (VTX-286, evidência sem teste nomeado), métricas da software house
  (VTX-288, teste sem arquivo de evidência), cartão de partida (VTX-263),
  isolamento por cliente (VTX-175), retrospectiva (VTX-205), stack de
  referência (VTX-023/VTX-218) e bibliotecas e recursos (VTX-119).
- Tarefas não concluídas no status efetivo (mestre + diários) não promovem:
  por exemplo fluxo entre agentes (VTX-010, em andamento), backup e
  restauração (VTX-251, em andamento), sandbox de código (VTX-147, em
  andamento), contas de serviço (VTX-292, aguardando A2) e golden paths
  (VTX-285, em andamento).

## Contagens

- Antes (base `81eacf06`): 133 registros, 42 completos, 91 pendentes, 0 sem registro.
- Depois: **133 registros, 51 completos, 82 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 82 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55.
  Testes históricos atualizados para essa igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 82 registros continuam pendentes
  porque ainda não têm evidência conjunta de proprietário, maturidade e
  revisão; promovê-los exige o mesmo fechamento formal por tarefa ou decisão
  de curadoria registrada, nunca inferência.
- Maturidade `experimental` não alega operação real: cada evidência nomeia o
  limite que mantém o documento experimental.
- Sem A2, custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py` (49 pendentes na base, sem
  diff e sem mudança de status da VTX-300).
