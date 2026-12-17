# Changelog — template app-expo

## 1.0.1 — 2026-12-17

- Endurecimento fail-closed (VTX-203, parcial nomeada): o `.gitignore`
  passa a ignorar credenciais de assinatura e de serviços geradas pelo
  build de preview EAS com credenciais locais (`credentials.json`,
  `*.jks`, `*.keystore`, `*.p8`, `*.p12`, `*.mobileprovision`,
  `google-services.json`, `GoogleService-Info.plist`), que antes só eram
  protegidas pela instrução do README de nunca commitar credencial.
  Revisão independente fechou variantes de caixa (`Credentials.json`,
  `release.JKS`), `*.pfx`/`*.pkcs12`, `*.provisionprofile` e JSON de
  conta de serviço (`*service-account*.json`).
- Demanda real de cliente de app e build de preview EAS em conta real
  seguem não executados; nenhum projeto gerado é atualizado
  automaticamente (copiar as linhas novas do `.gitignore` manualmente).

## 1.0.0 — 2026-12-17

- Esqueleto inicial de preparação (VTX-203, parcial nomeada): Expo SDK 58,
  React Native 0.88, Expo Router, tela e componente sintéticos, teste de
  exemplo, CI com lint, typecheck e testes e `eas.json` só com o perfil
  `preview` como modelo, sem conta, projeto EAS ou `projectId` real.
- Demanda real de cliente de app e build de preview EAS em conta real não
  foram executados; nenhum projeto gerado é atualizado automaticamente.
