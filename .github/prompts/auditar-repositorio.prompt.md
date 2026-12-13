---
name: "auditar-repositorio"
description: "Auditar um repositório da VTX somente leitura e propor tarefas de backlog"
agent: "agent"
---

# Auditar repositório somente leitura

Siga obrigatoriamente o procedimento normativo `knowledge/processos/auditoria-periodica.md`. Ele é a fonte de verdade para método, amostragem, severidade, disposição dos achados e formato do relatório. Se este prompt e o procedimento divergirem, prevalece o procedimento; registre a divergência como achado.

Audite o repositório indicado pelo Samuel **somente leitura**: não altere arquivos, não abra PR, não mude configuração, não instale dependências, não acesse credenciais, não execute deploy e não envie comunicação externa. O entregável é um relatório separado, sem gravá-lo no repositório durante a auditoria.

## Entradas obrigatórias

Registre repositório, escopo, data, commit-base/branch e relatório anterior usado para comparação. Leia as instruções do repositório, `AGENTS.md` e `knowledge/INDEX.md` antes de explorar arquivos. Se algum item não existir, registre como ausente.

## Execução

- Inspecione 100% dos arquivos alterados desde a auditoria anterior e 100% das configurações críticas de segurança, permissões, CI e governança dentro do escopo.
- Para documentos e templates não alterados, selecione ao menos um representante por área e siga referências de entrada/saída; declare limites e exclusões da amostra.
- Verifique evidências diretamente em arquivos, testes, workflows, histórico e execuções. Diferencie defeito confirmado, hipótese e **Validar**.
- Cubra o escopo mínimo do procedimento, inclusive catálogo/INDEX com revisão vencida (relacionando à VTX-300, sem duplicar seu validador) e duração/instabilidade do CI.
- Execute somente os comandos de referência que já estejam disponíveis no ambiente. Ferramenta ausente significa “não executada”; não baixe nem instale.
- Não execute código de terceiros, migrações, escrita externa ou ações destrutivas.
- Compare achados com tarefas e PRs existentes antes de propor item novo.

## Severidade obrigatória

Classifique cada achado usando a escala do procedimento:
- **Crítico (P0)**
- **Alto (P1)**
- **Médio (P2)**
- **Baixo (P3)**
- **Validar** quando a evidência for insuficiente.

A severidade representa impacto e urgência, não tamanho de implementação.

## Registro obrigatório por achado

Inclua ID estável (A-001...), severidade, estado (confirmado/hipótese/validar), evidência reproduzível (caminho/linha, commit, execução ou referência), descrição, impacto, condição de reprodução, recomendação, critério de aceite, responsável/papel, tarefa VTX existente ou proposta nova. Se não virar tarefa, apresente justificativa de descarte. Registre PR/commit e referência de fechamento apenas quando existirem; achados não corrigidos permanecem pendentes.

## Relatório

Use o modelo e o caminho definidos no procedimento: `docs/auditorias/auditoria-<escopo>-AAAA-MM-DD.md`. Inclua objetivo, data/commit, escopo, método e amostra, comandos/resultados, limitações, resumo por severidade, tabela de achados, disposição, revisão independente e próximos passos. Não invente execução nem declare CI verde com base apenas em testes locais.

## Limite de escrita e fluxo posterior

O auditor não atualiza diário/backlog, não cria tarefas e não abre PR. Primeiro entregue o relatório para revisão independente. Somente depois, o orquestrador, em tarefa/PR separado e pelo fluxo normal de governança, registra no diário/backlog os achados, disposições e próximos passos. Decisões A2 (custos, credenciais, produção, escrita externa, dados pessoais ou mudanças administrativas) exigem aprovação explícita do Samuel. Este prompt não autoriza merge, deploy nem gasto.
