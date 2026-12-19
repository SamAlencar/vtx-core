# Changelog dos templates

## 2026-12-19 — conjunto compartilhado 1.1.0 e esqueleto projeto 1.3.0 (VTX-252, parcial nomeada)

- Novo arquivo gerido `.github/workflows/varredura-segredos.yml`:
  todo projeto gerado pelo bootstrap, de qualquer tipo, nasce com a
  varredura de segredos do histórico completo no próprio CI (push e
  disparo manual, somente leitura, Gitleaks fixado, supressão pelo
  alvo desligada, saída sanitizada regra/commit/contagem), cumprindo
  a decisão de Samuel de 2026-12-19 de que todo repositório de
  cliente entra na varredura desde a criação, sem indicação caso a
  caso, inventário central nomeando clientes ou token entre
  repositórios. Antes, o esqueleto `projeto` não tinha Gitleaks no CI
  e os demais varriam só a ponta (checkout sem histórico completo).
- Impacto em projetos já gerados: a sincronização de regras entrega
  o workflow novo e a verificação de inventário alerta cliente
  defasado; a primeira varredura real de um cliente e a rotação de
  eventual achado seguem decisão A2 de Samuel. VTX-252 segue parcial
  nomeada, não concluída.

## 2026-12-19 — esqueleto app-expo 1.0.3 (VTX-203, parcial nomeada)

- `.gitignore` do `templates/app-expo` ignora `password`/`passwd`, a
  mesma classe de credencial em `.properties`/`.xml`/`.conf`/`.cfg`,
  chave de acesso/assinatura/criptografia, arquivo compactado da
  mesma classe, `*.env` simples, `*.log`, `.sentryclirc`/
  `sentry.properties`, `AuthKey_*` sem `.p8` e qualificador antes sem
  extensão, sem sobrebloquear `.env.example`, `gradle.properties`,
  `firebase.json` nem arquivos do esqueleto.
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente; copiar as linhas novas manualmente. Demanda real de
  cliente de app e build de preview EAS em conta real seguem bloqueios
  nomeados (Samuel/comercial).

## 2026-12-19 — esqueleto app-expo 1.0.2 (VTX-203, parcial nomeada)

- `.gitignore` do `templates/app-expo` ignora a mesma classe de
  credencial em outra grafia: JSON do Firebase Admin SDK, conta de
  serviço com sublinhado/sem separador, chave privada genérica
  (`*.key`/`*.pem`/`*.ppk`/`*.kdbx`), `credentials`/`secrets` em
  YAML/TOML, `auth.json`/`token.json`, `.netrc`, `.envrc`,
  propriedades de assinatura Android, chave SSH e backup de editor
  (`*.bak`, `*~`), alinhado ao esqueleto `projeto`.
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
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente; copiar as linhas novas manualmente. Demanda real de
  cliente de app e build de preview EAS em conta real seguem bloqueios
  nomeados (Samuel/comercial).

## 2026-12-17 — esqueleto projeto 1.2.1 (VTX-060, fechamento)

- `README.md` e `AGENTS.md` do `templates/projeto` apontam
  `docs/instrucoes-de-uso.md` (entrada operacional), listam perfil,
  suporte e checklist de encerramento, esclarecem que `docs/memoria/`
  é criado pelo bootstrap e registram o comando local equivalente ao
  CI (`python -m unittest discover -s tests -v`, `ruff check src tests`).
- `.gitignore` ignora chaves e credenciais comuns com classes de caixa
  (`*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.pkcs12`, `*.keystore`,
  `*.jks`, `*.p8`, `*.ppk`, `*.keytab`, `*.kdbx`, `id_rsa`/`id_ed25519`/
  `id_ecdsa` inclusive variantes `*_sk` e `id_dsa`, `credentials.*` e
  `secrets.*` em JSON/YAML/TOML, `*service-account*.json`/YAML,
  `auth.json`, `token.json`, `.netrc`, `.pypirc`, `.envrc`, `kubeconfig`,
  `terraform.tfstate*`, `*.tfvars`, `.aws/`, `.ssh/`, tudo com classes de
  caixa em cada letra) e caches locais; antes só
  `.env` estava coberto e o hook gitleaks era a única trava.
- CI do esqueleto ganha `timeout-minutes: 10` e `concurrency` por ref
  com cancelamento de execução superada, mantendo permissão só de
  leitura.
- Revisão complementar fechou singular e sinônimo em português da
  mesma classe (`credential.json`, `credenciais.json`, `senha.json`),
  extensão/formato/backup restantes, chave SSH sem extensão,
  `.yarnrc`/`.authinfo`/`netrc` e `local*.properties`, sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente; copiar as linhas novas manualmente.

## 2026-12-17 — esqueleto app-expo 1.0.1 (VTX-203, parcial nomeada)

- `.gitignore` do `templates/app-expo` ignora credenciais de assinatura
  e de serviços do build de preview EAS com credenciais locais
  (`credentials.json`, `*.jks`, `*.keystore`, `*.p8`, `*.p12`,
  `*.mobileprovision`, `google-services.json`,
  `GoogleService-Info.plist`); antes só o README mandava nunca commitar
  credencial, sem trava mecânica. Revisão independente fechou variantes
  de caixa, `*.pfx`/`*.pkcs12`, `*.provisionprofile` e JSON de conta de
  serviço.
