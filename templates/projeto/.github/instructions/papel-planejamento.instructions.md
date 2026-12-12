---
name: "papel-planejamento"
description: "Papéis de planejamento (Orquestrador, Produto, Arquiteto) — VTX-169 — espelho Copilot do cliente"
applyTo: "docs/produto/**,docs/arquitetura.md,docs/adr/**,docs/plano.md,**/PRD.md,**/prd.md"
---

# Planejamento

Aplique em triagem, requisitos, arquitetura ou planejamento. A governança A0–A3 está em `AGENTS.md`.

- Passagem por artefato. Quem produz não aprova o próprio trabalho.
- Escopo, comunicação externa, gasto e produção pedem A2 (`AGENTS.md`).
- Produto entrega `docs/produto/PRD.md` e histórias com aceite testável. Não inventa requisito: devolve com pergunta.
- Arquiteto entrega `docs/arquitetura.md` e `docs/adr/0000-modelo.md`. Decisão relevante e reversível é A1 e vai a ADR.
- Orquestrador fatia em tarefas de um PR e atualiza `docs/plano.md`. Sem merge de código e sem deploy.
