# VTX-300 — lote 56: curadoria com evidência formal (2026-12-16)

Base: `e176b447e999bd11e28f642dde8c37f010371252` (49 pendentes no ROADMAP,
pós-merge do lote 55/PR #567).
Produtor não mescla nem revisa o próprio PR.

## Critério (sem inferência)

Mesmo critério dos lotes 53–55: só registros cuja tarefa de origem já está
**concluída com evidência** no mestre (documento, testes e arquivo de
evidência existentes na árvore), registrando a curadoria como ato datado de
2026-12-16: proprietário `agente-orquestrador`, maturidade `experimental` com
o limite nomeado na evidência de cada registro, `revisado_em: 2026-12-16` e
intervalo de revisão de 30 dias (processo operacional). A varredura deste
lote foi enxuta: catálogo, matriz do lote 36, mestre, diário de 2026-12-16 e
uma única árvore do repositório; nenhum registro sem essa evidência conjunta
foi promovido, e só 2 registros qualificaram.

## Promovidos da fila pendente (2)

| Documento | Tarefa concluída | Evidência formal |
|---|---|---|
| `knowledge/processos/governanca-e-aprovacoes.md` | VTX-286 | documento é o entregável da tarefa no mestre, `tests/test_governanca_aprovacoes.py` referenciado no registro do catálogo, `docs/evidencias/vtx-286-baseline-aprovacoes-2026-12-15.md` nomeada no mestre; baseline de cinco entregas, nenhum limite A2/A3 reduzido |
| `knowledge/processos/atualizacao-dependencias.md` | VTX-259 | PR #244 de origem do procedimento é o PR da tarefa no mestre, `tests/test_dependabot.py`, `docs/evidencias/vtx-259-fechamento-2026-12-15.md`; nada mescla sem CI verde e veredito independente, major separado |

## Exclusões nomeadas (não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora, mesmo com
  tarefa concluída e evidência conjunta no caso do piloto Trail-code
  (VTX-186): `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md`
  (VTX-146), `graphify.md`, `piloto-trail-code.md` (VTX-186),
  `plataforma-acompanhamento.md` e `competencias-especializadas.md` — a
  exclusão registrada não foi revogada.
- Tarefas concluídas sem o trio documento + testes + arquivo de evidência
  não promovem: por exemplo métricas da software house (VTX-288, teste sem
  arquivo de evidência), cartão de partida (VTX-263), isolamento por cliente
  (VTX-175), retrospectiva (VTX-205), stack de referência (VTX-023/VTX-218),
  bibliotecas e recursos (VTX-119) e versionamento de templates (VTX-262).
- Tarefas não concluídas no status efetivo (mestre + diários) não promovem:
  por exemplo fluxo entre agentes (VTX-010, em andamento), backup e
  restauração (VTX-251, em andamento), sandbox de código (VTX-147, em
  andamento), contas de serviço (VTX-292, aguardando A2) e golden paths
  (VTX-285, em andamento).

## Contagens

- Antes (base `e176b447`): 133 registros, 51 completos, 82 pendentes, 0 sem registro.
- Depois: **133 registros, 53 completos, 80 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 80 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55
  e 2 no lote 56. Testes históricos atualizados para essa igualdade, sem
  apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 80 registros continuam pendentes
  porque ainda não têm evidência conjunta de proprietário, maturidade e
  revisão; promovê-los exige o mesmo fechamento formal por tarefa ou decisão
  de curadoria registrada, nunca inferência.
- Maturidade `experimental` não alega operação real: cada evidência nomeia o
  limite que mantém o documento experimental.
- Sem A2, custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py` (49 pendentes na base, sem
  diff e sem mudança de status da VTX-300).
