---
name: "registrar-diario"
description: "Registrar o diário do plano do projeto com status efetivo correto"
agent: "agent"
---

# Registrar o diário do backlog

Registre a mudança de status indicada pelo Samuel em `docs/plano.md`.

Entradas: id da tarefa, novo status (`a fazer`, `em andamento`, `concluído`, `aguardando` ou `cancelado`) e a evidência (PR, commit, teste ou decisão).

Faça:
1. Atualize o status da tarefa em `docs/plano.md` e acrescente a evidência nas notas, sem apagar o histórico.
2. `aguardando` e `cancelado` exigem motivo nas notas; tarefa A2 `concluído` exige a aprovação registrada nas notas.
3. Nenhum dado sensível no título da tarefa; detalhe vai nas notas.
4. Confira se o plano continua coerente: dependências, status e evidências batem.

Pare e peça aprovação ao Samuel (A2) se o registro implicar mudança de escopo, prioridade estratégica ou decisão que ainda não foi tomada. Este prompt não autoriza merge, deploy nem gasto.
