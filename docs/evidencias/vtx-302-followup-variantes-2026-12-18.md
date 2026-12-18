# VTX-302 — follow-up de variantes e bloqueios B-09 (2026-12-18)

## Estado e base

- Rodada do produtor: 2026-12-18 03:49 America/Sao_Paulo, sobre a
  `main` em `c73e69ee980ff939655751236f98eaf789fcec2f`. O clone falhou
  por DNS (`Could not resolve host: github.com`); o produtor registrou
  só o plano de sondagem, sem alteração de código nem teste executado.
- Revisão corretora independente (rodada watchdog das 04:05): pacote
  documental incompleto completado no mesmo PR, sincronizado em união
  sem reversão sobre a `main` em
  `134368aadbb5f48c788e1dca3baee7e7f85a1935` (mestre, diário,
  frequência e INDEX em união; ROADMAP fora do diff, paridade no gate
  `qualidade`). VTX-302 segue `em andamento`, parcial nomeada.
- Nenhuma regra de Gitleaks foi enfraquecida e nenhum ignore foi
  adicionado. Só valores sintéticos foram usados; nenhum valor aparece
  em relatório (o auditor só conta).

## Sondagem sintética executada — resultado

A bateria positivo/negativo planejada pelo produtor foi executada
contra o auditor da `main`. Positivos que escapavam e foram fechados
no mesmo auditor (`scripts/auditar_superficies_publicas.py`):

1. Separador seta/traço (`api_key → valor`, `api_key — valor`,
   `api_key - valor`), exigindo valor que parece credencial, como o
   separador só de espaço, para prosa não virar achado.
2. Chave com barra ou contrabarra (`api/key = valor`).
3. Esquema `Authorization: ApiKey valor` (Bearer/Basic/token já
   contavam; ApiKey passava).
4. Atribuição por ambiente/índice: `$env:API_KEY = valor`,
   `os.environ["API_KEY"] = valor` e padrão de
   `os.getenv("API_KEY", valor)`.
5. Concatenação de literais (`'syn' + 'thetic…'`) e valor em crase.
6. Senha curta forte (6–7 caracteres, quatro classes), sem baixar o
   piso geral de 8 para palavra comum.

Negativos que sobrebloqueavam e deixaram de contar:

1. Metadado sobre o segredo sem conter o valor: `token_expiry`,
   `password_changed_at`, `secret_version`, `token_rotation`,
   `token_issuer`, `password_algorithm`, `secret_scope` e afins
   (sufixo de metadado na chave).
2. Placeholder instrucional inteiro: `your-api-key-here`,
   `insert-token-here`, `sua-senha-aqui`, `[redacted]`, `(masked)`,
   `<insert api key>`, `{{secrets.API_KEY}}`, `undefined`, `not-set`.
   A mesma marca embutida num valor maior continua achado
   (`your-api-key-here-<valor>`, `[redacted]<valor>`), fail-closed.
3. Prosa documental (`o cabeçalho Authorization descreve o
   mecanismo`, `a senha é redefinida pelo usuário`,
   `senha - redefinida pelo usuario`) segue sem achado.

Regressão sintética nova em
`tests/test_vtx302_auditor_superficies.py`
(`test_variantes_atribuicao_e_prosa_followup_766`): 14 positivos e 18
negativos. Suíte do arquivo local em árvore simulada: 32/32 verde.
Ruff indisponível localmente (declarado); lint fica no CI integral da
HEAD final.

## Parcial nomeada — B-09 / dono: Samuel

Permanecem quatro decisões/limites sob responsabilidade de Samuel,
inalterados por este PR:

- **B-09:** decidir individualmente a proteção das oito branches
  padrão atualmente sem proteção.
- **Intenção dos repositórios:** confirmar individualmente
  `acestep-runpod`, `percept-drive`, `pub-policy` e `tek-token`.
- **Credencial de leitura:** autorizar ou não credencial de leitura
  para consultar alertas de segurança do workflow; HTTP 403 continua
  sendo lacuna, nunca zero alertas.
- **Escopo de logs/artefatos:** decidir entre escopo minimizado de
  leitura ou ajuste formal do critério antes de qualquer inspeção
  integral. A amostra de um artefato e um log por repositório não
  prova ausência absoluta; conteúdo real/pessoal permanece fora.

Nenhuma decisão A2 foi tomada. Nenhuma credencial foi criada/usada,
permissão ou visibilidade alterada, publicação realizada, segredo
exibido, nem dado real/pessoal acessado.

## Reconciliação e reuso

