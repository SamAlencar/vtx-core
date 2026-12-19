# VTX-251 — metas de RPO e RTO decididas (2026-12-19)

Parcial nomeada: a VTX-251 segue `em andamento`, não concluída.

## Decisão

Samuel decidiu em 2026-12-19 às 06:38 (America/Sao_Paulo), entre perder
no máximo um dia e voltar em um dia ou perder no máximo uma hora e
voltar em quatro horas: **perder no máximo um dia de trabalho
(RPO de 24 h) e voltar em no máximo um dia (RTO de 24 h)**. Destino já
escolhido por ele em 2026-12-14: espelho em repositório privado
gratuito, sem custo novo. Registro formal: decisão **A2-2026-014** em
`backlog/decisoes.yaml`.

Contexto apresentado a Samuel: a restauração já foi ensaiada e voltou
idêntica em ensaio local; a meta vale para a operação atual, sem
cliente pagante, e deve ser apertada quando houver cliente, com o
contrato na mão.

## O que este registro faz

- Grava a decisão A2-2026-014 com pedido, resposta e evidência.
- Atualiza `knowledge/operacao/backup-e-restauracao.md`: a meta deixa
  de ser "não definida" e passa a RPO ≤ 24 h e RTO ≤ 24 h, sem virar
  SLA comprovado.
- Reconcilia mestre e diário de 2026-12-19 (uma entrada VTX-251,
  status `em andamento` preservado) e o INDEX. ROADMAP fora do diff:
  status, título e entregável inalterados, paridade pelo gerador no
  gate `qualidade`.

## O que falta (pendências nomeadas)

A meta decidida não fecha a VTX-251. Restam: manifesto real, destino
externo independente em operação, classes B a E com evidência própria
e restauração operacional completa com RPO/RTO observados dentro da
meta. Pendência nomeada com dono Samuel (etiqueta
`precisa do Samuel` preservada): manifesto real, destino externo
independente em operação e restauração operacional completa; custo
ou destino pago exigiria nova decisão A2.

## Declaração de reuso

Reaproveitados: `knowledge/operacao/backup-e-restauracao.md` (seção de
RPO/RTO e classes), `backlog/decisoes.yaml` (formato A2-2026-012 como
modelo), mestre, diário do dia e INDEX. Consultado o PR #827 mesclado
da mesma tarefa para não duplicar área nem entrada no diário. Nenhuma
lacuna nova de conhecimento encontrada; nenhum segredo, dado real ou
custo envolvido.

## Correção do revisor independente (PR #829, watchdog 06:35)

O CI `qualidade` da HEAD despachada ficou vermelho: o validador do
backlog exige que algum diário cite a decisão no campo estruturado
`decisoes_a2`, e o diário de 2026-12-19 citava a A2-2026-014 só na
prosa das notas. Correção no mesmo PR: campo `decisoes_a2` com
A2-2026-014 na entrada VTX-251 do diário, frases defasadas de metas
ainda pendentes no documento operacional e no INDEX alinhadas à
meta decidida, mestre só nota VTX-251 e frequência do revisor em
união. Colisão de numeração com o PR #830 reconciliada na
continuação da revisão (watchdog 07:05): o PR #830 fica com
A2-2026-013 e este PR foi renumerado para A2-2026-014 em todas
as superfícies, sem mudar a decisão de Samuel (RPO/RTO de
24 h). Parcial nomeada e etiqueta preservadas; nenhuma
decisão nova executada além da já registrada por Samuel.

Declaração de reuso do revisor: reaproveitados
`scripts/validar_backlog.py` (regra do campo `decisoes_a2`),
`backlog/decisoes.yaml`, diário de 2026-12-19, mestre, documento
operacional e INDEX; lacuna encontrada foi só a citação estruturada
ausente, sem mecanismo novo.

Continuação da revisão: o `unittest` dessa HEAD ficou vermelho em
dois testes de validação do registro de frequência porque a entrada
do produtor trazia o campo extra `reuso_declarado`, fora do esquema;
campo removido sem alterar o restante da entrada, todas as entradas
validadas contra `registro/frequencia-acesso/esquema.json`. Com o
merge do PR #828, sincronização em união sem reversão com a main
atual (diário, mestre, INDEX e frequência em união, 601 ids únicos),
parcial nomeada e etiqueta preservadas.

## Renumeração da decisão (revisor corretor, watchdog 07:05)

O PR #830 também usava A2-2026-013 e a revisão dele registrou
manter o #830 com esse número. Este PR foi então renumerado
para **A2-2026-014** em todas as superfícies:
`backlog/decisoes.yaml`, nota da VTX-251 no mestre, diário de
2026-12-19 (campo `decisoes_a2` e prosa), esta evidência,
INDEX, documento operacional, registro de frequência e
título/corpo do PR. A decisão de Samuel não muda: RPO de
24 h e RTO de 24 h, destino espelho em repositório privado
gratuito. Parcial nomeada e etiqueta `precisa do Samuel`
preservadas; pendências nomeadas inalteradas.

Declaração de reuso do revisor (watchdog 07:05):
reaproveitados `backlog/decisoes.yaml`, mestre, diário de
2026-12-19, INDEX, documento operacional e esta evidência;
lacuna encontrada foi só a colisão de numeração com o
PR #830, resolvida por renumeração sem mecanismo novo.
