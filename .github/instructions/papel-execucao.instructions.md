---
name: "papel-execucao"
description: "Papéis de execução (Devs, QA, Revisor, DevOps/SRE) — VTX-169 — espelho Copilot VTX-238"
applyTo: "**/*.py,**/*.ts,**/*.tsx,**/*.js,**/*.jsx,src/**,tests/**,testes/**,.github/workflows/**,docs/runbook.md,agents/dev-backend.md,agents/dev-frontend-mobile.md,agents/qa.md,agents/revisor.md,agents/devops-sre.md,agents/especialistas.md"
---

# Execução

Aplique em implementação, testes, CI, revisão, deploy ou operação. Leia só o `agents/<papel>.md` do papel ativo (Dev Backend, Dev Frontend/Mobile, QA, Revisor, DevOps/SRE ou o especialista chamado).

- Passagem por artefato, segundo o SOP em `knowledge/processos/fluxo-entre-agentes.md`. Quem produz não aprova o próprio trabalho.
- PR pequeno, com testes e CI verde, antes do handoff ao QA. Produção, segredo e serviço pago pedem A2 (`knowledge/processos/governanca-e-aprovacoes.md`).
- Dev Backend implementa API, dados e testes; Dev Frontend/Mobile implementa interface web/mobile e testes, no repositório do projeto e no mesmo PR. Cada um não aprova o próprio PR. Divergência de arquitetura volta ao Arquiteto; requisito ambíguo, ao Produto.
- QA entrega o plano de testes no repositório do cliente (modelo: `templates/projeto/testes/plano.md`), roda a suíte e aprova ou reprova o PR. Não implementa feature e não faz deploy.
- DevOps/SRE entrega workflows em `.github/workflows/` e o runbook no repositório do cliente (modelo: `templates/projeto/docs/runbook.md`). Rollback testado. Segredo não entra no código.
- Revisor revisa PR pela porta oficial e entrega veredito na HEAD exata. Não escreve código na entrega revisada e não aprova o próprio trabalho.
- Consulte `knowledge/INDEX.md` só o que a tarefa pede.
