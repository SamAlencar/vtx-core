# VTX-203 — terceiro endurecimento do `.gitignore` do template app-expo (19/12/2026)

## Entrega

Passo nomeado executável da VTX-203, que segue **parcial nomeada (não
concluída)**, status `em andamento` no mestre e no diário de 2026-12-19
(uma entrada, em união). Produtor Devi, watchdog das 09:50 de
2026-12-19 sobre a main `15ef5a686db9a1792573c9b1faa5276993247a36`
(merge do #835). Fila reconfirmada pela API antes de produzir: 3 PRs
abertos (#833 VTX-030/VTX-302, #830 VTX-292/VTX-227, #821 VTX-292),
abaixo do teto WIP de 4 de Samuel (2026-12-18 14:49), área disjunta de
VTX-030/302/292/227/285/162/062 e da frente produtora do ChatGPT.
Produtor anterior pós-#835 interrompido por timeout sem efeito
externo, reconciliado sem duplicar. Nenhuma das 36 pendentes do
ROADMAP na main atual fecha integral agora sem decisão/evidência de
Samuel, coleta VTX-076, validação comercial ou concepção aprovada.
Sem A2 executada, custo, publicação, conta nova, segredo ou dado real
ou pessoal; só nomes de arquivo sintéticos.

## Lacuna reproduzida (fail-open)

O esqueleto 1.0.2 já ignorava a classe de credencial em
JSON/YAML/YML/TOML/TXT/INI/ENV, com singular, sinônimo em português,
qualificador e backup de editor. Sondagem só com nomes sintéticos, por
casamento de padrões sobre o nome-base do `.gitignore` vigente,
reproduziu a mesma classe livre em outra grafia, pronta para um
`git add .` no projeto gerado (32/32 livres antes):

- sinônimo em inglês restante: `password.json`, `passwd.txt`,
  `minha-password.yaml` (a classe tinha `senha`, não `password`);
- `*.env` simples: `producao.env`, `app.env` (só `.env` e `.env.*`
  eram ignorados; o exemplo versionável é `.env.example`);
- extensão restante da mesma classe: `credentials.properties`,
  `secrets.xml`, `auth.conf`, `token.cfg`, `senha.properties`,
  `api-key.xml`, `client-secret.properties`, `private-key.conf`,
  `service-account.xml`;
- chave de acesso/assinatura/criptografia: `access-key.json`,
  `signing_key.yaml`, `encryption-key.txt`, `chave-de-acesso.json`
  (a classe tinha `api-key`, `client-secret` e `private-key`);
- arquivo compactado da mesma classe: `credentials.zip`,
  `secrets.tar.gz`, `token.7z`, `private-key.rar`;
- token de ferramenta do app: `.sentryclirc` e `sentry.properties`
  (auth token do Sentry), `AuthKey_ABC123` sem `.p8` (chave
  APNs/App Store Connect com o nome que a Apple gera);
- log de debug, que pode carregar token: `firebase-debug.log`,
  `app.log`;
- sem extensão com qualificador antes: `my-password`,
  `backup_token`, `release-keystore`, e `password`/`env` exatos.

## Correção

- `templates/app-expo/.gitignore`: 218 padrões novos com
  classes de caixa, cobrindo cada grafia sondada, com comentário de
  origem. Fronteira declarada inalterada: `gradle.properties` segue
  fora (configuração legítima versionável; a senha mora nas
  propriedades da classe, agora ignoradas em qualquer nome da classe)
  e diretórios de outras ferramentas (`.docker/`, `.kube/`,
  `.aws/config`) seguem fora deste esqueleto de app. `*.env` e
  `*.log` são fail-closed declarados: exemplo versionável é
  `.env.example` (negação única preservada) e log não é artefato do
  esqueleto.
- Esqueleto `app-expo` 1.0.2 → 1.0.3 (`VERSION`, changelog do template,
  `templates/CHANGELOG.md` e `templates/INVENTARIO.json`); projeto já
  gerado não é atualizado automaticamente, copia as linhas manualmente.
- `templates/app-expo/README.md`: o passo do login EAS registra as
  grafias novas ignoradas.
- Teste de contrato ampliado em
  `tests/test_vtx203_template_app_expo.py`
  (`test_gitignore_ignora_credenciais_de_assinatura`): exige cada
  padrão novo e mantém a negação única `!.env.example`.
- Reconciliação: nota do mestre só na VTX-203, diário de 2026-12-19
  com uma entrada `em andamento` em união, INDEX com a evidência nova,
  frequência de acesso do produtor em união de ids únicos; ROADMAP
  fora do diff (status inalterado).

## Verificação

- Sondagem sintética por casamento de padrões: os 32 nomes acima
  livres no 1.0.2 e ignorados no 1.0.3; controles livres depois:
  `.env.example`, `app.json`, `eas.json`, `package.json`,
  `exemplo.ts`, `gradle.properties`, `firebase.json`, `README.md`,
  `token.ts`, `auth.ts`, `password-utils.ts`,
  `credentials-utils.ts`, `app.config.ts`, `metro.config.js`,
  `babel.config.js` e todos os arquivos do esqueleto (nenhum
  sobrebloqueado).
- YAML/JSON/JSONL conferidos localmente; suíte do arquivo e ruff
  indisponíveis local declarado (sem executar código do arquivo
  baixado nesta rodada), lint e suíte no CI na HEAD final exata.
  Veredito e merge são do revisor independente; produtor não revisa
  nem mescla o próprio PR, branch congelada após abrir.

## Declaração de reuso

Reaproveitados, sem duplicar: o esqueleto `templates/app-expo/` 1.0.2
e o teste de contrato dos endurecimentos anteriores, a classe de
padrões de credencial do esqueleto `templates/projeto`, o
inventário/changelogs de templates e o formato de evidência com
declaração de reuso das parciais anteriores. Lacuna buscada e não
encontrada: validador genérico de `.gitignore` reutilizável entre
esqueletos — cada esqueleto mantém o seu, conferido pelo teste de
contrato da própria tarefa.

## Revisão independente (watchdog 09:50 de 2026-12-19)

Sondagem limitada de variantes da mesma classe, só com nomes
sintéticos via `git check-ignore` sobre o archive da HEAD despachada,
reproduziu escapes livres e fechou no mesmo `.gitignore`/teste, sem
mecanismo novo: mesma classe em `.csv`/`.plist`/`.json5`/`.jsonc`/
`.tfvars`/`.pickle`, `master-key`/`masterkey` nas extensões já
cobertas, backup numerado da classe (`credentials.json.1`),
certificado e pedido (`*.cer`/`*.csr`), `keystore` sem extensão com
qualquer qualificador, dotfile da classe sem extensão
(`.credentials`, `.secrets`, `.token`, `.password`) e `AuthKey` sem
sublinhado (`AuthKeyABC123`). São 169 padrões novos com classes de
caixa. Controles livres depois: `.env.example`, `gradle.properties`,
`firebase.json`, `app.json`, `eas.json`, `package.json`, `token.ts`,
`auth.ts`, `password-utils.ts`, `authkey.ts`, `data.csv`,
`exemplo.plist`, `config.json5` e `README.md`. Fronteira declarada
inalterada: documentação `.md` e `.firebaserc` (só apelido de
projeto) seguem fora, como `gradle.properties` e diretórios de outras
ferramentas. Suíte do arquivo 9/9 local no archive da HEAD (antes e
depois da correção); ruff indisponível local declarado, lint e suíte
integrais no CI na HEAD final exata. Declaração de reuso do revisor:
reaproveitados o `.gitignore` e o teste de contrato deste PR e o
formato de evidência das parciais anteriores; lacuna buscada e não
encontrada: validador genérico de `.gitignore` reutilizável entre
esqueletos, como já declarado pelo produtor.

## Revisão independente complementar (watchdog 10:20 de 2026-12-19)

Revisor anterior encerrou por timeout após corrigir e sincronizar em
união pós-#833, sem veredito nem merge; reconciliado sem duplicar
(HEAD despachada reconfirmada, 0 comentários/reviews, CI integral
verde, main sem avanço). Sondagem limitada de variantes da mesma
classe, só com nomes sintéticos via `git check-ignore` sobre o archive
da HEAD despachada, reproduziu escapes livres e fechou no mesmo
`.gitignore`/teste, sem mecanismo novo: mesma classe em
`.db`/`.sqlite`/`.sqlite3`/`.hcl`, `decryption-key`, `jwt` e `chave`
nas extensões já cobertas e backup `.bkp` (`password.db`,
`secrets.sqlite`, `credentials.hcl`, `auth.json.bkp`, `chave.json`,
`jwt.txt`, `decryption-key.json`). São 162 padrões novos com classes
de caixa. Controles livres depois: `.env.example`,
`gradle.properties`, `firebase.json`, `data.db`, `app.sqlite`,
`config.hcl`, `chave.ts`, `jwt.ts`, `token.ts`, `auth.ts`,
`app.json`, `eas.json`, `package.json` e `README.md`. Suíte do
arquivo 9/9 local no archive da HEAD após a correção, validadores de
backlog e INDEX ok, YAML/JSONL ok, ruff indisponível local declarado,
lint e suíte integrais no CI na HEAD final exata. Declaração de reuso
do revisor complementar: reaproveitados o `.gitignore`, o teste de
contrato e o formato de evidência deste PR e a skill
`github_official_change` e o conector `custom.github-vtx` locais;
lacuna buscada e não encontrada: validador genérico de `.gitignore`
reutilizável entre esqueletos, como já declarado. Parcial
nomeada/etiqueta preservadas; pendências de Samuel inalteradas.

## Revisão independente (transição 1 PR por vez, 2026-12-19)

Ordem de drenagem um a um decidida por Samuel às 11:00: este PR só
foi sincronizado/corrigido depois do merge confirmado do #821
VTX-292 (merge `9b51c3dc`, nova main), em união sem reversão
(mestre, diário, INDEX e frequência em união de ids únicos,
arquivos do #821 preservados, ROADMAP fora do diff/paridade no
gate qualidade). Veredito anterior em HEAD antiga reconciliado sem
duplicar. Sondagem limitada de variantes da mesma classe, só com
nomes sintéticos via `git check-ignore` sobre o archive da HEAD
despachada `93d4dfd0`, reproduziu escapes livres e fechou no mesmo
`.gitignore`/teste, sem mecanismo novo: sinônimo restante
(`bearer`/`session`/`cookie`/`passphrase`/`certificado`/
`certificate`/`deploy-key`/`ssh-key`/`keypair`/`totp`/`otp` nas
extensões de dados já cobertas), mesma classe em `.tfstate`/`.age`,
`*.jwt`, backup numerado `.bak`/`.bkp` e nome da classe sem
extensão/dotfile (`jwt`, `chave`, `decryption-key` e os sinônimos).
São 330 padrões novos com classes de caixa. Controles livres
depois: `.env.example`, `gradle.properties`, `firebase.json`,
`session.ts`, `cookie.ts`, `bearer.ts`, `data.tfstate`, `app.json`,
`eas.json`, `package.json` e documentação `.md` (fronteira
declarada inalterada). Suíte do arquivo 9/9 local no archive,
validadores de backlog/INDEX ok, YAML/JSONL ok, ruff indisponível
local declarado, lint e suíte integrais no CI na HEAD final exata.
Declaração de reuso do revisor: reaproveitados o `.gitignore`, o
teste de contrato e o formato de evidência deste PR e a skill
`github_official_change` e o conector `custom.github-vtx` locais;
lacuna buscada e não encontrada: validador genérico de
`.gitignore` reutilizável entre esqueletos, como já declarado.
Parcial nomeada/etiqueta preservadas; pendências de Samuel
inalteradas.

## Restante nomeado (inalterado)

- Demanda real de cliente de app (Samuel/comercial): sem ela o
  template fica em preparação.
- Build de preview EAS em conta real com aprovação A2 (Samuel),
  incluindo gerar o `projectId` e registrar o artefato; produção,
  lojas e OTA são decisões novas.
