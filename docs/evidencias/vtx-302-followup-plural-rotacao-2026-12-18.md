# VTX-302 — follow-up de plural e rotação (2026-12-18)

## Estado e base

- Produtor da rodada watchdog das 09:50 sobre a `main`
  `f69217f7ccf8349a2818527b359450f705571e67` (merge do PR #785,
  parcial nomeada); nenhum PR VTX-302 aberto reconfirmado pela API
  antes de produzir.
- VTX-302 permanece `em andamento`, parcial nomeada, etiqueta
  `precisa do Samuel`. Somente marcadores sintéticos; nenhuma
  amostra real, credencial, dado pessoal ou conteúdo de cliente
  foi consultado.

## Variantes reproduzidas e correção

Sondagem limitada só sintética do mesmo auditor reproduziu escapes
do mesmo mecanismo, fechados no mesmo auditor sem duplicar achado:

- plural conhecido da chave (`api_keys`, `access_tokens`,
  `backup_codes`, `seed_phrases`, `senhas`, `chaves_privadas`,
  `pass_codes`, `db_passes`) e metadado no plural com valor opaco
  (`api_keys_info`, `tokens_info`), normalizando só o segmento
  conhecido;
- sufixo de rotação após chave qualificada (`api_key_1`,
  `api_key_v2`, `private_key_old`, `signing_key_2026`,
  `api_key_primary`), conferido no segmento bruto antes da
  tradução leet;
- `Digest` com separador `;`, `|` ou `&` colado entre parâmetros
  antes de `response=`;
- chave composta com separador fraco interno (`api·key=`,
  `backup•codes=`, `db|pass=`, `private:key=`, `access;key=`),
  com primeiro segmento qualificador e segundo genérico;
- cabeçalho de chave privada com ponto ou hífen
  (`BEGIN-PRIVATE-KEY`, `BEGIN.OPENSSH.PRIVATE.KEY`);
- encadeamento opcional na referência com literal de reserva ou
  ternário (`config?.api_key ?? literal`), referência opcional sem
  literal livre e `public_key` de reserva sem virar `api_key`;
- comentário `/* */`, `//` ou `#` entre fragmentos da
  concatenação de literais.

Sem sobrebloquear `public_keys`, `verification_keys`,
`primary_keys`, `key_values`/`hash_values` genéricos,
`catch_phrases`, contagem (`token_counts`, `api_keys_count`),
`key_1`/`primary_key_1`/`verification_key_1`/`public_key_1`,
`host|key`, `public·key`, cabeçalho `BEGIN PUBLIC KEY` com espaço
ou ponto, referência de host ou pública com encadeamento opcional,
referência sem literal, prosa, placeholder nem referência de
ambiente sem valor.

## Regressões sintéticas

- 40 positivos novos, cada um exigindo exatamente um achado, e 23
  controles negativos novos exigindo zero achados; chave e valor
  montados em tempo de execução quando o literal pareceria
  credencial.
- Suíte do arquivo 45/45 local em árvore simulada (43 anteriores +
  2 novos), `py_compile` ok, ruff indisponível local declarado;
  lint e CI integral decidem na HEAD final exata.

## Reconciliação, reuso e limites

- Mestre só a nota da VTX-302 e diário uma entrada `em andamento`;
  relatório seção 22 e INDEX reconciliados; frequência do produtor
  em união, ids únicos; ROADMAP fora do diff, status, título e
  entregável inalterados, paridade pelo gate qualidade (gerador).
- Declaração de reuso: reaproveitados e úteis o auditor, o
  contrato sintético, a evidência do follow-up anterior, o
  relatório, mestre/diário, INDEX e o esquema do registro de
  frequência; nenhuma skill, knowledge, script ou template novo
  foi criado; lacuna procurada e não achada além das variantes
  acima.
