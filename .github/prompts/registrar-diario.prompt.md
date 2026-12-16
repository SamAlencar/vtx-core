---
name: "registrar-diario"
description: "Registrar o diário do backlog da VTX com status efetivo correto"
agent: "agent"
---

# Registrar o diário do backlog

Registre a mudança de status indicada pelo Samuel no diário do backlog, seguindo `backlog/SCHEMA.md`.

Entradas: id da tarefa, novo status (`a fazer`, `em andamento`, `concluído`, `aguardando` ou `cancelado`) e a evidência (PR, commit, teste ou decisão).

Faça:
1. Acrescente a entrada em `backlog/AAAA-MM-DD.yaml` de hoje, sem reescrever entradas antigas; o status efetivo é o do diário mais recente que cita o id.
2. `aguardando` e `cancelado` exigem motivo nas notas; tarefa A2 `concluído` exige bloco `aprovacao` com pedido, resposta e evidência no mestre.
3. Título, área e fase são campos públicos do painel: nenhum dado sensível neles; detalhe vai em `notas`.
4. Se o mestre `backlog/projeto.yaml` mudou, rode `python scripts/gerar_roadmap.py` e confira `python scripts/validar_backlog.py`.

Pare e peça aprovação ao Samuel (A2) se o registro implicar mudança de escopo, prioridade estratégica ou decisão que ainda não foi tomada. Este prompt não autoriza merge, deploy nem gasto.


## Handoff ao encerrar
Registrar o diário pelo próprio agente não é transferência de responsabilidade. Se a atualização ou a continuidade for delegada a outro agente, anexe payload conforme `knowledge/processos/handoff.schema.json` e valide com `python scripts/validar_handoff.py caminho/do-handoff.yaml`; não crie handoff artificial quando não houver transferência.