- Mestre e diário de 2026-12-18 preservam VTX-302 como `em
  andamento`, uma entrada cada; ROADMAP não foi editado manualmente
  (status/título/entregável não mudaram).
- Declaração de reuso: reaproveitados e úteis
  `scripts/auditar_superficies_publicas.py` e
  `tests/test_vtx302_auditor_superficies.py` (mesmo auditor e mesmo
  arquivo de testes, sem script novo), evidência do produtor neste
  arquivo, mestre/diário, `knowledge/INDEX.md` e esquema da
  frequência; ROADMAP só consultado. Nenhuma skill ou template novo
  foi criado; lacuna procurada e não achada: nenhuma — as variantes
  couberam no mecanismo existente.
- Frequência de acesso registrada em
  `registro/frequencia-acesso/2026-12.jsonl` (produtor e revisor, em
  união com a `main`).

## Revisão corretora — rodada watchdog das 04:35

Sobre a HEAD `e9c802920c24bae16dca08f8cbd41404ceb42c52` (main
`0f72302e`, atrás 0, CI integral verde reconferido; único comentário
era o parecer técnico do revisor dedicado sobre a HEAD documental
antiga `9fc60217`, sem achado bloqueante e já superado pelas
correções de código). Varredura limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes e fechou no mesmo
auditor: separadores `:=`/`::=`/`<−`/setas `⟶`/`➜`/`↦`/`≔` e
bullets `•`/`·`/`▸` (fracos exigindo valor que parece credencial),
`Authorization: ApiKey: valor`, `environ.setdefault`/`setenv` com
padrão, concatenação de literais com `.`/`||`, valor em aspas
triplas e marca placeholder mascarando valor maior embutido
(`redacted-<valor>`, `example-<valor>`, `insert-<valor>-here`).
Sobrebloqueios corrigidos sem afrouxar: `your api key`,
`replace-me`/`change-me` e referência `process.env.API_KEY`;
`example-token-123` e `insert-your-api-key-here` seguem mascarados,
prosa com bullet/seta segue sem achado. Regressão nova
`test_variantes_separador_placeholder_revisor_766b` (20 positivos,
9 negativos); suíte do arquivo local em árvore simulada: 33/33
verde. Ruff indisponível localmente (declarado); lint no CI integral
da HEAD final. Variante fora da HEAD final vira follow-up nomeado
(ex.: chave `secret_file`/`api_key_file` com valor que não é caminho
segue tratada como metadado de arquivo). Parcial nomeada e os quatro
bloqueios do dono Samuel inalterados; nenhuma A2 executada.

Produtor não revisa nem mescla o próprio PR; o veredito é do revisor
corretor independente na HEAD final exata.

## Revisão corretora — rodada watchdog das 05:20

Sobre a HEAD `963a80fa83bcac8a04dac593c2db7da7b95b283c` (main
`78fc93c0`, atrás 0, CI integral 22/22 verde reconferido, 1
comentário — parecer técnico do revisor dedicado sobre a HEAD
documental antiga `9fc60217`, sem achado bloqueante e já superado —
e 0 reviews; sem duplicar veredito). Varredura limitada de variantes
do mesmo mecanismo, só com sintético, reproduziu escapes e fechou no
mesmo auditor: separadores fracos `⟹`/`➔`/`⟸`/`⬅`/`≈`/`≜`/`~`
(exigindo valor que parece credencial), esquema `Authorization: Key`
e `XApiKey`, padrão literal após leitura de ambiente
(`getenv(...) or "valor"`, `environ.get(...) or "valor"`,
`process.env.CHAVE ?? "valor"`, `||`), literais adjacentes
(`'a' 'b'`), parâmetro de query (`?api_key=valor`), cópula
(`api_key é valor`) e sufixo de metadado mascarando valor com cara de
credencial (`token_expiry`/`api_key_hint`/`secret_path` com valor
longo com dígito e separador, fora de data). Sobrebloqueios
corrigidos sem afrouxar: placeholder instrucional
`digite-sua-senha`/`preencha-com-seu-token`/`informe-seu-token` e
referência `os.environ["API_KEY"]`/`vault:secret/caminho` como valor;
data de expiração, dica sem dígito, caminho, versão, algoritmo e
prosa com seta/`~` seguem sem achado. Regressão nova
`test_variantes_fallback_query_metadado_revisor_766c` (19 positivos,
13 negativos); suíte do arquivo local em árvore simulada: 34/34
verde. Ruff indisponível localmente (declarado); lint no CI integral
da HEAD final. Gitleaks não enfraquecido, nenhum ignore adicionado,
nenhum valor impresso. Parcial nomeada e os quatro bloqueios do dono
Samuel inalterados; nenhuma A2 executada.

