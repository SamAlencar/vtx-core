---
version: 1
id: manutencao-da-base
name: Manutenção da base VTX
description: Análise semanal de frequência, lacunas e reaproveitamento.
schedule:
  kind: cron
  expression: "0 9 * * 1"
  timeZone: local
---
# Manutenção da base VTX

Analise a manutenção da base deste repositório. Leia o registro de frequência de acesso, declarações de reuso, skills, knowledge, scripts, templates e prompts. Conclua o que os números sozinhos não dizem: o que é reaproveitado de verdade, onde agentes consultam e não acham, arquivos sem registro que podem estar mortos ou mal roteados, prompts que geram retrabalho e aprendizados que deveriam voltar à base. Frequência declarada não prova desuso. Entregue relatório curto com propostas priorizadas, evidência de cada uma e custo de não fazer. Regras obrigatórias: somente leitura. Não altere arquivos, não abra nem mescle PR, não despache agentes, não decida por Samuel e não execute custo, publicação, segredo, dado pessoal ou mudança administrativa. Entregue o relatório na sessão. Se uma fonte não puder ser lida, nomeie a lacuna em vez de inventar. Separe fato verificado, inferência e proposta. Ao terminar, emita um registro estruturado de execução (automação, início, fim, resultado ok/atenção/falha e resumo curto) para o orquestrador aplicar como evento; você não escreve esse registro direto em arquivo compartilhado. Sem registro aplicado, o painel nunca mostra verde.
