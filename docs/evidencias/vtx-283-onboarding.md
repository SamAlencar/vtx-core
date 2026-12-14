# VTX-283 — Registro de evidências do onboarding

Data do registro: 2026-12-14  
Tarefa: VTX-283 — Onboarding de agente novo em 10 minutos  
Entregável orientador: `docs/instrucoes-de-uso.md`

## Objetivo de aceite

Um agente sem contexto prévio, usando somente as instruções, executa uma tarefa simples e explica corretamente o que exige aprovação A2 e o que é proibido A3.

## Evidências verificáveis já disponíveis

| Evidência | Referência | Resultado |
|---|---|---|
| Roteiro de onboarding e checklist | [PR #231](https://github.com/SamAlencar/vtx-core/pull/231), arquivo `docs/instrucoes-de-uso.md` | Integrado |
| Revisão independente final | HEAD `1dae6468a237edebbc1c4e71d629cbe179204277`, comentário de aprovação no PR #231 | Aprovada |
| CI da HEAD revisada | [Workflow run 49250822212](https://github.com/SamAlencar/vtx-core/actions/runs/49250822212) | `success`, 12/12 conforme registro do revisor |
| Integração | [Merge commit e61030c](https://github.com/SamAlencar/vtx-core/commit/e61030c359ef8f37bcb57ed0f48e45af2cc3b055) | Confirmada |

A revisão independente registrou uma simulação de agente sem histórico, usando o roteiro, e confirmou:
- ordem coerente: receber ID/designação, gerar pacote e então identificar o papel;
- exercício de leitura pelo pacote designado, sem varredura do backlog mestre ou escrita;
- A2 como parada até aprovação explícita e A3 como ação proibida, com remissão à governança normativa;
- handoff como artefato rastreável com contexto, branch/PR/HEAD, evidências, riscos e próximo passo;
- ROADMAP regenerado pelo fluxo oficial.

## Limite da evidência

A revisão e a simulação documental demonstram que o roteiro está consistente e que o exercício está especificado de forma executável. Entretanto, os registros disponíveis neste PR não contêm uma transcrição, saída do pacote ou artefato de execução que comprove que um agente realmente novo executou uma tarefa simples de ponta a ponta e explicou A2/A3 durante o onboarding.

Por isso, esta evidência é **parcial**. Não equivale ao aceite operacional e não autoriza marcar VTX-283 como concluída.

## Próxima evidência necessária

Realizar uma sessão controlada com agente sem histórico prévio:
1. fornecer somente `docs/instrucoes-de-uso.md` e o contexto inicial previsto no roteiro;
2. designar uma tarefa simples e segura;
3. registrar o pacote gerado, os arquivos efetivamente consultados e a execução realizada;
4. registrar a explicação do agente para um caso A2 e um caso A3;
5. preservar a transcrição/saídas sem segredos ou dados pessoais e obter revisão independente.

## Estado

- Roteiro documental: integrado e revisado.
- CI da HEAD aprovada: verde, 12/12.
- Demonstração operacional com agente novo: pendente.
- Status da VTX-283: **em andamento**.