## Revisão corretora — rodada watchdog das 06:05

Sobre a HEAD `215a8f813cc2f86e330b034d1f73fad54f05abaa` (CI integral
22/22 verde reconferido; 3 comentários e 0 reviews — parecer do
revisor dedicado sobre HEAD documental antiga, aprovação sobre HEAD
intermediária `7514895c` e veredito técnico 7836375275 sobre esta
HEAD favorável como parcial nomeada com integração bloqueada até
sincronizar com a main `594b7e08`, reconciliados sem duplicar
veredito). Sincronização em união sem reversão sobre essa main
(`update-branch` recusado por conflito; união via API com segundo
pai, arquivos da main referenciados por blob, mestre/diário uma
entrada `em andamento`, frequência em união, ROADMAP fora do diff,
paridade no gate `qualidade`). Varredura limitada de variantes do
mesmo mecanismo, só com sintético, reproduziu escapes e fechou no
mesmo auditor: separadores fracos novos e operadores de
comparação/atribuição composta (`==`/`===`/`!=`/`+=`/`??=`/`||=`/
`&&=`, exigindo valor que parece credencial), esquemas
`Authorization: HMAC/OAuth/SSWS/Bot/Client` e `Digest response=`,
padrão literal em `.get`/`.fetch` com chave de segredo,
`''.join([...])`, `api_key_value`/`access_key_valor` como o próprio
valor e sufixo de metadado `last4`/`hash` mascarando valor com cara
de credencial. Sobrebloqueios corrigidos sem afrouxar: placeholder
instrucional `cole-seu-token-aqui`, `ponha-sua-senha-aqui`,
`your-token-goes-here`, `replace-with-your-token`,
`substitua-pelo-seu-token`, `informe-a-senha` e afins; prosa com
seta/operador, esquema descrito, `password_hash: argon2id` e dica
sem dígito seguem sem achado, e marca placeholder embutida em valor
maior continua achado. Regressão nova
`test_variantes_operador_esquema_padrao_revisor_766d` (26 positivos,
17 negativos). Declaração de reuso: mesmo auditor e mesmo arquivo de
testes reaproveitados e úteis, evidência/mestre/diário/INDEX/
frequência reaproveitados, ROADMAP só consultado; nenhuma skill ou
template novo, lacuna procurada e não achada além das variantes
fechadas. Gitleaks não enfraquecido, nenhum ignore adicionado,
nenhum valor impresso. Parcial nomeada e os quatro bloqueios do
dono Samuel inalterados; nenhuma A2 executada.

## Revisão corretora — rodada watchdog das 06:50

