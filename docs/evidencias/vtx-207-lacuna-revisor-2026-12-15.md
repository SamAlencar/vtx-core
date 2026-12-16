# VTX-207 — lacuna real no papel do revisor

Data: 2026-12-15 (operação) / registro em 2026-12-16

## Lacuna observada no projeto real

Na operação paralela do próprio `vtx-core` em 2026-12-15, Samuel decidiu
(21:47 e, supersedendo a divisão anterior, 17:07) que o revisor corrige o PR
em revisão — inclusive CI vermelho —, sincroniza com a `main`, regenera o
ROADMAP pelo gerador oficial se necessário, registra a correção, dá o
veredito na HEAD final exata e mescla sequencialmente, sem devolver ao
produtor e sem ampliar escopo nem executar decisão A2.

O arquivo do papel, `agents/revisor.md`, dizia o contrário: que o revisor
"não altera a implementação revisada" e "não faz merge manual". Um agente
novo carregando só esse arquivo recusaria exatamente o trabalho que a
operação real exige dele — a lacuna que a VTX-207 manda esperar aparecer
antes de detalhar `agents/*.md`.

## Detalhe aplicado

Somente `agents/revisor.md` foi detalhado, sem camada paralela às regras já
existentes:

- permissão de escrita na branch em revisão para as correções do papel;
- correção de achados e de CI vermelho pelo revisor, sincronização com a
  `main`, ROADMAP somente pelo gerador oficial, CI verde na HEAD final
  exata, correção registrada no veredito e merge sequencial confirmado;
- produtor não revisa nem mescla o próprio PR;
- limites preservados: sem ampliar escopo, sem A2/A3, produção, gasto,
  credencial, dado pessoal ou mudança administrativa; bloqueio que exige
  decisão do Samuel para e mantém a tarefa parcial nomeada.

## Aceite conferido

- Um projeto real justifica o detalhe: a operação de revisão do
  `vtx-core` em 2026-12-15, com a decisão registrada acima.
- VTX-039 a VTX-046 e VTX-182 conferidas `cancelado` no mestre
  `backlog/projeto.yaml` sobre a main `6804e376`; nenhuma foi reaberta.
- `tests/test_papel_revisor.py` trava o contrato: o papel autoriza
  corrigir e mesclar nas condições acima e não volta a proibir alterar a
  implementação revisada nem fazer merge.
- Nenhum outro papel foi detalhado sem lacuna observada; a tabela de
  Recursos não foi tocada porque a lacuna não era de recursos.

## Limites

Este detalhe registra a governança vigente da fase atual; se Samuel mudar
a regra de correção/merge, o papel deve ser atualizado na mesma decisão.
Identidade distinta do revisor no portão de merge segue sendo a VTX-227,
não esta tarefa. Sem A2, custo, conta, segredo, dado pessoal ou publicação.
