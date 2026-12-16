---
name: "auditar-repositorio"
description: "Auditar repositório somente leitura e propor tarefas de backlog"
agent: "agent"
---

# Auditoria somente leitura

Siga `knowledge/processos/auditoria-periodica.md`, fonte normativa para método, amostragem, severidade, achados e relatório. Em divergência, prevalece o procedimento; registre-a.

**Entradas:**
Registre repositório, escopo, data, branch/commit-base e relatório anterior. Leia instruções, `AGENTS.md` e `knowledge/INDEX.md`; anote ausências.

## Execução
- Inspecione 100% dos arquivos alterados e configurações críticas; amostre o restante por área e declare limites.
- Verifique evidências em arquivos, testes, workflows, histórico e runs. Separe confirmado, hipótese e Validar.
- Cubra todo o escopo do procedimento, inclusive catálogo/INDEX vencido (VTX-300) e duração/instabilidade do CI.
- Rode apenas comandos já disponíveis; ferramenta ausente = não executada. Não instale, baixe nem execute código de terceiros.
- Regra: não altere arquivos, não crie tarefas e não abra PR; não acesse credenciais, faça deploy ou escrita externa. Compare achados com backlog/PRs existentes.

## Registro e entrega
Use Crítico (P0), Alto (P1), Médio (P2), Baixo (P3) ou Validar. Para cada achado, registre ID, estado, evidência reproduzível, impacto, reprodução, recomendação, critério de aceite, responsável/papel, tarefa ou descarte justificado e referência de fechamento quando existir.
Entregue relatório separado em `docs/auditorias/auditoria-<escopo>-AAAA-MM-DD.md`, conforme o procedimento, com a tabela de achados no formato validável por `scripts/validar_auditoria_periodica.py` (o orquestrador roda o validador ao registrar o ciclo). Inclua método/amostra, comandos/resultados, limitações, resumo por severidade, disposição, revisão independente e próximos passos.
O auditor não atualiza diário/backlog. Após revisão independente, o orquestrador registra os resultados em tarefa/PR separado. Decisões A2 exigem aprovação explícita do Samuel. Não faça merge; a auditoria não autoriza merge. Não gere custos.

## Handoff ao encerrar
A auditoria é somente leitura e não cria tarefas nem PR. Se o relatório for entregue a outro agente para continuidade, produza o payload conforme `knowledge/processos/handoff.schema.json` e valide com `python scripts/validar_handoff.py caminho/do-handoff.yaml`. Não invente destinatário, dono, pendência ou evidência; se não houver transferência, não crie handoff artificial.