Sobre a HEAD `0fcd27fa7c71718297c13060143848d0fc4c1194` (CI integral
22/22 verde reconferido; 4 comentários e 0 reviews — pareceres e
veredito técnico 7836375275 do revisor dedicado sobre HEADs antigas
favoráveis como parcial nomeada com integração bloqueada até
sincronizar, e encaminhamento operacional 7836659167, reconciliados
sem duplicar veredito; revisor anterior sincronizou/corrigiu nessa
HEAD e interrompeu antes de veredito/merge). A `main` avançou para
`5b9dd48a0e9ee3dec20007f214d07475d59827f4` (merge do PR #757);
sincronização em união sem reversão sobre essa main (mestre só a
linha VTX-302, diário uma entrada `em andamento` ao lado da VTX-097,
INDEX com a evidência, frequência em união com ids únicos, arquivos
da main pós-#757 sem reversão, ressincronizada em união sobre a
`main` em `8fab22f791b80d0878bc7c99c958bf14fe83fbf3` (merge do
PR #771) que avançou durante a revisão, sem reversão dos arquivos
dessa main, ROADMAP fora do diff/paridade no gate
`qualidade`). Varredura limitada de variantes do mesmo mecanismo, só
com sintético, reproduziu escapes e fechou no mesmo auditor:
operadores de comparação/atribuição composta (`<=>`/`<==>`/`=:`/
`->>`/`=>>`/`>>`/`<<`/`<=`/`>=`/`<>`/`!==`/`=~`/`~~`/`:::`/`::`/
`..`/`<->`/`==>`/`<--`, fracos exigindo valor que parece
credencial), esquemas `Authorization: Auth/NTLM/SAML/JWT/OAuth2/
Private/Basic` com valor fora do alfabeto base64, qualificadores de
chave `license/service/account/storage/shared/app/decryption` e
afins (`license_key`, `licenseKey`), `pin`/`otp`/`totp` e código de
autenticação (`auth_code`/`verification_code`/`access_code`/
`mfa_code`), parâmetro de URL com `;`/`#` e fallback literal por
índice/ternário (`config['api_key'] or "valor"`,
`getenv(...) if ... else "valor"`, `System.getenv(...) ?:
"valor"`). Sobrebloqueios corrigidos sem afrouxar: placeholder
instrucional `enter-your-token`, `paste-your-token-here`,
`add-your-api-key`, `fill-in-your-token`, `type-your-password`,
`put-your-token-here`, `set-your-api-key`, `configure-your-token`,
`inserir-token-aqui`, `defina-seu-token`, `configure-seu-token`,
`token-aqui`, `digite-aqui`, `preencha-aqui`, `informe-aqui`,
`substitua-aqui`, `replace-here` e `change-here`; prosa com
operador, esquema descrito, `public_key`/`primary_key` seguem sem
achado, e marca placeholder embutida em valor maior continua
achado. Regressão nova
`test_variantes_operador_esquema_chave_revisor_766e` (47 positivos,
25 negativos); suíte do arquivo local em árvore simulada: 36/36
verde. Ruff indisponível localmente (declarado); lint no CI integral
da HEAD final. Follow-up nomeado fora da HEAD final: símbolo
ambíguo isolado como separador (`#`/`@`/`$`/`%`/`^`/`&`/`*`/`+`/
`/`/`?`/`!`/`<`/`>`/`||`/`&&`/`??`/`?:`), chave `pass` sozinha e
valor em segmento de caminho (`/api_key/valor`) seguem sem contagem
por risco de sobrebloquear prosa/URL comum — reavaliar se a
superfície mudar. Declaração de reuso: mesmo auditor e mesmo arquivo
de testes reaproveitados e úteis, evidência/mestre/diário/INDEX/
frequência reaproveitados, ROADMAP só consultado; nenhuma skill ou
template novo, lacuna procurada e não achada além das variantes
fechadas. Gitleaks não enfraquecido, nenhum ignore adicionado,
nenhum valor impresso. Parcial nomeada e os quatro bloqueios do dono
Samuel inalterados; nenhuma A2 executada.

Ressincronização em união sem reversão sobre a `main` em
`abd9eb0c57ac7ad99d3b48a459e2d995d46fae89` (merge do PR #770), que avançou durante a revisão/CI, sem
reversão dos arquivos dessa main; parcial nomeada inalterada.

## Revisão corretora — rodada watchdog das 07:20

Sobre a HEAD `7f09d354c9bf45eb5ae4a7632304dada5b2061d9` sobre a
`main` em `abd9eb0c57ac7ad99d3b48a459e2d995d46fae89` (merge do
PR #770), CI integral 22/22 verde reconferido, atrás 0, 5 comentários
e 0 reviews — veredito do revisor dedicado 1 do ChatGPT comentário
7837100921 aprovando como parcial nomeada em HEAD anterior com
integração bloqueada só pela divergência da main, reconciliado sem
duplicar; revisor anterior cancelado sem veredito/merge. Sondagem
limitada de variantes do mesmo mecanismo, só com sintético, reproduziu
escapes e fechou no mesmo auditor: esquemas `Authorization: DPoP/GNAP`
e valor no parâmetro `mac=` de `MAC/Hawk`, chave `x-auth`, `pass`
qualificado (`db_pass`/`admin_pass`, `pass` sozinho segue genérico),
qualificadores de chave `hmac/jwt/webhook/database` e afins, código
de recuperação/backup/login, cadeia de fallback de ambiente
(`env A || env B || "valor"`) e concatenação de literais com quebra
de linha após o operador. Controles legítimos sem achado: esquema
descrito em prosa, `public_key`/`primary_key`, `token_count`, `pass`
sozinho, `status_code`, referência de ambiente sem literal,
placeholder inteiro, `auth_type` e cadeia de fallback de chave não
secreta. Regressão nova
`test_variantes_esquema_chave_fallback_revisor_766f` (17 positivos,
11 negativos); suíte do arquivo local em árvore simulada: 37/37
verde. Ruff indisponível localmente (declarado); lint no CI integral
da HEAD final. ROADMAP fora do diff/paridade no gate `qualidade`.
Declaração de reuso: mesmo auditor e mesmo arquivo de testes
reaproveitados e úteis, evidência/mestre/diário/frequência
reaproveitados, ROADMAP só consultado; nenhuma skill ou template
novo, lacuna procurada e não achada além das variantes fechadas.
Gitleaks não enfraquecido, nenhum ignore adicionado, nenhum valor
impresso. Parcial nomeada e os quatro bloqueios do dono Samuel
inalterados; nenhuma A2 executada.
