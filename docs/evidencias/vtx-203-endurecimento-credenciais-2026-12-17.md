# VTX-203 — endurecimento do `.gitignore` do template app-expo (17/12/2026)

## Entrega

Segundo pacote executável da VTX-203, que segue **parcial nomeada (não
concluída)**, status `em andamento` no mestre e no diário de 2026-12-17
(uma entrada). Sem A2 executada, custo, publicação, conta nova, segredo
ou dado real ou pessoal; só leitura do template já mesclado no PR #635
(merge `fd07fc56`) sobre a main `f482dd2c`.

## Lacuna reproduzida (fail-open)

O aceite da VTX-203 é build de preview EAS no plano gratuito e CI com
lint, typecheck e testes, só com demanda real de app. A preparação
entregue no PR #635 traz o passo a passo do build de preview no README
do template, incluindo build local e a instrução "nunca commitar
credencial" — mas o `.gitignore` do esqueleto só ignorava
`node_modules/`, `.expo/`, `dist/`, `coverage/`, `.env*`, `.DS_Store`,
`*.tsbuildinfo`, `/android` e `/ios`.

O build de preview com credenciais locais gera na raiz do projeto
gerado `credentials.json` e os arquivos de assinatura (keystore
Android `*.jks`/`*.keystore`, chave e provisioning iOS `*.p8`/`*.p12`/
`*.mobileprovision`), e a configuração do Firebase adiciona
`google-services.json`/`GoogleService-Info.plist` com chaves do projeto
real. Nenhum desses nomes casava com um padrão do `.gitignore`: a única
proteção era a instrução em texto, e um `git add .` após o primeiro
build de preview commitava a credencial de assinatura do cliente.

## Correção

- `templates/app-expo/.gitignore`: padrões `credentials.json`, `*.jks`,
  `*.keystore`, `*.p8`, `*.p12`, `*.mobileprovision`,
  `google-services.json` e `GoogleService-Info.plist`, com comentário
  explicando a origem.
- `templates/app-expo/README.md`: o passo do login EAS registra que o
  `.gitignore` já ignora esses arquivos.
- Esqueleto `app-expo` 1.0.0 → 1.0.1 (`VERSION`, changelog do template,
  `templates/CHANGELOG.md` e `templates/INVENTARIO.json`); projeto já
  gerado não é atualizado automaticamente, copia as linhas manualmente.
- Teste de contrato novo em `tests/test_vtx203_template_app_expo.py`
  (`test_gitignore_ignora_credenciais_de_assinatura`) exigindo cada
  padrão e a menção no README, para a trava não regredir em silêncio.
- Reconciliação: nota do mestre e a entrada única da VTX-203 no diário
  de 2026-12-17 registram o endurecimento mantendo a parcial nomeada;
  frequência de acesso do produtor registrada; ROADMAP sem diff (status,
  título e entregável inalterados), paridade do gerador conferida no
  gate `qualidade` do CI.

## Verificação

- Conferido pela API na main `f482dd2c`: único PR aberto #668 (VTX-305,
  não tocado), mestre `em andamento`, diário com uma entrada, ROADMAP
  listando a VTX-203 e PR #635 `merged=true`.
- Ruff, suíte completa e o teste de contrato novo não rodaram
  localmente neste ambiente; o CI integral do PR confere (`unittest`,
  `lint-python`, `qualidade`, `ci-required`), e o veredito é do revisor
  independente na HEAD final exata. Produtor não revisa nem mescla.

## Declaração de reuso

Reaproveitados, sem duplicar: o esqueleto `templates/app-expo/` 1.0.0 e
o teste de contrato do PR #635, o padrão de `.gitignore` dos demais
esqueletos (`templates/api/`, `templates/web-next/`, `templates/site/`,
`templates/projeto/`), o inventário/changelog de templates e o formato
de evidência com declaração de reuso das parciais anteriores. Nenhum
arquivo novo de template foi criado; só padrões, versão e registro.

## Correção do revisor independente

Sondagem com `git check-ignore` sobre o `.gitignore` do produtor
reproduziu lacunas da mesma classe: variantes de caixa passavam
(`Credentials.json`, `CREDENTIALS.JSON`, `release.JKS`,
`release.KEYSTORE`, `cert.P12`, `Google-Services.json`,
`googleservice-info.plist`), assim como o mesmo certificado PKCS#12 com
outra extensão (`*.pfx`, `*.pkcs12`), provisioning de macOS
(`*.provisionprofile`) e o JSON de conta de serviço do Google
Play/Firebase (`google-service-account.json`,
`play-service-account-key.json`). Correção no mesmo escopo: padrões com
classes de caixa `[Aa]`, as três extensões e
`*[Ss]ervice-[Aa]ccount*.[Jj][Ss][Oo][Nn]`, teste de contrato ampliado
(incluindo ausência de negação `!*.` que reabra credencial), README e
changelogs atualizados; esqueleto segue 1.0.1, ainda não publicado.
Sincronização com a main pós-PR #668 (VTX-305) em união sem reversão:
diário, mestre e frequência preservam VTX-203 e VTX-305.

## Restante nomeado (inalterado)

- Demanda real de cliente de app (Samuel/comercial): sem ela o template
  fica em preparação.
- Build de preview EAS em conta real com aprovação A2 (Samuel),
  incluindo gerar o `projectId` e registrar o artefato; produção, lojas
  e OTA são decisões novas.
