# VTX-300 — lote 61: evidência retrospectiva verificável (2026-12-16)

Base: `78126175bfbfc6008badc142ac39fa76d8208bf7` (44 pendentes no ROADMAP).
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
experimental. Tarefa citada somente quando o entregável mapeia o
documento e o status efetivo (mestre + diários) é `concluído`.

## Promovidos da fila pendente (10)

| Documento | Origem já registrada no catálogo | Teste existente | Limite nomeado |
|---|---|---|---|
| `knowledge/processos/fluxos/triagem.md` | VTX-066 concluída no status efetivo (entregável mapeia o documento); origem PR #27 (merge 7fc6c8e) | `tests/test_orquestracao_cursor.py` | guia de classificação de projetos; não classifica projeto real sozinho nem substitui entrevista e decisão de escopo |
| `knowledge/processos/fluxos/manutencao-evolucao.md` | VTX-071 concluída no status efetivo (entregável mapeia o documento); origem PR #45 (merge 9d6748c) | `tests/test_orquestracao_cursor.py` | fluxo de manutenção e evolução; não prova suporte operado nem define preço, SLA ou contrato |
| `knowledge/processos/fluxos/mvp-poc.md` | VTX-072 concluída no status efetivo (entregável mapeia o documento); origem PR #3 (merge 21647ba) | `tests/test_orquestracao_cursor.py` | fluxo de validação de hipóteses; PoC ou MVP não é produto pronto nem autoriza gasto |
| `knowledge/processos/fluxos/sistema-web-saas.md` | VTX-067 concluída no status efetivo (entregável mapeia o documento); origem PR #3 (merge 21647ba) | `tests/test_orquestracao_cursor.py` | fluxo de sistema web/SaaS; não prova produto entregue nem autoriza deploy, conta ou cobrança |
| `knowledge/processos/fluxos/entrevista-cliente.md` | VTX-084 concluída no status efetivo (entregável mapeia o documento); origem PR #3 (merge 21647ba) | `tests/test_orquestracao_cursor.py` | roteiro de descoberta com cliente; não substitui a conversa real nem registra dado pessoal |
| `knowledge/processos/fluxos/api-integracoes.md` | VTX-069 concluída no status efetivo (entregável mapeia o documento); origem PR #3 (merge 21647ba) | `tests/test_orquestracao_cursor.py` | fluxo de API e integrações; não prova integração entregue nem autoriza credencial ou serviço pago |
| `knowledge/processos/orientacoes-agentes-ia.md` | VTX-221 concluída no status efetivo (entregável mapeia o documento); origem PR #29 (merge dbc4a92) | `tests/test_catalogo_coringa.py` | mapeamento de orientações de agentes; texto de origem truncado segue para revisão quando aparecer |
| `knowledge/engenharia/mapa-de-codebase.md` | VTX-131 concluída no status efetivo (entregável mapeia o documento); origem PR #13 (merge 3e036c4) | `tests/test_catalogo_coringa.py` | padrão de mapa de codebase; não prova mapa atualizado de projeto concreto |
| `knowledge/ferramentas/bibliotecas-e-recursos.md` | VTX-119 concluída no status efetivo (entregável mapeia o documento); origem PR #13 (merge 3e036c4) | `tests/test_catalogo_coringa.py` | processo de avaliação de bibliotecas e recursos; não aprova dependência concreta nem dispensa auditoria |
| `knowledge/design/principios-de-ux.md` | sem tarefa de origem mapeável pelo entregável; origem commit ec1179b | `tests/test_catalogo_coringa.py` | princípios e checklist de UX; não substitui teste com usuários nem auditoria de acessibilidade |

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
- Os demais 18 pendentes têm origem registrada e ficam para os próximos
  lotes retrospectivos, um lote por vez, sem promoção em massa.

## Contagens

- Antes (base `7812617`): 134 registros, 94 completos, 40 pendentes, 0 sem registro.
- Depois: **134 registros, 104 completos, 30 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 30 pendentes, 6 promovidos no lote 53, 7 no lote 54, 9 no lote 55,
  2 no lote 56, 10 no lote 57, 10 no lote 58, 10 no lote 59, 10 no
  lote 60 e 10 no lote 61. Testes históricos atualizados para essa
  igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 30 registros continuam pendentes
  (6 exclusões de escopo, 6 de tarefas não concluídas e 18 para próximos
  lotes retrospectivos com origem e teste verificáveis).
- Maturidade `experimental` não alega operação real: cada evidência nomeia
  o limite que mantém o documento experimental.
- Sem custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py`; neste lote o status da
  VTX-300 não muda e o backlog segue com 44 pendentes, sem diff de ROADMAP.
