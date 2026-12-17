---
name: "revisar-pr"
description: "Revisar um PR da VTX pela porta oficial, sem autoaprovação"
agent: "agent"
---

# Revisar PR pela porta oficial

Revise o PR indicado pelo Samuel seguindo a porta em `knowledge/processos/porta-para-producao.md` e a governança em `knowledge/processos/governanca-e-aprovacoes.md`. Você é o revisor: não corrija o código neste papel e não aprove PR que você mesmo produziu.

Entradas: número do PR, tarefa correspondente no backlog e critério de aceite.

Antes da revisão, valide o handoff recebido quando houver transferência entre agentes:
- O contrato canônico é `knowledge/processos/handoff.schema.json`, explicado em `knowledge/processos/handoff.md`.
- Execute `python scripts/validar_handoff.py caminho/do-handoff.yaml` na raiz do núcleo.
- Se o payload estiver ausente quando a transferência exigir handoff, inválido ou sem evidência, recuse a transferência/revisão como não pronta e devolva ao emissor; não presuma campos, não complete dados por inferência e não contorne o validador.
- Esses caminhos são do núcleo VTX; não os replique em templates de cliente onde não existem.

Confira, na HEAD exata do PR:
1. CI verde em todos os jobs obrigatórios, nessa HEAD.
2. Diff dentro do escopo da tarefa; entregável, testes e diário coerentes com o aceite.
3. Nenhum segredo, credencial ou dado pessoal no diff; nenhum caminho citado inexistente.
4. Registro de frequência de acesso do produtor presente e válido em `registro/frequencia-acesso/AAAA-MM.jsonl`, com lacunas declaradas; registre também a sua execução de revisão (papel revisor) no mesmo arquivo. Sem registro, a entrega está incompleta.
5. Classe de risco: regra/permissão/ferramenta de agente pede etiqueta "precisa do Samuel"; produção, dinheiro, comunicação externa e dado pessoal são A2 do Samuel, não do revisor; achou um desses sem aprovação registrada, reprove e escale.

Entregue o veredito como comentário no PR, primeira linha no formato de veredito de `knowledge/processos/porta-para-producao.md`, citando a HEAD exata revisada entre crases. Ressalva aplicada pelo autor pede veredito novo na HEAD nova.

**Integração:** o produtor nunca integra o próprio PR. Depois de confirmar CI verde e veredito **Aprovado** na HEAD exata (ou o aval delegado aplicável em PR com a etiqueta "precisa do Samuel"), somente o verificador autorizado integra manualmente pela API do GitHub. **Auto-merge é proibido.** Este prompt não autoriza merge pelo produtor, deploy nem gasto. `scripts/mesclar_pr.sh <n>` é ferramenta auxiliar opcional; não é caminho exclusivo, não substitui a autoridade do verificador e não é requisito para a integração pela API.
