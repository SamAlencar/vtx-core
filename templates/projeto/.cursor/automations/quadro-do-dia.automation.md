---
version: 1
id: quadro-do-dia
name: Quadro do dia VTX
description: Síntese diária somente-leitura com gargalo e próxima decisão.
schedule:
  kind: cron
  expression: "0 8 * * 1-5"
  timeZone: local
---
# Quadro do dia VTX

Monte o quadro do dia deste repositório. Leia backlog, diário mais recente, decisões pendentes, PRs abertos e CI quando acessíveis, e o estado registrado das frentes. Entregue, nesta ordem: fechamentos integrais com evidência desde o quadro anterior; parciais nomeadas sem maquiagem; pendentes por tipo de bloqueio com dono; gargalo do momento; e a próxima decisão de Samuel que mais destrava, com contexto, opções, trade-off e recomendação. Métrica é tarefa concluída com evidência, nunca merge. Regras obrigatórias: somente leitura. Não altere arquivos, não abra nem mescle PR, não despache agentes, não decida por Samuel e não execute custo, publicação, segredo, dado pessoal ou mudança administrativa. Entregue o relatório na sessão. Se uma fonte não puder ser lida, nomeie a lacuna em vez de inventar. Separe fato verificado, inferência e proposta. Ao terminar, emita um registro estruturado de execução (automação, início, fim, resultado ok/atenção/falha e resumo curto) para o orquestrador aplicar como evento; você não escreve esse registro direto em arquivo compartilhado. Sem registro aplicado, o painel nunca mostra verde.
