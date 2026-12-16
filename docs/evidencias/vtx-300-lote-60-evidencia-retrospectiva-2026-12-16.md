# VTX-300 — lote 60: evidência retrospectiva verificável (2026-12-16)

Base: `565bbfd266b76e8141e6b186864507ba1304b908` (44 pendentes no ROADMAP).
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
| `knowledge/engenharia/padroes-de-codigo.md` | VTX-017 concluída no status efetivo (entregável mapeia o documento); origem commit 26563d0 | `tests/test_catalogo_coringa.py` | referência de práticas de implementação; não substitui requisitos, lint do projeto nem revisão independente |
| `knowledge/engenharia/testes-e-qualidade.md` | VTX-018 concluída no status efetivo (entregável mapeia o documento); origem commit 1ba8e88 | `tests/test_regras_assunto_testes_api.py` | estratégia de testes e qualidade; não prova cobertura nem qualidade de um projeto concreto |
| `knowledge/tecnologia/modelagem-de-dados.md` | VTX-025 concluída no status efetivo (entregável mapeia o documento); origem commit 3d88030 | `tests/test_catalogo_coringa.py` | guia de modelagem relacional; não substitui modelo, migração e revisão de dados do projeto |
| `knowledge/tecnologia/frontend-web.md` | VTX-026 concluída no status efetivo (entregável mapeia o documento); origem commit 07dd88f | `tests/test_regras_assunto_frontend_seguranca.py` | referência de frontend web; não prova interface entregue nem acessibilidade de um produto concreto |
| `knowledge/tecnologia/mobile.md` | VTX-027 concluída no status efetivo (entregável mapeia o documento); origem commit 07dd88f | `tests/test_regras_assunto_frontend_seguranca.py` | referência de desenvolvimento mobile; não decide plataforma nem prova aplicativo publicado |
| `knowledge/tecnologia/ux-ui-acessibilidade.md` | VTX-028 concluída no status efetivo (entregável mapeia o documento); origem commit cd16906 | `tests/test_catalogo_coringa.py` | guia de UX/UI e acessibilidade; não substitui teste com usuários nem auditoria de acessibilidade do produto |
| `knowledge/operacao/hospedagem-por-cliente.md` | VTX-195 concluída no status efetivo (entregável mapeia o documento); origem PR #26 (merge 8b67e78) | `tests/test_isolamento_clientes.py` | política técnica de hospedagem por cliente; não autoriza conta, custo, DNS, deploy ou publicação, que seguem A2 |
| `knowledge/processos/fluxos/agente-ia.md` | VTX-198 concluída no status efetivo (entregável mapeia o documento); origem PR #27 (merge 7fc6c8e) | `tests/test_catalogo_coringa.py` | fluxo de referência para projeto de agente/IA embutida; não prova produto de IA entregue nem autoriza dado pessoal ou custo |
| `knowledge/processos/fluxos/site-landing-page.md` | VTX-070 concluída no status efetivo (entregável mapeia o documento); origem PR #3 (merge 21647ba) | `tests/test_catalogo_coringa.py` | fluxo de referência para site/landing page; não autoriza publicação, domínio ou custo |
| `knowledge/processos/fluxos/app-mobile.md` | VTX-068 concluída no status efetivo (entregável mapeia o documento); origem PR #1 (merge 6c7bf77) | `tests/test_catalogo_coringa.py` | fluxo de referência para app mobile; não prova aplicativo publicado nem autoriza contas de loja ou custo |

## Exclusões nomeadas (não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora:
  `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md` (VTX-146),
  `graphify.md`, `piloto-trail-code.md` (VTX-186),
  `plataforma-acompanhamento.md` e `competencias-especializadas.md` — a
  exclusão registrada não foi revogada pela decisão A2-2026-003.
- Registros de tarefas não concluídas no status efetivo não promovem:
  por exemplo fluxo entre agentes (VTX-010), backup e restauração
  (VTX-251), sandbox de código (VTX-147), contas de serviço (VTX-292),
  golden paths (VTX-285) e LGPD e compliance (VTX-031, `a fazer` no
  mestre, apesar de origem PR #63 e teste existente).
- Registros sem teste existente referenciado ficam para lotes seguintes;
  nenhum foi promovido neste lote sem esse teste.

## Contagens

- Antes (base `565bbfd`): 134 registros, 84 completos, 50 pendentes, 0 sem registro.
- Depois: **134 registros, 94 completos, 40 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 40 pendentes, 6 promovidos no lote 53, 7 no lote 54, 9 no lote 55,
  2 no lote 56, 10 no lote 57, 10 no lote 58, 10 no lote 59 e 10 no
  lote 60. Testes históricos atualizados para essa igualdade, sem apagar
  relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 40 registros continuam pendentes.
  Os próximos lotes retrospectivos podem promover os que tiverem origem e
  teste verificáveis; exclusões de escopo e tarefas não concluídas
  continuam fora até revogação ou fechamento formal.
- Maturidade `experimental` não alega operação real: cada evidência nomeia
  o limite que mantém o documento experimental.
- Sem custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py`; neste lote o status da
  VTX-300 não muda e o backlog segue com 44 pendentes, sem diff de ROADMAP.
