---
name: "stack-react-native"
description: "React Native com Expo (padrão VTX) — VTX-138 — espelho Copilot VTX-238"
applyTo: "**/app.json,**/app.config.*,**/eas.json,**/metro.config.*,templates/app-expo/**,apps/mobile/**"
---

# React Native e Expo

Estende `.github/instructions/stack-react.instructions.md` no que não é web. Fonte: `knowledge/tecnologia/mobile.md` e `knowledge/ferramentas/mobile/expo.md`.

- App de loja só com ADR; senão, PWA.
- `expo-router` para rotas; módulo nativo com `npx expo install`; código nativo próprio só com ADR.
- Rede ruim é o normal: estados de carregando, erro e vazio, nova tentativa nas leituras, rascunho local e envio idempotente.
- `EXPO_PUBLIC_*` é público; sessão em `expo-secure-store`; regra sensível e pagamento no servidor.
- Permissão pedida no momento do uso, com o motivo; negar não trava o app.
- Padrões nativos: áreas seguras, voltar do sistema no Android, alvo ≥ 44 pt/48 dp, `accessibilityLabel` em ícone, fonte grande.
- OTA só para JS com `runtimeVersion` certo; mudança nativa pede binário novo. Loja e custo são A2.
- API só muda de forma aditiva; o app checa a versão mínima.
