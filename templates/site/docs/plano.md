# Plano — __NOME_DO_PROJETO__

Plano do incremento (Orquestrador). Uma fatia por PR.

## Incremento 1

- [ ] Preencher o PRD, os textos da landing e o aviso de privacidade
- [ ] Escolher o destino do formulário de contato (A2) e registrar em ADR
- [ ] Subir o preview (A2, ver [runbook](runbook.md))
- [ ] Primeira entrega com CI verde (Lighthouse ≥ 90)

Build: `npm ci && npm run lint && npm run typecheck && npm test && npm run build && npm run lighthouse`.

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
