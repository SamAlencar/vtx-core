# VTX-300 — lote 57: evidência retrospectiva verificável (2026-12-16)

Base: `acefd8ebb904951462498e0614216eb417c97e42` (44 pendentes no ROADMAP).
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
experimental.

## Promovidos da fila pendente (10)

| Documento | Origem já registrada no catálogo | Teste existente | Limite nomeado |
|---|---|---|---|
| `knowledge/processos/cartao-de-partida.md` | VTX-263 concluída no mestre; PR #254 (merge 7084565) | `tests/test_contexto_agente.py` | o cartão resume as regras e não substitui AGENTS.md nem o papel do agente; onboarding real em editor segue na VTX-279 |
| `knowledge/processos/metricas-software-house.md` | VTX-288 concluída no mestre; PR #150 (merge 7fc3e09) | `tests/test_pp4.py` | catálogo de indicadores sem consolidação mensal real registrada; ausência de fonte não é zero |
| `knowledge/processos/reducao-de-aprovacoes.md` | sem tarefa de origem mapeável pelo entregável; PR #150 (merge 7fc3e09) | `tests/test_pp4.py` | reduzir cartões não enfraquece A2 nem a revisão independente; sem medição de cartões evitados |
| `knowledge/processos/topologia-de-agentes.md` | VTX-221 concluída no mestre; PR #29 (merge dbc4a92) | `tests/test_agents_md.py` | descreve o padrão orquestrador/subagentes; a operação multi-frente atual evoluiu desde a origem e pede revisão no intervalo |
| `knowledge/seguranca/isolamento-clientes.md` | VTX-175 concluída no mestre; PR #22 (merge 4eea6e9) | `tests/test_isolamento_clientes.py` | documentação legada de projects/med-hub e projects/plataforma-projetos ainda está no core; migração é a VTX-187 |
| `knowledge/tecnologia/stack-de-referencia.md` | VTX-023 e VTX-218 concluídas no mestre; PR #52 (merge d1e5c49) | `tests/test_stack_referencia.py` | desviar da stack exige ADR; versões e preços mudam e o pin concreto é conferido por projeto |
| `knowledge/templates/retrospectiva.md` | VTX-205 concluída no mestre; PR #60 (merge 44ed0da) | `tests/test_retrospectiva.py` | modelo de retrospectiva, não prova retrospectiva de entrega real nem o aceite da VTX-030 |
| `knowledge/seguranca/desenvolvimento-seguro.md` | VTX-020 concluída no mestre; PR #22 (merge 4eea6e9) | `tests/test_isolamento_clientes.py` | guia de práticas, não certificação de segurança; nível ASVS sobe com dado pessoal sensível, pagamento ou saúde |
| `knowledge/seguranca/auditoria-de-skills.md` | VTX-223 concluída no mestre; commit dbc4a9219ca80b22be35bce61fb76b4a1ef26849 | `tests/test_instrucoes_governanca.py` | checklist de auditoria, não aprova skill concreta; instalação segue a porta para produção e A2 quando aplicável |
| `knowledge/seguranca/supply-chain.md` | sem tarefa de origem mapeável pelo entregável; PR #127 (merge 326e6f5) | `tests/test_supply_chain.py` | política e validador existentes; licenças SPDX, NOTICE e digest do scanner seguem decisão na VTX-273 |

## Exclusões nomeadas (não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora, mesmo com
  tarefa concluída e evidência conjunta no caso do piloto Trail-code
  (VTX-186): `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md`
  (VTX-146), `graphify.md`, `piloto-trail-code.md` (VTX-186),
  `plataforma-acompanhamento.md` e `competencias-especializadas.md` — a
  exclusão registrada não foi revogada pela decisão A2-2026-003.
- Registros de tarefas não concluídas no status efetivo não promovem:
  por exemplo fluxo entre agentes (VTX-010), backup e restauração
  (VTX-251), sandbox de código (VTX-147), contas de serviço (VTX-292) e
  golden paths (VTX-285).
- Registros sem teste existente referenciado ficam para lotes seguintes,
  que podem gerar novo teste de contrato antes de promover, conforme a
  decisão; nenhum foi promovido neste lote sem esse teste.

## Contagens

- Antes (base `acefd8eb`): 134 registros, 54 completos, 80 pendentes, 0 sem registro.
- Depois: **134 registros, 64 completos, 70 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 70 pendentes + 6 promovidos no lote 53 + 7 no lote 54 + 9 no lote 55
  + 2 no lote 56 + 10 no lote 57. Testes históricos atualizados para essa
  igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 70 registros continuam pendentes.
  Os próximos lotes retrospectivos podem promover os que tiverem origem e
  teste verificáveis (ou novo teste de contrato gerado no lote); exclusões
  de escopo e tarefas não concluídas continuam fora até revogação ou
  fechamento formal.
- Maturidade `experimental` não alega operação real: cada evidência nomeia
  o limite que mantém o documento experimental.
- Sem custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py`, rodado localmente sobre
  mestre e diários da base: 44 pendentes, sem diff e sem mudança de status
  da VTX-300.
