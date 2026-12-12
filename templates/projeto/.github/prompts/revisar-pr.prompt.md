---
name: "revisar-pr"
description: "Revisar um PR do projeto pela porta oficial, sem autoaprovação"
agent: "agent"
---

# Revisar PR pela porta oficial

Revise o PR indicado pelo Samuel seguindo a porta em a porta de merge do `AGENTS.md` e a governança em a governança A0–A3 do `AGENTS.md`. Você é o revisor: não corrija o código neste papel e não aprove PR que você mesmo produziu.

Entradas: número do PR, tarefa correspondente no plano e critério de aceite.

Confira, na HEAD exata do PR:
1. CI verde em todos os jobs obrigatórios, nessa HEAD.
2. Diff dentro do escopo da tarefa; entregável, testes e diário coerentes com o aceite.
3. Nenhum segredo, credencial ou dado pessoal no diff; nenhum caminho citado inexistente.
4. Classe de risco: regra/permissão/ferramenta de agente pede etiqueta "precisa do Samuel"; produção, dinheiro, comunicação externa e dado pessoal são A2 do Samuel, não do revisor; achou um desses sem aprovação registrada, reprove e escale.

Entregue o veredito como comentário no PR, primeira linha no formato de veredito do `AGENTS.md`, citando a HEAD exata revisada entre crases. Ressalva aplicada pelo autor pede veredito novo na HEAD nova. Este prompt não autoriza merge, deploy nem gasto: merge é só por a porta de merge combinada com o Samuel depois do veredito aprovado.
