---
name: "papel-execucao"
description: "Papéis de execução (Devs, QA, DevOps/SRE) — VTX-169 — espelho Copilot do cliente"
applyTo: "**/*.py,**/*.ts,**/*.tsx,**/*.js,**/*.jsx,src/**,tests/**,testes/**,.github/workflows/**,docs/runbook.md"
---

# Execução

Aplique em implementação, testes, CI, deploy ou operação. A governança A0–A3 está em `AGENTS.md`.

- Passagem por artefato. Quem produz não aprova o próprio trabalho.
- PR pequeno, com testes e CI verde, antes do handoff ao QA. Produção, segredo e serviço pago pedem A2 (`AGENTS.md`).
- Dev implementa no repositório, com teste no mesmo PR. Divergência de arquitetura volta ao Arquiteto; requisito ambíguo, ao Produto.
- QA entrega `testes/plano.md`, roda a suíte e aprova ou reprova o PR. Não implementa feature e não faz deploy.
- DevOps/SRE entrega workflows em `.github/workflows/` e o runbook em `docs/runbook.md`. Rollback testado. Segredo não entra no código.
