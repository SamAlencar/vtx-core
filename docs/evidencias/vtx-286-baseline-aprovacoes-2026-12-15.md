# VTX-286 — baseline inicial de aprovações por entrega

Data da coleta: 2026-12-15 (horário local de Brasília). Repositório de consolidação: `SamAlencar/vtx-core`.

## Método e janela

- Marco inicial: merge do PR #242 em 2026-12-14 11:39:49Z, que definiu o protocolo da VTX-286.
- Amostra: as cinco primeiras entregas de tarefas que passaram a concluídas depois desse marco: VTX-086, VTX-087, VTX-088, VTX-115 e VTX-089.
- A conclusão das cinco foi reconciliada no PR #320, mergeado em 2026-12-14 23:19:02Z. Foram consultados os registros de backlog e os PRs/CI/vereditos citados no corpo do PR #320.
- A VTX-287 não entra: sua entrega funcional foi o PR #241, anterior ao marco; PR #243 apenas sincronizou o status. A VTX-264 também não entra: sua entrega original foi o PR #177, anterior ao marco; o PR #339 apenas sincronizou o status mestre.
- Contagens não misturam pedido, aprovação e revisão. Um ID A2 repetido em cinco tarefas é um único ato de autorização com cinco vínculos, não cinco decisões.

## Amostra auditável

| Tarefa | Entrega/PR de origem | Merge/CI da entrega | A2 vinculado | Pedido A2 específico | Revisão independente |
|---|---|---|---|---:|---|
| VTX-086 | `SamAlencar/vtx-acompanhamento#1` | merge `273a03fe`; CI 49402954315 success | A2-2026-001 | 0 | APROVADO — comentário #7715537909; Samuel aprovou H1–H4/critério/apetite no #7714928735 |
| VTX-087 | `SamAlencar/vtx-acompanhamento#2` | merge `fc47e956`; CI 49411200127 1/1 | A2-2026-001 | 0 | APROVADO — comentário #7716385679 |
| VTX-088 | `SamAlencar/vtx-core#304` | merge `c485650d`; CI 49390312528 18/18 | A2-2026-001 | 0 | APROVADO — comentário #7713669816 |
| VTX-115 | `SamAlencar/vtx-core#313` e `SamAlencar/plataforma-projetos#3` | merges `ce4e9f3e` e `6f2e1ee6`; CI 49409453077 18/18 no PR principal | A2-2026-001 | 0 | APROVADO — comentários #7716182346 e #7716712254 |
| VTX-089 | `SamAlencar/vtx-acompanhamento#3` | merge `48b4dd4c`; CI 49414948675 1/1 | A2-2026-001 | 0 | APROVADO — comentário #7716847569 |

## Resultado

| Indicador | Resultado | Interpretação |
|---|---:|---|
| Entregas na amostra | 5 | Cinco tarefas distintas concluídas |
| Pedidos A2 específicos por entrega | 0 | Nenhuma das cinco exigiu nova decisão A2 própria |
| Pedido A2 de fase | 1 | Liberação F11, anterior às entregas |
| IDs A2 distintos vinculados | 1 | A2-2026-001, referenciado em cinco entregas |
| Vínculos tarefa–ID A2 | 5 | Um vínculo por tarefa; não são cinco aprovações |
| Revisões independentes aprovadas | 6/6 PRs | Cinco tarefas; VTX-115 teve revisão no PR principal e no auxiliar |
| Agrupamentos A0/A1 observados | Não medido | Os registros não demonstram operações relacionadas e reversíveis de mesmo escopo |
| Oportunidades de agrupamento A0/A1 | Não medido | Ausência de evidência não significa ausência de oportunidade |

A A2-2026-001 foi uma decisão única de liberação da fase F11. O registro de decisão e os diários vinculam esse ID às cinco tarefas; a contagem preserva a distinção entre autorização de fase e pedidos A2 específicos por entrega. A aprovação do Samuel no PRD da VTX-086 é evidência de aceite de hipóteses/critério, não uma segunda decisão A2 nem uma substituição da revisão independente.

## Fontes primárias

- PR #242 — protocolo VTX-286: https://github.com/SamAlencar/vtx-core/pull/242
- PR #320 — reconciliação das cinco entregas: https://github.com/SamAlencar/vtx-core/pull/320
- Registro A2: `backlog/decisoes.yaml`, ID `A2-2026-001`.
- Diário: `backlog/2026-12-14.yaml`, entradas VTX-086/087/088/089/115.
- Vereditos independentes e CI por entrega: comentários identificados na tabela e no corpo do PR #320.

## Limites e decisão

- A amostra é pequena (n=5), concentrada em entregas F11 e uma única autorização de fase; não é taxa histórica geral da empresa.
- Não há base para concluir que agrupamento reduziu quantidade de PRs ou aprovações; nenhuma oportunidade comum A0/A1 foi comprovada no recorte.
- A regra continua: agrupar somente A0/A1 relacionados, reversíveis e no mesmo escopo; manter cada ação A2 itemizada com pedido, resposta e evidência próprios; revisão independente continua separada e exigida.
- A baseline não altera autoridade, limites A2/A3, nem autoriza deploy, produção, gasto, comunicação externa ou tratamento de dados pessoais.
- Com a baseline medida e a regra de agrupamento restrita a A0/A1 relacionadas, reversíveis e no mesmo escopo (§4.1), sem enfraquecer A2 nem a revisão independente, a VTX-286 é concluída com evidência neste pacote, após revisão independente na HEAD final.
