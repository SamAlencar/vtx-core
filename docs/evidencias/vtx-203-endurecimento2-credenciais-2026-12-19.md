# VTX-203 — segundo endurecimento do `.gitignore` do template app-expo (19/12/2026)

## Entrega

Passo nomeado executável da VTX-203, que segue **parcial nomeada (não
concluída)**, status `em andamento` no mestre e no diário de 2026-12-19
(uma entrada). Rodada watchdog das 00:35 de 2026-12-19 sobre a main
`0a5e266f`, fila reconfirmada pela API antes de produzir e
imediatamente antes da escrita: 3 PRs abertos (#815 VTX-261, #814
VTX-282, #812 VTX-285, todos com revisores), abaixo do teto WIP de 4 de
Samuel (2026-12-18 14:49), área disjunta. Nenhuma das 38 pendentes do
ROADMAP fecha integral agora sem decisão/evidência de Samuel, coleta
VTX-076, validação comercial ou concepção aprovada. Sem A2 executada,
custo, publicação, conta nova, segredo ou dado real ou pessoal; só
nomes de arquivo sintéticos.

## Lacuna reproduzida (fail-open)

O esqueleto 1.0.1 já ignorava `credentials.json`, keystore, chave e
provisioning iOS, configuração do Firebase e JSON de conta de serviço
com hífen, em qualquer caixa. Sondagem só com nomes sintéticos via
`git check-ignore` sobre esse `.gitignore` reproduziu a mesma classe
de credencial livre em outra grafia, pronta para um `git add .` no
projeto gerado:

- JSON do Firebase Admin SDK (`projeto-firebase-adminsdk-abc12.json`),
  o nome que o console do Firebase gera para a chave de conta de
  serviço;
- conta de serviço com sublinhado ou sem separador
  (`service_account.json`, `serviceaccount.json`);
- propriedades de assinatura Android com a senha do keystore
  (`keystore.properties`, `key.properties`, `signing.properties`,
  `local.properties`);
- backup de editor de credencial já ignorada (`release.jks.bak`,
  `credentials.json~`);
- chave privada genérica (`*.key`, `*.pem`, `*.ppk`, `*.kdbx`) e chave
  SSH (`id_rsa`, `id_ed25519` e afins);
- `credentials`/`secrets` em YAML/TOML, `auth.json`, `token.json`,
  `.netrc` e `.envrc`.

O esqueleto `templates/projeto` já ignorava parte dessa classe
(`*.pem`, `*.key`, `.envrc`, `id_rsa` etc. desde o 1.2.1); o app-expo
estava atrás do padrão da casa.

## Correção

- `templates/app-expo/.gitignore`: 28 padrões novos com classes de
  caixa `[Aa]`, cobrindo cada grafia sondada, com comentário de origem.
  Fronteira declarada: artefato de build (`*.aab`/`*.apk`) não é
  credencial e segue fora; chave pública SSH (`id_ed25519.pub`) fica
  ignorada junto da privada, como no esqueleto `projeto`
  (fail-closed).
- Esqueleto `app-expo` 1.0.1 → 1.0.2 (`VERSION`, changelog do template,
  `templates/CHANGELOG.md` e `templates/INVENTARIO.json`); projeto já
  gerado não é atualizado automaticamente, copia as linhas manualmente.
- `templates/app-expo/README.md`: o passo do login EAS registra as
  grafias novas ignoradas.
- Teste de contrato ampliado em
  `tests/test_vtx203_template_app_expo.py`
  (`test_gitignore_ignora_credenciais_de_assinatura`): exige cada
  padrão novo e fecha a negação — a única permitida é `!.env.example`;
  antes, uma negação como `!credentials.json` reabriria a credencial
  sem o teste perceber (só `!*.` era recusado).
- Reconciliação: nota do mestre só na VTX-203, diário de 2026-12-19 com
  uma entrada `em andamento`, INDEX com a evidência nova, frequência de
  acesso do produtor em união de ids únicos; ROADMAP fora do diff
  (status, título e entregável inalterados), paridade do gerador no
  gate `qualidade` do CI.

## Verificação

- Sondagem sintética com `git check-ignore`: os 21 nomes de credencial
  acima livres no 1.0.1 e ignorados no 1.0.2; `.env.example`,
  `app.json`, `eas.json`, `package.json` e `src/exemplo.ts` seguem
  livres (sem sobrebloquear o esqueleto).
- Suíte do arquivo e `py_compile`/YAML/JSON conferidos localmente em
  árvore simulada; ruff indisponível local declarado, lint no CI.
  Veredito e merge são do revisor independente na HEAD final exata;
  produtor não revisa nem mescla o próprio PR, branch congelada após
  abrir.

## Declaração de reuso

Reaproveitados, sem duplicar: o esqueleto `templates/app-expo/` 1.0.1
e o teste de contrato dos PRs #635 e do endurecimento de 2026-12-17, a
classe de padrões de credencial do esqueleto `templates/projeto`
1.2.1, o inventário/changelogs de templates e o formato de evidência
com declaração de reuso das parciais anteriores. Lacuna buscada e não
encontrada: validador genérico de `.gitignore` reutilizável entre
esqueletos — cada esqueleto mantém o seu, conferido pelo teste de
contrato da própria tarefa.

## Restante nomeado (inalterado)

- Demanda real de cliente de app (Samuel/comercial): sem ela o template
  fica em preparação.
- Build de preview EAS em conta real com aprovação A2 (Samuel),
  incluindo gerar o `projectId` e registrar o artefato; produção, lojas
  e OTA são decisões novas.
