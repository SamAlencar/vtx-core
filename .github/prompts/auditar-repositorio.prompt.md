---
name: "auditar-repositorio"
description: "Auditar um repositório da VTX somente leitura e propor tarefas de backlog"
agent: "agent"
---

# Auditar repositório somente leitura

Audite o repositório indicado pelo Samuel somente leitura: não altere arquivo, não abra PR, não mude configuração. O entregável é um relatório com achados e propostas de tarefa.

Entradas: repositório, escopo da auditoria e o que já se sabe dele (`AGENTS.md`, `knowledge/INDEX.md` e backlog, quando existirem).

Confira, citando caminho e linha de cada achado:
1. Organização contra o objetivo declarado: estrutura, fonte única, documento órfão ou duplicado.
2. Erros e falhas: caminho citado inexistente, teste que não roda, CI vermelho ou ausente, regra contraditória.
3. Segurança e governança: segredo versionado, permissão ampla, produção sem portão, dado pessoal fora do lugar.
4. Melhorias com custo e benefício estimados, separando correção de aperfeiçoamento.

Entregue os achados por severidade e, para cada um que merecer, a proposta de tarefa no formato do backlog (título, fase, área, prioridade sugerida, entregável, aceite), sem inserir nada no backlog por conta própria. Pare e peça aprovação ao Samuel (A2) antes de qualquer escrita, gasto, comunicação externa ou acesso a credencial. Este prompt não autoriza merge, deploy nem gasto.