- Pendências nomeadas inalteradas, dono Samuel: B-09 (proteção
  das oito branches padrão), intenção individual de
  `acestep-runpod`, `percept-drive`, `pub-policy` e `tek-token`,
  credencial de leitura para alertas (403 segue lacuna, nunca
  zero) e escopo de inspeção de logs/artefatos.
- Sem A2 executada, custo, publicação, segredo, dado real ou
  pessoal nem mudança administrativa; só sintético. Produtor não
  revisa nem mescla o próprio PR.

## Correção do revisor independente (PR #798)

HEAD despachada `e2ef03ca213da63718f447c4985cca655ea1d70a`, CI
22/22 verde, 0 comentários/reviews e etiqueta `precisa do Samuel`
reconfirmados pela API; `main` havia avançado para
`0d93ed63bf34bf7c682987662507b2fdebb7cd93` (merge do PR #794,
após o #790),
sincronizada em união sem reversão (arquivos/modos preservados,
auditor 100755, mestre só a nota da VTX-302, diário uma entrada
`em andamento`, frequência em união com ids únicos, ROADMAP fora
do diff/paridade no gate qualidade). Sondagem limitada de
variantes do mesmo mecanismo, só com sintético, reproduziu
escapes da HEAD despachada e fechou no mesmo auditor sem
duplicar achado: rotação de ambiente/backup/letra única e
encadeada (`api_key_backup`, `api_key_prod`, `api_key_live`,
`api_key_a`, `api_key_v2_old`), código com qualificador em
qualquer posição (`codigos_de_recuperacao`), `Digest` com
separador `/`/`#`/`+`/`:` colado, chave composta com separador
fraco `~`/`*`/`+`/`#`/`@`, cabeçalho privado com `+`/`/`/`~`/`::`
e 3+ hífens, colchete opcional (`config?.['api_key'] ?? literal`)
e comentário `/** */`, HTML, `--` ou após o operador entre
fragmentos da concatenação, sem sobrebloquear
`public_keys`/`verification_keys`/`primary_keys`, contagem,
`primary_key_a`/`verification_key_backup`, `host~key`, cabeçalho
público com `+`, referência de host/pública, `codigo_de_barras`,
`status_code`/`error_code`, prosa nem placeholder (regressão nova
30 positivos exatamente um achado, 33 controles negativos;
suíte do arquivo 46/46 local em árvore simulada, `py_compile`
ok, ruff indisponível local declarado, lint no CI). Declaração
de reuso do revisor: reaproveitados e úteis o auditor, o
contrato sintético, esta evidência, o relatório, mestre/diário,
INDEX e o esquema do registro de frequência; nenhum arquivo novo
além dos já no pacote; lacuna procurada e não achada além das
variantes acima. Parcial nomeada e pendências de Samuel
inalteradas (403 segue lacuna, nunca zero); sem A2 executada,
custo, publicação, segredo, dado real ou pessoal nem mudança
administrativa; só sintético.

## Correção do revisor independente (rodada 12:35)

Revisão corretora independente (PR #798, rodada watchdog 12:35): HEAD
despachada 745b657ff14c5819b6952f29fc7d071d5fe4eb6b com CI 22/22 verde e
0 comentários/reviews reconciliada sem duplicar; main avançou para
26c864ac4e06f547fd979dd8e13a3c9a73f64303 (merge do PR #802, após o #799), sincronizada em união sem reversão. O CI da HEAD intermediária
ficou vermelho só na intermitência conhecida do sandbox VTX-147 da main
(ponto de montagem na cópia do runner, fora deste diff), reexecutado na
mesma HEAD. Sondagem limitada só sintética reproduziu escapes restantes
do mesmo mecanismo e fechou no mesmo auditor sem duplicar achado: plural
restante (hmac_digests, pins, passphrases, apikeys), rotação de
região/cor/ordinal/ambiente (api_key_eu, api_key_blue, api_key_first,
api_key_sandbox, api_key_fallback, api_key_v2a), Digest com separador
colado restante, chave composta com separador fraco restante, cabeçalho
privado com outra pontuação colada e cerca de asterisco/igual, colchete
opcional com crase e referência entre parênteses com literal de
reserva/ternário, sem sobrebloquear
public_keys/primary_key_eu/host!key/cabeçalho público/referência de host
ou pública/prosa (57 positivos exatamente um achado, 21 controles
negativos; 47 testes no arquivo, suíte local em árvore simulada, ruff
indisponível local declarado, lint no CI). Parcial nomeada em andamento
preservada, etiqueta precisa do Samuel e pendências de Samuel
inalteradas (B-09, intenção dos quatro repositórios, credencial de
leitura de alertas com 403 como lacuna nunca zero e escopo de
logs/artefatos). Só sintético; sem A2 executada, custo, publicação,
segredo, dado real ou pessoal nem mudança administrativa.

Declaração de reuso do revisor: reaproveitados e úteis o auditor, o contrato sintético, esta evidência, o relatório, mestre/diário, INDEX e o esquema do registro de frequência; nenhum arquivo novo além dos já no pacote; lacuna procurada e não achada além das variantes acima.

## Correção do revisor independente (rodada 13:50, redespacho)

Revisão corretora independente (PR #798, rodada watchdog 13:50,
redespacho após revisores interrompidos): HEAD despachada
`9708afb4` sobre a `main` `26c864ac` (atrás 0), 0
comentários/reviews e etiqueta `precisa do Samuel`
reconciliados sem duplicar veredito/merge; CI 20 verdes e
`qualidade`/`ci-required` vermelhos só no Gitleaks (2 achados,
gate global: varre todas as refs e derrubava também os PRs
800/801/803/804): falso positivo da evidência do PR #804,
SHA público da `main` na mesma linha da palavra
`sourcegraph`; fingerprints exatos dessa nota e união
dos já registrados pelo revisor do #804
(inclusive cross-branch VTX-081/VTX-227) no `.gitleaksignore`, sem afrouxar regra
alguma e sem fingerprint sem achado correspondente. Sondagem limitada só sintética (40
casos no contrato) reproduziu escapes restantes do mesmo
mecanismo e fechou no mesmo auditor sem duplicar achado:
rotação cor/ordinal/canary/shadow/direção e ano com letra
(`api_key_red`, `api_key_third`, `api_key_canary`,
`api_key_shadow`, `api_key_north`, `api_key_2026a`), plural
`totps`/`otps`, `Digest` com separador `_`/`-`/`=` e
colchete/parêntese colado, chave composta com separador
colchete/parêntese/chave/aspa (`api<key=`, `api[key=`,
`api'key=`), cerca de sublinhado/mais/barra no cabeçalho
privado e referência com parênteses duplos ou segmento
opcional após a chave, sem sobrebloquear
`public_key_red`/`primary_key_third`/`host<key`/cabeçalho
público/referência pública ou de host/contagem/
`codigo_de_barras` (32 positivos exatamente um achado, 8
controles negativos; 48 testes no arquivo, suíte local em
árvore simulada 48/48, `py_compile`/YAML/JSONL ok, ruff
indisponível local declarado, lint no CI). Declaração de
reuso do revisor: reaproveitados e úteis o auditor, o
contrato sintético, esta evidência, o relatório, mestre/diário,
INDEX, o `.gitleaksignore` de fingerprints exatos e o esquema
do registro de frequência; nenhum arquivo novo além dos já no
pacote e do fingerprint; lacuna procurada e não achada além
das variantes acima. Parcial nomeada `em andamento`
preservada, etiqueta `precisa do Samuel` e pendências de
Samuel inalteradas (B-09, intenção dos quatro repositórios,
credencial de leitura de alertas com 403 como lacuna nunca
zero e escopo de logs/artefatos). Só sintético; sem A2
executada, custo, publicação, segredo, dado real ou pessoal
nem mudança administrativa.

Revisão corretora independente (PR #798, rodada watchdog
14:20 de 2026-12-18, redespacho): HEAD despachada
`ac2e55f8` sobre a `main` `26c864ac` (atrás 0), 0
comentários/reviews e etiqueta `precisa do Samuel`
reconciliados sem duplicar veredito/merge; CI com
`unittest`/`qualidade`/`ci-required` vermelhos pela nota
da rodada 13:50 com indentação quebrada no diário e no
mestre (YAML inválido, 9 falhas e 25 erros em cascata no
`unittest`), corrigida neste PR sem tocar
`.gitleaksignore` nem outros PRs. Sondagem limitada só
sintética (45 casos no contrato) reproduziu escapes
restantes do mesmo mecanismo e fechou no mesmo auditor
sem duplicar achado: rotação cor/ordinal/ambiente/estado
restante (`api_key_yellow`, `api_key_fifth`,
`api_key_preview`, `api_key_standby`, `api_key_vault`),
plural abreviado `pwds`/`creds`/`auths`/`bearers`,
`Digest` com separador aroba/aspa colado, chave composta
com separador `&`/vírgula (`api&key=`, `api,key=`), cerca
de ponto/dois-pontos/barra vertical/aroba no cabeçalho
privado e referência com índice opcional após a chave,
sem sobrebloquear `public_key_yellow`/
`primary_key_fifth`/host com separador/cabeçalho
público/referência pública/contagem/`codigo_de_barras`
(34 positivos exatamente um achado, 11 controles
negativos; 49 testes no arquivo, suíte local em árvore
simulada, `py_compile`/YAML/JSONL ok, ruff indisponível
local declarado, lint no CI). Declaração de reuso do
revisor: reaproveitados e úteis o auditor, o contrato
sintético, esta evidência, o relatório, mestre/diário,
INDEX e o esquema do registro de frequência; nenhum
arquivo novo além dos já no pacote; lacuna procurada e
não achada além das variantes acima. Parcial nomeada
`em andamento` preservada, etiqueta `precisa do Samuel`
e pendências de Samuel inalteradas (B-09, intenção dos
quatro repositórios, credencial de leitura de alertas
com 403 como lacuna nunca zero e escopo de
logs/artefatos). Só sintético; sem A2 executada, custo,
publicação, segredo, dado real ou pessoal nem mudança
administrativa.

Revisão corretora independente (PR #798, drenagem
pós-gitleaks da rodada watchdog 14:20 de 2026-12-18, teto
de trabalho em andamento de Samuel às 14:49): HEAD
despachada `74b43729` já corrigida e pronta, 0
comentários/reviews reconciliados sem duplicar; o PR #805
mesclou os dois fingerprints exatos dos falsos positivos
cross-branch na `main` `0eee229e`, e esta revisão
sincroniza em união sobre essa `main` sem reversão,
removendo os fingerprints obsoletos só da branch e
mantendo os dois da `main` no `.gitleaksignore`, sem
afrouxar regra. Sondagem limitada só sintética reproduziu
escapes restantes do mesmo mecanismo e fechou no mesmo
auditor sem duplicar achado: rotação cor/ordinal/direção
composta/estado/escopo restante (`api_key_brown`,
`api_key_sixth`, `api_key_northeast`, `api_key_active`,
`api_key_failover`, `api_key_central`, `api_key_marrom`,
`api_key_sexta`) e cerca de circunflexo/cifrão/porcento/
exclamação/interrogação no cabeçalho privado, sem
sobrebloquear `public_key_brown`/`primary_key_sixth`/
`public_key_central`/cabeçalho público/contagem/
`codigo_de_barras`/`hash`/`cert` sozinhos (67 positivos
exatamente um achado, 12 controles negativos; 50 testes
no arquivo, suíte local em árvore simulada 50/50,
`py_compile`/YAML/JSONL ok, ruff indisponível local
declarado, lint no CI). Declaração de reuso do revisor:
reaproveitados e úteis o auditor, o contrato sintético,
esta evidência, o relatório, mestre/diário, INDEX, a
evidência do PR #805 e o esquema do registro de
frequência; nenhum arquivo novo além dos já no pacote e
dos vindos da `main` na sincronização; lacuna procurada
e não achada além das variantes acima. Parcial nomeada
`em andamento` preservada, etiqueta `precisa do Samuel`
e pendências de Samuel inalteradas (B-09, intenção dos
quatro repositórios, credencial de leitura de alertas
com 403 como lacuna nunca zero e escopo de
logs/artefatos). Só sintético; sem A2 executada, custo,
publicação, segredo, dado real ou pessoal nem mudança
administrativa.

## Revisão corretora — drenagem 15:35 (pós-#793/#787)

HEAD despachada `e39d9ec5` reconfirmada pela API com CI
integral 22/22 verde, 0 comentários/reviews e etiqueta
`precisa do Samuel`; nenhum veredito anterior a reconciliar
ou duplicar. A correção do revisor anterior já estava nessa
HEAD, sem sondagem nova nesta rodada. Sincronização em união
sem reversão sobre a `main` `bbb5e973` (merges dos PRs #793 e #787):
diário com uma entrada `em andamento`, mestre só com a nota
da VTX-302, frequência em união com 453 registros e ids
únicos, `.gitleaksignore` da `main` como está (só os dois
fingerprints com achado, nenhum obsoleto da branch) e
ROADMAP fora do diff, com paridade pelo gate qualidade.
Declaração de reuso do revisor: reaproveitados e úteis o
auditor, o contrato sintético, esta evidência, o relatório,
mestre/diário, INDEX e o esquema do registro de frequência;
lacuna procurada e não achada além das pendências nomeadas.
Parcial nomeada preservada e pendências de Samuel
inalteradas (B-09, intenção dos quatro repositórios,
credencial de leitura de alertas com 403 como lacuna nunca
zero e escopo de logs/artefatos). Só sintético; sem A2
executada, custo, publicação, segredo, dado real ou pessoal
nem mudança administrativa.

## Revisão corretora — drenagem 16:05 (teto WIP)

HEAD despachada `bd4555aaaa8bad33cce83a606e5803a49cddf831`
atrás 0 sobre a `main` `bbb5e97333b70e16e864fcd2dd00272d64cf5dad`,
0 comentários/reviews e etiqueta `precisa do Samuel`
reconciliados sem duplicar: o efeito do revisor anterior
interrompido (sincronização em união pós-#793/#787 sobre a
HEAD despachada `e39d9ec5`) já estava nesta HEAD, sem
veredito nem merge anteriores. Sondagem limitada só
sintética reproduziu escapes restantes do mesmo mecanismo e
fechou no mesmo auditor sem duplicar achado: ordinal
restante (`api_key_thirteenth` a `api_key_twentieth`,
`api_key_primeira` a `api_key_quinta` e
`api_key_decima_primeira`), estado/escopo restante
(`api_key_pending`, `api_key_revoked`, `api_key_latest`,
`api_key_shared`), direção em português (`api_key_norte`,
`api_key_sul`, `api_key_leste`, `api_key_oeste`,
`api_key_nordeste`, `api_key_noroeste`, `api_key_sudeste`,
`api_key_sudoeste`), cerca de pontuação restante no
cabeçalho privado (ponto-e-vírgula, vírgula, barra
invertida, aspas simples/duplas, parênteses, colchetes,
chaves e maior/menor) e plural `autorizacoes`, sem
sobrebloquear `public_key_primeira`/
`primary_key_thirteenth`/`public_key_norte`/
`verification_key_pending`/cabeçalho público/contagem/
`codigo_de_barras`/`hash` (41 positivos exatamente um
achado, 10 controles negativos; 51 testes no arquivo,
suíte local em árvore simulada 51/51, `py_compile`/YAML/JSONL
ok, ruff indisponível local declarado, lint no CI).
`.gitleaksignore` da `main` como está, frequência em união
454 registros ids únicos, diário com uma entrada
`em andamento`, mestre só com a nota da VTX-302 e ROADMAP
fora do diff, com paridade pelo gate qualidade. Declaração
de reuso do revisor: reaproveitados e úteis o auditor, o
contrato sintético, esta evidência, o relatório,
mestre/diário, INDEX e o esquema do registro de
frequência; lacuna procurada e não achada além das
variantes acima. Parcial nomeada preservada e pendências de
Samuel inalteradas (B-09, intenção dos quatro
repositórios, credencial de leitura de alertas com 403
como lacuna nunca zero e escopo de logs/artefatos). Só
sintético; sem A2 executada, custo, publicação, segredo,
dado real ou pessoal nem mudança administrativa.

Ressincronização em união sem reversão sobre a `main`
`0d2f1142` (merge do PR #801), que avançou durante o CI:
diário/mestre em união (notas da VTX-250 e da VTX-302
preservadas), frequência em união 459 registros ids
únicos, arquivos novos da `main` preservados,
`.gitleaksignore` da `main` como está e ROADMAP fora do
diff/paridade no gate qualidade; parcial nomeada e
pendências de Samuel inalteradas (403 é lacuna, nunca
zero).

Nova ressincronização em união sem reversão sobre a `main`
`32520d2a` (merge do PR #797), que avançou durante o CI:
diário/mestre/INDEX em união, frequência em união 467
registros ids únicos, arquivos da `main` preservados,
`.gitleaksignore` da `main` como está e ROADMAP fora do
diff/paridade no gate qualidade; parcial nomeada e
pendências de Samuel inalteradas (403 é lacuna, nunca
zero).

Revisão corretora independente (PR #798, drenagem 16:35 da
rodada watchdog de 2026-12-18, teto de trabalho em
andamento de Samuel às 14:49): HEAD despachada
`ee02033b` atrás 0 sobre a `main` `32520d2a`, CI 22/22
verde, 0 comentários/reviews e etiqueta
`precisa do Samuel` reconciliados sem duplicar.
Sondagem limitada só sintética reproduziu escapes
restantes do mesmo mecanismo e fechou no mesmo auditor
sem duplicar achado: rotação ordinal/cor/estado/escopo
restante (`api_key_twentyfirst`, `api_key_amarela`,
`api_key_expirada`, `api_key_system`), sufixo
palavra+número (`api_key_alpha2`), plural
`autenticacoes` e cerca de e-comercial no cabeçalho
privado, sem sobrebloquear
`public_key_amarela`/`primary_key_twentyfirst`/
cabeçalho público/contagem/`api_key_last4` (50
positivos exatamente um achado, 8 controles negativos;
52 testes no arquivo, suíte local em árvore simulada
52/52, `py_compile` ok, ruff indisponível local
declarado, lint no CI). Declaração de reuso do revisor:
reaproveitados e úteis o auditor, o contrato sintético,
esta evidência, o relatório, mestre/diário, INDEX e o
esquema do registro de frequência; lacuna procurada e
não achada além das variantes acima. Frequência em
união 468 registros ids únicos, `.gitleaksignore` da
`main` como está, diário com uma entrada
`em andamento`, mestre só com a nota da VTX-302 e
ROADMAP fora do diff, com paridade pelo gate
qualidade. Parcial nomeada preservada e pendências de
Samuel inalteradas (B-09, intenção dos quatro
repositórios, credencial de leitura de alertas com 403
como lacuna nunca zero e escopo de logs/artefatos). Só
sintético; sem A2 executada, custo, publicação,
segredo, dado real ou pessoal nem mudança
administrativa.
