---
name: "executar-tarefa"
description: "Executar uma tarefa do backlog da VTX: plano, branch, testes, diário e PR"
agent: "agent"
---

# Executar tarefa do backlog

Execute a tarefa do backlog indicada pelo Samuel (ou a próxima de `python scripts/proxima_tarefa.py`, se nenhuma for indicada), seguindo `AGENTS.md`, o SOP em `knowledge/processos/fluxo-entre-agentes.md` e a governança em `knowledge/processos/governanca-e-aprovacoes.md`.

Entradas: id da tarefa, entregável e critério de aceite em `backlog/projeto.yaml`; dependências precisam estar `concluído` pelo status efetivo (diário mais recente em `backlog/`).

Faça, nesta ordem:
1. Plano curto em `docs/planos/AAAA-MM-DD-<tarefa>.md`, com decisões A1 registradas e arquivos afetados.
2. Branch a partir de `main` atualizada; nunca push direto em `main`.
3. Implementação mínima do entregável, com teste no mesmo PR e critério verificável.
4. Diário do dia em `backlog/AAAA-MM-DD.yaml` com o novo status e as notas da entrega; `knowledge/INDEX.md` e ROADMAP quando a tarefa pedir.
5. Antes de transferir trabalho a outro agente, produza o payload conforme `knowledge/processos/handoff.schema.json`, documentado em `knowledge/processos/handoff.md`, e valide com `python scripts/validar_handoff.py caminho/do-handoff.yaml`. O payload exige dono, artefato, critério de saída e dúvidas explícitos. Handoff inválido, incompleto ou sem evidência não é transferido.
6. Registro de frequência de acesso da execução em `registro/frequencia-acesso/AAAA-MM.jsonl` (esquema em `registro/frequencia-acesso/esquema.json`): tarefa, projeto, papel, arquivos consultados com tipo, uso (reaproveitado ou só consultado) e utilidade, lacunas encontradas (não achou, desatualizado, incompleto, conflitante), resultado e sucesso do fluxo (desfecho da tarefa, CI, retrabalho de revisão). Sem dado pessoal nem segredo; acesso não registrado não é inferido depois.
7. PR pequeno com descrição do que foi entregue e como foi verificado; etiqueta "precisa do Samuel" quando mexer em regra, permissão ou ferramenta de agente.

Pare e peça aprovação ao Samuel (A2) se aparecer: mudança de escopo ou prazo, custo ou serviço pago, produção ou publicação, comunicação externa, dado pessoal, credencial ou permissão nova, ação irreversível. Quem produz não aprova o próprio trabalho: este prompt não autoriza merge, deploy nem gasto.
