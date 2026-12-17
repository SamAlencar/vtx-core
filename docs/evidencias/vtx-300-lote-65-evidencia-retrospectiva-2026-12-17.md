# VTX-300 — lote 65: evidência retrospectiva verificável (2026-12-17)

Base: `862f79ad12bec68dc7a9e56a43a19d4f9e08184c` (main após os merges dos PRs #650, #651 e #652; contagens conferidas também sobre `b3f349da`, merge do PR #650).
Produtor não mescla nem revisa o próprio PR.

## Decisão e critério

Decisão A2-2026-003 de Samuel em 2026-12-16, registrada em
`backlog/decisoes.yaml`: evidência retrospectiva verificável em lotes, sem
inventar proprietário, datas ou maturidade e sem critério frouxo. As seis
exclusões de escopo da matriz do lote 36 e registros de tarefas não
concluídas continuam fora.

O lote 64 deixou 11 bloqueados: 6 exclusões de escopo da matriz do lote 36
e 5 registros de tarefas não concluídas. Desde então, a VTX-031 fechou com
evidência (PR #650, merge `b3f349da`, mestre `concluído`), o que torna
executável exatamente um registro. Este lote promove só esse registro;
nenhum outro bloqueado foi tocado e nenhuma evidência foi fabricada para
os restantes.

O registro promovido tem, já existentes na árvore:

- o documento catalogado `knowledge/seguranca/lgpd-compliance.md`;
- a origem já registrada no próprio catálogo (PR #63, merge `b1a28d2`);
- a tarefa dona concluída com evidência (VTX-031, PR #650, merge
  `b3f349da`, `docs/evidencias/vtx-031-reconciliacao-2026-12-17.md`);
- um teste existente referenciado no registro
  (`tests/test_lgpd_compliance.py`);
- este arquivo de evidência, gerado no lote citando origem e teste.

A curadoria é ato datado de 2026-12-17: proprietário
`agente-orquestrador`, maturidade `experimental` com limite nomeado,
`revisado_em: 2026-12-17` e intervalo de revisão de 30 dias. Nenhum
metadado foi inferido da origem: a origem comprova proveniência, a tarefa
concluída e o teste comprovam contrato existente e o limite nomeado mantém
o registro experimental.

## Promovido da fila pendente (1)

| Documento | Origem já registrada no catálogo | Tarefa concluída | Teste existente | Limite nomeado |
|---|---|---|---|---|
| `knowledge/seguranca/lgpd-compliance.md` | PR #63 (merge `b1a28d2`) | VTX-031 (PR #650, merge `b3f349da`) | `tests/test_lgpd_compliance.py` | Guia técnico de LGPD; não é parecer jurídico nem decide base legal definitiva, papéis, retenção contratual, DPA ou comunicação de incidente |

## Bloqueados preservados (10, não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora, intactas:
  `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md` (VTX-146),
  `graphify.md`, `piloto-trail-code.md`, `plataforma-acompanhamento.md` e
  `competencias-especializadas.md` — a exclusão registrada não foi revogada
  pela decisão A2-2026-003. Dono do desbloqueio: Samuel (revogar a
  exclusão) ou decisão registrada equivalente.
- Registros de tarefas não concluídas no status efetivo seguem pendentes,
  intactos: backup e restauração (VTX-251, `em andamento`), sandbox de
  código (VTX-147, `em andamento`), contas de serviço (VTX-292,
  `a fazer`, aguardando ferramenta A2 de Samuel) e golden paths
  (VTX-285, `em andamento`). Dono do desbloqueio: cada tarefa fechar com
  evidência verificável.

## Contagens

- Antes (base `862f79ad`): 143 registros, 132 completos, 11 pendentes, 0 sem registro.
- Depois: **143 registros, 133 completos, 10 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 10 pendentes, 6 promovidos no lote 53, 7 no lote 54, 9 no lote 55,
  2 no lote 56, 10 no lote 57, 10 no lote 58, 10 no lote 59, 10 no
  lote 60, 10 no lote 61, 10 no lote 62, 8 no lote 63, 1 no lote 64 e
  1 no lote 65.
  Testes históricos atualizados para essa igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Declaração de reuso

Reaproveitados sem duplicar: o padrão de evidência retrospectiva dos lotes
57–64, o teste de contrato existente `tests/test_lgpd_compliance.py`, a
evidência de reconciliação da VTX-031 e o validador
`scripts/validar_catalogo.py`. Nenhum documento, script ou template novo
além deste arquivo de evidência e do teste dedicado do lote.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: restam os 10 bloqueados acima, e
  a VTX-300 segue parcial até as exclusões serem revogadas ou as tarefas
  fecharem com evidência.
- Maturidade `experimental` não alega adoção nem operação real: o limite
  nomeado mantém o registro experimental, sem autorizar conta, custo,
  deploy ou publicação.
- Sem custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py`; neste lote o status da
  VTX-300 não muda.

## Correção do revisor independente

A HEAD despachada `5586b6b0` tinha `unittest` e `ci-required`
vermelhos (demais checks verdes; 1571 testes, 3 falhas e 2 erros).
Correções sem ampliar escopo: contagem atual defasada
`(143, 132, 11)` atualizada para `(143, 133, 10)` nos testes
`test_vtx158_paginas_publicas_seo.py`,
`test_vtx161_programa_alpha.py` e
`test_vtx162_dataset_fine_tuning.py` (strings históricas de
evidência preservadas) e `responsavel` da entrada VTX-300 do
diário 2026-12-17 corrigido de `agente-produtor-vtx` (sem
`agents/produtor-vtx.md`, pacote de contexto recusado) para
`agente-orquestrador`, proprietário da curadoria deste lote.
Frequência do revisor registrada. VTX-300 segue parcial nomeada,
com os 10 bloqueados intactos.

Na primeira correção do revisor, a descrição da lacuna da
frequência excedeu o limite do esquema (240 caracteres) e o
`unittest` seguiu vermelho com 1 falha; descrição encurtada
sem mudar o conteúdo registrado.
