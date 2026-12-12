---
name: "executar-tarefa"
description: "Executar uma tarefa do plano do projeto: plano, branch, testes, registro e PR"
agent: "agent"
---

# Executar tarefa do backlog

Execute a tarefa do plano indicada pelo Samuel (ou a próxima tarefa aberta de `docs/plano.md`, se nenhuma for indicada), seguindo o fluxo e a governança A0–A3 do `AGENTS.md`.

Entradas: id da tarefa, entregável e critério de aceite em `docs/plano.md`; dependências precisam estar `concluído` em `docs/plano.md`.

Faça, nesta ordem:
1. Plano curto em `docs/planos/AAAA-MM-DD-<tarefa>.md`, com decisões A1 registradas e arquivos afetados.
2. Branch a partir de `main` atualizada; nunca push direto em `main`.
3. Implementação mínima do entregável, com teste no mesmo PR e critério verificável.
4. Registro em `docs/plano.md` com o novo status e as notas da entrega.
5. PR pequeno com descrição do que foi entregue e como foi verificado; etiqueta "precisa do Samuel" quando mexer em regra, permissão ou ferramenta de agente.

Pare e peça aprovação ao Samuel (A2) se aparecer: mudança de escopo ou prazo, custo ou serviço pago, produção ou publicação, comunicação externa, dado pessoal, credencial ou permissão nova, ação irreversível. Quem produz não aprova o próprio trabalho: este prompt não autoriza merge, deploy nem gasto.
