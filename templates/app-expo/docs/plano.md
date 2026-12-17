# Plano — __NOME_DO_PROJETO__

Plano do incremento (Orquestrador). Uma fatia por PR.

## Incremento 1

- [ ] Preencher o PRD e a arquitetura com a demanda real do cliente
- [ ] Trocar a tela sintética pelo primeiro fluxo real, com teste
- [ ] Primeira entrega com CI verde (lint, typecheck e testes)
- [ ] Build de preview EAS só após aprovação do Samuel (conta/projeto reais)

Pipeline: `npm ci && npm run lint && npm run typecheck && npm test`.

## Contrato de qualidade VTX

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: aplicavel
responsavel: "Orquestrador"
evidencia: "Incrementos e critérios de aceite registrados neste plano."
gate: "Revisão do plano e dos critérios antes de iniciar o incremento."
-->
