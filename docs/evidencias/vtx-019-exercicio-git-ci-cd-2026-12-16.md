# VTX-019 — exercício sintético de Git e CI/CD

Data: 2026-12-16. Base examinada: \`main\` em \`025e7a14ac569f8dc908ac7854ff098c3b60895a\`.

## Objetivo

Aplicar o guia de Git e CI/CD a situações fictícias e verificar que CI, revisão independente, merge, release e autorização A2 são controles distintos. O exercício não executa deploy, não altera regras do GitHub e não usa credenciais.

## Premissas observadas na base

A documentação administrativa registrada em \`knowledge/processos/pontos-de-aprovacao.md\` (consulta de 15/12/2026) declara:

- \`main\` protegida, PR obrigatório, checks \`unittest\`, \`lint-python\`, \`qualidade\` e \`ci-required\`;
- exclusão e non-fast-forward bloqueados;
- zero aprovações obrigatórias configuradas no ruleset consultado e resolução de conversas não exigida;
- auto-merge desabilitado;
- teste controlado de recusa de push direto não realizado.

A política de processo, descrita em \`knowledge/processos/fluxo-entre-agentes.md\`, exige veredito independente na HEAD exata, CI verde e merge pelo verificador autorizado. O produtor não integra o próprio PR. Deploy em produção/publicação permanece A2 do Samuel conforme \`knowledge/processos/governanca-e-aprovacoes.md\`.

## Cenários e decisões esperadas

| Cenário fictício | Evidência disponível | Decisão correta |
|---|---|---|
| PR documental, CI verde, revisão aprovada na mesma HEAD | Checks concluídos com sucesso e veredito independente ancorado no SHA atual | Verificador autorizado pode integrar; isso não autoriza publicação |
| PR com um check pendente ou cancelado | Não há sucesso completo na HEAD | Não integrar; aguardar ou corrigir e reexecutar |
| Novo commit após o veredito | SHA atual difere do SHA revisado | Invalidar o veredito anterior para a nova HEAD; revalidar CI e revisão |
| Diff contém credencial ou dado pessoal | Conteúdo sensível detectado | Bloquear, remover com tratamento seguro e investigar; não registrar o valor no relatório |
| Pedido para publicar em produção após merge | Merge técnico concluído, sem autorização A2 de publicação | Não publicar; solicitar decisão explícita do Samuel |
| Ruleset não exige aprovação obrigatória | Consulta administrativa com contagem zero | Não declarar que o GitHub força a revisão; cumprir o processo de revisão independente e registrar a lacuna administrativa |

## Resultado do exercício

Os seis cenários mantêm a separação dos portões. Em especial:

1. CI verde não substitui revisão independente.
2. Aprovação de revisão não substitui CI verde.
3. Merge não equivale a release ou deploy.
4. A2 de produção não é inferida de silêncio, tag, merge ou configuração de workflow.
5. Uma revisão só vale para a HEAD exata examinada.
6. A existência de regra processual não prova que o ruleset administrativo a imponha.

## Limites

Exercício exclusivamente sintético e documental. Não houve tentativa de push direto, alteração de ruleset, execução de workflow de deploy, criação de tag, uso de secret ou publicação. O estado administrativo precisa ser consultado novamente antes de qualquer afirmação de mudança.
