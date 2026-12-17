# VTX-300 — lote 64: evidência retrospectiva verificável (2026-12-16)

Base: `72ce28725997e190444f3d44335197eac0d535ab` (main após o merge do PR #613).
Produtor não mescla nem revisa o próprio PR.

## Decisão e critério

Decisão A2-2026-003 de Samuel em 2026-12-16, registrada em
`backlog/decisoes.yaml`: evidência retrospectiva verificável em lotes, sem
inventar proprietário, datas ou maturidade e sem critério frouxo.

O lote 63 deixou 12 bloqueados: 6 exclusões de escopo da matriz do lote 36
e 6 registros de tarefas não concluídas. Desde então, a VTX-010 fechou com
evidência (PR #611, merge `bc0ce56c`), o que torna executável exatamente
um registro. Este lote promove só esse registro; nenhum outro bloqueado
foi tocado e nenhuma evidência foi fabricada para os restantes.

O registro promovido tem, já existentes na árvore:

- o documento catalogado;
- a origem já registrada no próprio catálogo (PR #220, merge `661e96a`);
- a tarefa dona concluída com evidência (VTX-010, PR #611, merge
  `bc0ce56c`, `docs/evidencias/vtx-010-fechamento-sop-2026-12-16.md`);
- um teste existente referenciado no registro;
- este arquivo de evidência, gerado no lote citando origem e teste.

A curadoria é ato datado de 2026-12-16: proprietário
`agente-orquestrador`, maturidade `experimental` com limite nomeado,
`revisado_em: 2026-12-16` e intervalo de revisão de 30 dias. Nenhum
metadado foi inferido da origem: a origem comprova proveniência, a tarefa
concluída e o teste comprovam contrato existente e o limite nomeado mantém
o registro experimental.

## Promovido da fila pendente (1)

| Documento | Origem já registrada no catálogo | Tarefa concluída | Teste existente | Limite nomeado |
|---|---|---|---|---|
| `knowledge/processos/fluxo-entre-agentes.md` | PR #220 (merge `661e96a`) | VTX-010 (PR #611, merge `bc0ce56c`) | `tests/test_fluxo_entre_agentes.py` | SOP de passagem de trabalho entre agentes; não substitui revisão independente, CI verde, veredito na HEAD exata nem decisão A2 de Samuel |

## Bloqueados preservados (11, não promovidos)

- As seis exclusões de escopo da matriz do lote 36 seguem fora, intactas:
  `versionamento-ifc.md` (VTX-151), `funcoes-de-dominio.md` (VTX-146),
  `graphify.md`, `piloto-trail-code.md`, `plataforma-acompanhamento.md` e
  `competencias-especializadas.md` — a exclusão registrada não foi revogada
  pela decisão A2-2026-003. Dono do desbloqueio: Samuel (revogar a
  exclusão) ou decisão registrada equivalente.
- Registros de tarefas não concluídas no status efetivo seguem pendentes,
  intactos: backup e restauração (VTX-251, `em andamento`), sandbox de
  código (VTX-147, `em andamento`), contas de serviço (VTX-292,
  `a fazer`, aguardando ferramenta A2 de Samuel), golden paths (VTX-285,
  `em andamento`) e LGPD e compliance (VTX-031, `a fazer`). Dono do
  desbloqueio: cada tarefa fechar com evidência verificável.

## Contagens

- Antes (base `72ce2872`): 135 registros, 123 completos, 12 pendentes, 0 sem registro.
- Depois: **135 registros, 124 completos, 11 pendentes, 0 sem registro**.
- Matriz histórica do lote 36 preservada sem edição:
  104 = 11 pendentes, 6 promovidos no lote 53, 7 no lote 54, 9 no lote 55,
  2 no lote 56, 10 no lote 57, 10 no lote 58, 10 no lote 59, 10 no
  lote 60, 10 no lote 61, 10 no lote 62, 8 no lote 63 e 1 no lote 64.
  Testes históricos atualizados para essa igualdade, sem apagar relatórios.
- `knowledge/ferramentas/recursos.yaml` não foi tocado; templates também não.

## Declaração de reuso

Reaproveitados sem duplicar: o padrão de evidência retrospectiva dos lotes
57–63, o teste de contrato existente `tests/test_fluxo_entre_agentes.py`,
a evidência de fechamento da VTX-010 e o validador
`scripts/validar_catalogo.py`. Nenhum documento, script ou template novo
além deste arquivo de evidência e do teste dedicado do lote.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: restam os 11 bloqueados acima, e
  a VTX-300 segue parcial até as exclusões serem revogadas ou as tarefas
  fecharem com evidência.
- Maturidade `experimental` não alega adoção nem operação real: o limite
  nomeado mantém o registro experimental, sem autorizar conta, custo,
  deploy ou publicação.
- Sem custo, deploy, publicação, segredo ou dado pessoal. ROADMAP somente
  pelo gerador oficial `scripts/gerar_roadmap.py`; neste lote o status da
  VTX-300 não muda.
