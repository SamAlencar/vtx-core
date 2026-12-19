# VTX-251 — metas de RPO e RTO decididas (2026-12-19)

Parcial nomeada: a VTX-251 segue `em andamento`, não concluída.

## Decisão

Samuel decidiu em 2026-12-19 às 06:38 (America/Sao_Paulo), entre perder
no máximo um dia e voltar em um dia ou perder no máximo uma hora e
voltar em quatro horas: **perder no máximo um dia de trabalho
(RPO de 24 h) e voltar em no máximo um dia (RTO de 24 h)**. Destino já
escolhido por ele em 2026-12-14: espelho em repositório privado
gratuito, sem custo novo. Registro formal: decisão **A2-2026-013** em
`backlog/decisoes.yaml`.

Contexto apresentado a Samuel: a restauração já foi ensaiada e voltou
idêntica em ensaio local; a meta vale para a operação atual, sem
cliente pagante, e deve ser apertada quando houver cliente, com o
contrato na mão.

## O que este registro faz

- Grava a decisão A2-2026-013 com pedido, resposta e evidência.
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
meta. Donos: operação dos agentes para manifesto e ensaio; Samuel só
se surgir custo ou destino pago, o que exigiria nova decisão A2.

## Declaração de reuso

Reaproveitados: `knowledge/operacao/backup-e-restauracao.md` (seção de
RPO/RTO e classes), `backlog/decisoes.yaml` (formato A2-2026-012 como
modelo), mestre, diário do dia e INDEX. Consultado o PR #827 mesclado
da mesma tarefa para não duplicar área nem entrada no diário. Nenhuma
lacuna nova de conhecimento encontrada; nenhum segredo, dado real ou
custo envolvido.
