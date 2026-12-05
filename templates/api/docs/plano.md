# Plano — __NOME_DO_PROJETO__

Plano do incremento (Orquestrador). Uma fatia por PR.

## Incremento 1

- [ ] Preencher o PRD e a arquitetura
- [ ] Escrever o contrato (`src/contrato/`) e revisar antes do código
- [ ] Trocar o exemplo `itens` pelo primeiro recurso real, com teste de contrato
- [ ] Primeira entrega com CI verde

Pipeline: `npm ci && npm run lint && npm run typecheck && npm test && npm run openapi:check && npm run build`.
