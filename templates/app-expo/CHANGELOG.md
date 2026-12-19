# Changelog — template app-expo

## 1.1.0 — 2026-12-19

- Método de integração 1 PR por vez no `AGENTS.md` do esqueleto: produção em paralelo em áreas disjuntas, pacotes
  inteiros prontos sem abrir PR, só 1 PR aberto por vez por
  repositório sobre a branch principal atual, orquestrador
  controlando a vaga, revisão independente e CI verde na HEAD
  exata (decisões de Samuel em 2026-12-19; fonte canônica: SOP
  entre agentes, §4.1, no `vtx-core`).
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente; copiar a seção nova para o `AGENTS.md` do
  projeto manualmente na próxima sincronização de regras.

## 1.0.3 — 2026-12-19

- Terceiro endurecimento fail-closed (VTX-203, parcial nomeada,
  produtor watchdog 09:50): o `.gitignore` passa a ignorar
  `password`/`passwd` em qualquer extensão da classe, a mesma classe
  em `.properties`/`.xml`/`.conf`/`.cfg`, chave de
  acesso/assinatura/criptografia (`access-key`, `signing_key`,
  `encryption-key`, `chave-de-acesso`), arquivo compactado da mesma
  classe (`credentials.zip`, `token.7z`), `*.env` simples
  (`producao.env`; o exemplo versionável segue `.env.example`),
  `*.log`, `.sentryclirc`/`sentry.properties`, `AuthKey_*` sem `.p8`
  e qualificador antes sem extensão (`my-password`, `backup_token`,
  `release-keystore`), sem sobrebloquear `.env.example`,
  `gradle.properties`, `firebase.json` nem arquivos do esqueleto.
  Demanda real de cliente de app e build de preview EAS em conta
  real seguem não executados; nenhum projeto gerado é atualizado
  automaticamente (copiar as linhas novas manualmente).

## 1.0.2 — 2026-12-19

- Segundo endurecimento fail-closed (VTX-203, parcial nomeada): o
  `.gitignore` passa a ignorar a mesma classe de credencial em outra
  grafia — JSON do Firebase Admin SDK
  (`*firebase-adminsdk*.json`), conta de serviço com sublinhado ou sem
  separador, chave privada genérica (`*.key`, `*.pem`, `*.ppk`,
  `*.kdbx`), `credentials`/`secrets` em YAML/TOML, `auth.json`/
  `token.json`, `.netrc`, `.envrc`, propriedades de assinatura Android
  (`keystore.properties`, `key.properties`, `signing.properties`,
  `local.properties`), chave SSH (`id_rsa` e afins) e backup de editor
  (`*.bak`, `*~`), alinhado ao esqueleto `templates/projeto`. Sondagem
  só com nomes sintéticos via `git check-ignore` reproduziu todos
  livres no 1.0.1; `.env.example` e arquivos do esqueleto seguem livres.
- Revisão independente fechou qualificador antes/depois da mesma
  classe e grafias restantes (`my-credentials.json`,
  `auth-token.json`, `firebase_adminsdk`, `service.account.json`,
  google-services com sufixo, propriedades com qualificador,
  `*.jceks`/`*.bks`/`*.keytab`, backup `*.orig`/`*.swp`, `_netrc`,
  `.npmrc`, `.pypirc`, `.git-credentials`, `.htpasswd`,
  `credentials`/`secrets` sem extensão, `.envrc.local`), sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Revisão complementar fechou singular e sinônimo em português da
  mesma classe (`credential.json`, `credenciais.json`, `senha.json`),
  extensão/formato/backup restantes, chave SSH sem extensão,
  `.yarnrc`/`.authinfo`/`netrc` e `local*.properties`, sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Demanda real de cliente de app e build de preview EAS em conta real
  seguem não executados; nenhum projeto gerado é atualizado
  automaticamente (copiar as linhas novas do `.gitignore` manualmente).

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
- Revisão complementar fechou singular e sinônimo em português da
  mesma classe (`credential.json`, `credenciais.json`, `senha.json`),
  extensão/formato/backup restantes, chave SSH sem extensão,
  `.yarnrc`/`.authinfo`/`netrc` e `local*.properties`, sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Demanda real de cliente de app e build de preview EAS em conta real
  seguem não executados; nenhum projeto gerado é atualizado
  automaticamente (copiar as linhas novas do `.gitignore` manualmente).

## 1.0.0 — 2026-12-17

- Esqueleto inicial de preparação (VTX-203, parcial nomeada): Expo SDK 58,
  React Native 0.88, Expo Router, tela e componente sintéticos, teste de
  exemplo, CI com lint, typecheck e testes e `eas.json` só com o perfil
  `preview` como modelo, sem conta, projeto EAS ou `projectId` real.
- Revisão complementar fechou singular e sinônimo em português da
  mesma classe (`credential.json`, `credenciais.json`, `senha.json`),
  extensão/formato/backup restantes, chave SSH sem extensão,
  `.yarnrc`/`.authinfo`/`netrc` e `local*.properties`, sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Demanda real de cliente de app e build de preview EAS em conta real não
  foram executados; nenhum projeto gerado é atualizado automaticamente.