- Revisão complementar fechou singular e sinônimo em português da
  mesma classe (`credential.json`, `credenciais.json`, `senha.json`),
  extensão/formato/backup restantes, chave SSH sem extensão,
  `.yarnrc`/`.authinfo`/`netrc` e `local*.properties`, sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente; copiar as linhas novas manualmente. Demanda real de
  cliente de app e build de preview EAS em conta real seguem bloqueios
  nomeados (Samuel/comercial).

## 2026-12-17 — esqueleto app-expo 1.0.0 (VTX-203, parcial nomeada)

- Novo quinto esqueleto `templates/app-expo`: Expo SDK 58, React Native
  0.88, Expo Router, tela/componente sintéticos, teste de exemplo, CI com
  lint, typecheck e testes e `eas.json` só com o perfil `preview` como
  modelo, sem conta, projeto EAS ou `projectId` real. Bootstrap ganha
  `--tipo app-expo`; inventário e validador passam a cinco esqueletos.
- Revisão complementar fechou singular e sinônimo em português da
  mesma classe (`credential.json`, `credenciais.json`, `senha.json`),
  extensão/formato/backup restantes, chave SSH sem extensão,
  `.yarnrc`/`.authinfo`/`netrc` e `local*.properties`, sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente. Demanda real de cliente de app e build de preview EAS
  em conta real seguem bloqueios nomeados (Samuel/comercial).

## 2026-12-15 — ciclo de vida do cliente (VTX-256)

- Esqueletos projeto 1.2.0, api 1.9.0, site 1.3.0 e web-next 1.5.0: `docs/suporte.md` completo e novo `docs/checklist-encerramento.md` (acessos, dados e código), obrigatórios para perfil cliente.
- Revisão complementar fechou singular e sinônimo em português da
  mesma classe (`credential.json`, `credenciais.json`, `senha.json`),
  extensão/formato/backup restantes, chave SSH sem extensão,
  `.yarnrc`/`.authinfo`/`netrc` e `local*.properties`, sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Impacto em projetos já gerados: nenhum arquivo é alterado automaticamente; copiar e adaptar manualmente.

## 2026-12-15 — esqueleto python 1.1.0

- Adicionados `docs/perfil-projeto.yaml` e `docs/instrucoes-template.md`, com contratos condicionais para arquitetura, plano, runbook, suporte e instruções complementares.
- Perfil interno/baixo/planejamento mantém runbook e suporte como não aplicáveis mediante justificativa; perfil cliente, risco alto ou etapa de operação ativa os gates correspondentes.
- Revisão complementar fechou singular e sinônimo em português da
  mesma classe (`credential.json`, `credenciais.json`, `senha.json`),
  extensão/formato/backup restantes, chave SSH sem extensão,
  `.yarnrc`/`.authinfo`/`netrc` e `local*.properties`, sem
  sobrebloquear `.env.example` nem arquivos do esqueleto.
- Impacto em projetos já gerados: nenhum arquivo é alterado automaticamente. Aplicar os novos documentos e preencher o perfil manualmente ou gerar um novo projeto; validar os contratos antes de uso.

Mudanças no conjunto compartilhado gerido por `scripts/sincronizar_regras.py` registram versão, motivo e impacto em cliente existente. O marcador `.vtx/template-version` identifica a versão aplicada desse conjunto; esqueletos específicos são copiados no bootstrap e exigem migração manual quando incompatíveis. Cliente defasado é avisado na ressincronização, nunca atualizado em silêncio.

## 2026-12-14 — esqueleto site (sem bump do conjunto compartilhado)

- Alinhado `templates/site` ao Next.js 16.5.1: README e `eslint-config-next` passam a acompanhar `next` 16.5.1; ESLint usa os exports flat-config oficiais `core-web-vitals` e `typescript`, sem `FlatCompat`.
- Tipo afetado: `site`. `templates/web-next` permanece em Next.js 15 e não foi alterado.
- Impacto em clientes já gerados: nenhum update automático; a adoção exige migração manual do pacote, lockfile e `eslint.config.mjs` para o contrato Next.js 16. Validar build e lint antes de publicar.

## 1.0.0 — 2026-12-13

- Baseline inicial SemVer do conjunto compartilhado gerido.
- Adicionado marcador `.vtx/template-version` aos projetos gerados e ressincronizados.
- Impacto em clientes existentes: na próxima sincronização explícita, o marcador será criado e a saída informará a versão aplicada. Nenhum arquivo de cliente é alterado automaticamente.
- Arquivos específicos de `templates/api`, `templates/site`, `templates/web-next` e `templates/projeto` não são atualizados pela rotina de ressincronização; mudanças nesses esqueletos exigem avaliação e migração manual conforme o changelog.

## 2026-12-12

- Registro inicial do changelog e do aviso de defasagem.

## Versionamento individual dos esqueletos — baseline 1.0.0

- Criados marcadores SemVer independentes em `templates/projeto/VERSION`, `templates/api/VERSION`, `templates/site/VERSION` e `templates/web-next/VERSION`.
- Inventário inicial em `templates/INVENTARIO.json`: separa arquivos de `templates/projeto` sincronizados por `GERIDOS` dos arquivos versionados pelo esqueleto; os demais três esqueletos são versionados individualmente.
- Impacto em clientes existentes: nenhum projeto é atualizado automaticamente. Novos bootstraps recebem o marcador do esqueleto escolhido; migrações em projetos já criados permanecem explícitas e documentadas.
