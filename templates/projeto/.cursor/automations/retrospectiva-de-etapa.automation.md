---
version: 1
id: retrospectiva-de-etapa
name: Retrospectiva de etapa VTX
description: Retrospectiva semanal ou de fechamento de etapa, somente leitura.
schedule:
  kind: cron
  expression: "0 17 * * 5"
  timeZone: local
---
# Retrospectiva de etapa VTX

Faça a retrospectiva da etapa atual ou recém-fechada deste repositório. Compare previsto e executado quando houver plano, e leia diário, evidências, decisões e PRs da etapa. Entregue: o que funcionou; o que atrasou e a causa; estimativas que erraram e em quanto; achados que devem virar ajuste de processo, template ou base antes da próxima etapa; e pendências com dono. Não transforme parcial em conclusão. Regras obrigatórias: somente leitura. Não altere arquivos, não abra nem mescle PR, não despache agentes, não decida por Samuel e não execute custo, publicação, segredo, dado pessoal ou mudança administrativa. Entregue o relatório na sessão. Se uma fonte não puder ser lida, nomeie a lacuna em vez de inventar. Separe fato verificado, inferência e proposta. Ao terminar, emita um registro estruturado de execução (automação, início, fim, resultado ok/atenção/falha e resumo curto) para o orquestrador aplicar como evento; você não escreve esse registro direto em arquivo compartilhado. Sem registro aplicado, o painel nunca mostra verde.
