# VTX-300 — lote 58: evidência retrospectiva verificável (2026-12-16)

Base: `afde1b46772d377200cba00d9fa958186f841647` (44 pendentes no ROADMAP).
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
experimental. Tarefa citada somente quando o título/entregável mapeia o
documento e o status efetivo (mestre + diários) é `concluído`.

## Promovidos da fila pendente (10)

| Documento | Origem já registrada no catálogo | Teste existente | Limite nomeado |
|---|---|---|---|
| `knowledge/processos/memoria-de-projeto.md` | VTX-272 concluída no status efetivo; PR #191 (merge e5420b3) | `tests/test_validar_memoria.py` | memória antiga não é fonte atual sem conferência; frescor depende de validação no projeto |
| `knowledge/processos/versionamento-templates.md` | sem tarefa de origem mapeável pelo entregável; PR #179 (merge 18f8e02) | `tests/test_processo_templates.py` | procedimento SemVer não prova sincronização de cada projeto derivado; defasagem se confere por projeto |
| `knowledge/processos/onboarding-agente.md` | sem tarefa de origem mapeável pelo entregável; PR #149 (merge 3dbd10a) | `tests/test_pp3.py` | passos documentados não são evidência de execução; onboarding real em editor segue na VTX-279 |
| `knowledge/templates/historia-de-usuario.md` | VTX-034 concluída no status efetivo; PR #69 (merge 1a3ffd2) | `tests/test_historia_de_usuario.py` | modelo de história e aceite, não prova história real aprovada por cliente |
| `knowledge/templates/relatorios.md` | VTX-038 concluída no status efetivo; PR #79 (merge a477e22) | `tests/test_relatorios.py` | modelo de relatório, não substitui o diário oficial do backlog nem prova relatório real |
| `knowledge/templates/cursor/README.md` | sem tarefa de origem mapeável pelo entregável; PR #101 (merge 575bb16) | `tests/test_bootstrap_projeto.py` | guia de bootstrap do Cursor; sessão real no editor segue na VTX-279 |
| `knowledge/templates/projeto.md` | VTX-170 concluída no status efetivo; PR #101 (merge 575bb16) | `tests/test_bootstrap_projeto.py` | orienta o bootstrap; não prova repositório de cliente criado nem autoriza publicação |
| `knowledge/engenharia/evals-de-ambiente.md` | sem tarefa de origem mapeável pelo entregável; PR #126 (merge ab42b92) | `tests/test_qualidade_exemplos.py` | cenários e checklist de evals, não resultado medido de ambiente real |
| `knowledge/operacao/observabilidade.md` | VTX-022 concluída no status efetivo; commit 17c38e6bffe0bcf2fafce5051ed9ec08e4d6e686 | `tests/test_telemetria.py` | referência de instrumentação; não autoriza ativar serviços nem registrar PII ou segredos |
| `knowledge/templates/memoria-projeto/README.md` | VTX-132 concluída no status efetivo; PR #191 (merge e5420b3) | `tests/test_validar_memoria.py` | contrato dos modelos de memory bank; leitura é seletiva e frescor se valida no projeto |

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

- Antes (base `afde1b46`): 134 registros, 64 completos, 70 pendentes, 0 sem registro.
- Depois: **134 registros, 74 completos, 60 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 60 pendentes, 6 promovidos no lote 53, 7 no lote 54, 9 no lote 55,
  2 no lote 56, 10 no lote 57 e 10 no lote 58. Testes históricos atualizados
  para essa igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: 60 registros continuam pendentes.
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
