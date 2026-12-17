# Runbook — __NOME_DO_PROJETO__

Operação do app (DevOps/SRE).

## Rodar

- Local: `npm ci && npm start` (Expo Go ou build de desenvolvimento).
- Qualidade: `npm run lint && npm run typecheck && npm test`, igual ao CI
  em `.github/workflows/ci.yml`.

## Build de preview

O `eas.json` só tem o perfil `preview` como modelo, sem conta nem
`projectId`. Build de preview em conta EAS real, perfil de produção,
envio às lojas e OTA são A2 (Samuel): conta, custo, credencial de
assinatura e quem recebe o binário. Nada é publicado por este template.
Credencial de assinatura nunca entra no repositório.

## Incidentes

Sem operação real ainda. Quando houver usuários, registrar aqui canal,
versão mínima suportada, como forçar atualização e o registro curto de
pós-morte de SEV1/SEV2, sem dado pessoal nem segredo.

## Dependências

`npm audit --omit=dev` sem alerta antes de cada entrega, ou alerta
registrado aqui com motivo e prazo. Atualizar o SDK é incremento próprio:
`npx expo install expo@^<sdk> --fix`, testes e aparelho real.

## Contrato de qualidade VTX

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: nao_aplicavel
justificativa: "Operação ainda não iniciada; instruções serão revistas antes do go-live."
responsavel: "DevOps/SRE"
evidencia: "Critérios de ativação e operação serão conferidos no primeiro go-live."
gate: "Revisar e aprovar o runbook antes de habilitar ambiente operacional."
-->
