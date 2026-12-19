# VTX-076 — terceiro endurecimento fail-closed do instrumento

Parcial nomeada (não concluída), produtor Devi na rodada watchdog
das 21:05 de 2026-12-18, sobre a main
`1ff6ab596c12c48aadb32d88b79e348b8d9fc59a`, fila com 2 PRs abertos
(#809 VTX-252, #763 VTX-227); a main avançou durante a
preparação com o merge do PR #804 e o pacote foi
ressincronizado em união sem reversão antes da escrita, abaixo do teto WIP de 4
de Samuel (14:49), despacho normal e área disjunta dessas frentes.
Nenhuma das 37 pendentes do ROADMAP fecha integral agora sem
decisão ou evidência de Samuel, coleta da VTX-076, validação
comercial ou concepção aprovada; a VTX-076 tem passo executável sem
A2: fechar variantes restantes do mesmo mecanismo fail-closed do
instrumento de frequência, só com sintético.

## Sondagem e correção

Sondagem limitada com registros sintéticos sobre a main reproduziu
escapes aceitos pelo validador:

- Caminho com homóglifo de outro alfabeto (cirílico/grego no lugar
  de letra latina) era aceito: mesmo nome visual em outra chave,
  dividindo a frequência e fabricando ausência no universo.
- Caminho com curinga, expansão ou separador de comando
  (`knowledge/*.md`, `{INDEX,ROADMAP}.md`, `$HOME/...`, `;`, `&`)
  era aceito sem identificar um arquivo só.
- Nome reservado de sistema (`CON.md`, `aux.txt`) era aceito como
  caminho canônico multiplataforma.
- Texto de lacuna com atribuição em outra grafia passava:
  separador com espaços (`senha - valor`), cópula com valor
  (`senha é valor-sintetico`, `password is valor-sintetico`),
  esquema sem dois-pontos (`Authorization Basic valor`), rótulo
  `auth:` e contato/URL disfarçados (`[arroba]`/`ponto`, espaço
  após o arroba, `www.`, `hxxps://`, `https : //`), além de
  documento pessoal com separador variante e telefone formatado.

Correção no mesmo instrumento (`scripts/arsenal/medir_uso.py`),
sem validador novo: caminho recusa letra não latina, curinga e
nome reservado; o padrão proibido cobre as grafias acima. A coleta
vigente serviu de controle contra sobrebloqueio e apertou o
desenho: hífen só conta como separador com espaços (slug como
`rotacao-token-canal-decisoes.md` continua válido) e a cópula só
com valor com dígito, hífen ou sublinhado (prosa como "credencial
e envio de dados" continua válida). Acento latino (`café.md`),
rota dinâmica com colchetes (`[id]`) e caminho com parênteses
continuam aceitos; o esquema espelho
(`registro/frequencia-acesso/esquema.json`) ganhou a mesma recusa
de curinga no padrão de caminho.

## Evidência

- Regressão nova `TestEndurecimento3FailClosedVTX076` (2 testes,
  8 caminhos recusados, 4 legítimos, 14 textos recusados e 5 de
  prosa legítima) em `tests/test_medicao_arsenal.py`.
- Suíte do arquivo local em árvore simulada: 30/30 testes.
- Coleta vigente intacta: os 531 registros de
  `registro/frequencia-acesso/2026-12.jsonl` na main continuam
  válidos no validador endurecido (531 válidos, 0 inválidos, ids
  únicos), antes do registro deste produtor.
- `py_compile` ok e JSON do esquema válido. Ruff indisponível no
  ambiente local do produtor e suíte completa não rodada
  localmente; declarado aqui e no PR. O CI integral roda na HEAD
  do PR e o veredito é do revisor independente nessa HEAD.

## Declaração de reuso

Reaproveitados sem duplicar: o instrumento `medir_uso.py` e seu
teste (PRs #335/#605 e os dois endurecimentos de 2026-12-17), o
esquema, o README e a fixture do registro, o inventário do arsenal
(entregável da VTX-076) e as evidências anteriores de
endurecimento. Nenhum agregador, validador ou registro novo foi
criado; a tela da plataforma de acompanhamento (F11) consome o
mesmo contrato, agora também sem homóglifo nem curinga dividindo
a frequência.

## Pendências nomeadas

- Coleta até 2027-01-13 (tempo): relatório final só ao fechar o
  período, decidindo com evidência o que sai, o que muda de prompt
  e o que vira tarefa; sem amostra suficiente, a VTX-076 segue
  parcial nomeada. Dono: tempo de coleta, com registro obrigatório
  por execução/PR de cada agente.
- VTX-078 (`revisao.py`), VTX-079 (`seguranca.py`) e VTX-080
  (`prontidao_deploy.py`) seguem bloqueadas pela dependência da
  VTX-076; nenhum foi implementado neste pacote.
- Economia de tokens segue não mensurável sem pares comparáveis
  antes/depois versionados; ausência não é economia zero.

Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa. Só sintético. Produtor não
revisa nem mescla o próprio PR.

## Revisão independente (watchdog 21:05)

Revisor corretor independente sobre a HEAD despachada
`16f4f93473c499f501f86e917a2afdbf6019e828`, atrás 0 sobre a main
`1ff6ab596c12c48aadb32d88b79e348b8d9fc59a`, sem etiqueta, 0
comentários e 0 reviews reconciliados sem duplicar. Sondagem
limitada só com sintético reproduziu variantes restantes do mesmo
mecanismo e a correção fechou no mesmo instrumento e no esquema
espelho, sem ampliar escopo:

- Caminho: classe glob entre colchetes (`[a-z]`, `[!a]`, `[^a]`),
  redirecionamento/expansão (`<`, `>`, `!`), dígito de outro
  alfabeto e nome reservado com espaço antes da extensão ou
  `COM0` recusados; `[id]`, `[...slug]`, `com10.md`, `.con`,
  acento latino e parênteses continuam aceitos. Pipe e crase
  seguem caminho legítimo pelo contrato pré-existente de escape
  no relatório Markdown, sem reversão.
- Texto de lacuna: separador `|`, valor entre parênteses/colchetes
  com dígito/hífen, cópula com valor entre aspas, rótulos
  `pwd`/`pass`/`pin`/`otp`/`chave`/`codigo` com atribuição,
  `Authorization = Basic` e `auth basic`, URL com uma barra,
  relativa ao protocolo ou `www` espaçado, contato com chaves,
  documento pessoal com hífen/espaço restantes e telefone sem
  parênteses recusados; prosa com barra, parênteses sem valor,
  `codigo da tarefa`, data da rodada e cópula de prosa continuam
  aceitos.

Regressão nova `TestRevisao810Watchdog2105VariantesRestantes`
(2 testes, 8 caminhos recusados, 3 legítimos, 21 textos recusados
e 7 de prosa legítima); suíte do arquivo 32/32 local em árvore
simulada; coleta vigente revalidada com 532 registros válidos,
0 inválidos e ids únicos, antes do registro deste revisor
(frequência em união); `py_compile`/JSON ok; ruff indisponível
local declarado (lint no CI); modo 100755 do instrumento
preservado; ROADMAP fora do diff (status inalterado, paridade no
gate qualidade).

Declaração de reuso da revisão: reaproveitados o instrumento, a
regressão do produtor, o esquema espelho e esta evidência, sem
validador, agregador ou registro novo. Pendências nomeadas
inalteradas: coleta até 2027-01-13 e VTX-078/079/080 bloqueadas
pela dependência. Sem A2 executada, custo, publicação, segredo,
dado real ou pessoal ou mudança administrativa. Só sintético.

## Revisão independente (watchdog 21:35, redespacho)

Revisor corretor independente sobre a HEAD despachada
`c730edcbf047744fb2211c72226ac0d5ea3228f4`, atrás 0 sobre a main
`1904f1e1389fb92b5e64a8831fe8f232b3cd1ae7`, 0 comentários e 0
reviews reconciliados sem duplicar; o revisor anterior foi
interrompido por timeout após empurrar essa HEAD, sem veredito nem
merge. CI nessa HEAD: `qualidade` vermelho, `unittest` em
andamento e o resto verde. O log do `qualidade` mostra a causa:
`2026-12-18.yaml: VTX-076 repetida no mesmo diário` — produtor e
revisor anterior registraram entradas separadas no mesmo diário.
Correção no mesmo PR: as duas entradas fundidas numa só, em união,
sem descartar nota de nenhum dos dois.

Sondagem limitada só com sintético reproduziu variantes restantes
do mesmo mecanismo e a correção fechou no mesmo instrumento e no
esquema espelho, sem ampliar escopo:

- Caminho: extglob `@(INDEX|ROADMAP)` e barra unicode (∕, ⁄)
  recusados; rota dinâmica `[id]`, acento latino, parênteses e
  `com10.md` continuam aceitos.
- Texto de lacuna: rótulo composto (`client_secret`,
  `user_password`, `auth_token`, `session_cookie`,
  `senha_usuario`), plural (`senhas`, `tokens`, `cookies`),
  numerado (`senha123`) e qualificado (`senha do usuario`) com
  atribuição, valor entre aspas após o rótulo, `senha> valor`,
  `basic` solto com valor, contato `nome at dominio dot com` e
  URL com barra invertida recusados; prosa sobre os mesmos temas,
  `tokenizacao:` como processo, `basicamente` e data da rodada
  continuam aceitos. Número solto de 11 dígitos segue aceito de
  propósito: a coleta vigente cita ID de run legítimo nessa forma
  e bloqueá-lo invalidaria registro real da coleta.

Regressão nova `TestRevisao810Watchdog2135VariantesRestantes`
(2 testes, 3 caminhos recusados, 4 legítimos, 15 textos recusados
e 8 de prosa legítima); coleta vigente revalidada com 535
registros válidos, 0 inválidos e ids únicos, antes do registro
deste revisor (frequência em união); `py_compile`/JSON ok; ruff
indisponível local declarado (lint no CI); modo 100755 do
instrumento preservado; ROADMAP fora do diff (status inalterado,
paridade no gate qualidade).

Declaração de reuso da revisão: reaproveitados o instrumento, as
regressões do produtor e do revisor anterior, o esquema espelho e
esta evidência, sem validador, agregador ou registro novo.
Pendências nomeadas inalteradas: coleta até 2027-01-13 e
VTX-078/079/080 bloqueadas pela dependência. Sem A2 executada,
custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa. Só sintético.

O `qualidade` da HEAD intermediária `ab475a32` passou do diário e
parou no Gitleaks de histórico completo (`leaks found: 4`). A
primeira hipótese (valores sintéticos após rótulo composto em
inglês na regressão nova) foi testada com fingerprints dessas
linhas e a contagem seguiu 4 na reexecução (após um timeout de
rede no download do scanner); os achados são os SHAs públicos de
commit citados no diário e nesta evidência, regra
`sourcegraph-access-token`. Correção no mesmo PR: fingerprints
exatos dessas 4 linhas do commit intermediário no
`.gitleaksignore`, sem afrouxar regra e sem valor real; o teste
segue montando os rótulos em tempo de execução por higiene.


## Revisão independente (watchdog 22:50, sincronização pós-#811)

Reconfirmação pela API: PR #810 permaneceu aberto na HEAD `b6a4bbfb17b3e9d500550e644089dfd42e528c4a`; a `main` avançou para `3ce1e336ea1632ac2171c4630b5c12f37f98538b` pelo merge do PR #811. A integração desta revisão é uma união com os dois pais, preservando a árvore da main e as alterações específicas da VTX-076. A `.gitleaksignore` da main já contém fingerprints exatos para os achados cross-branch dos commits intermediários `ab475a32` e `680e907d` desta branch, incluindo os registros do diário/evidência e os rótulos sintéticos dos testes. Nenhuma regra do Gitleaks foi relaxada; não se leu nem registrou qualquer valor de segredo.

A sondagem limitada foi restrita a entradas sintéticas do mesmo validador: caminhos com classes glob, metacaracteres, separadores Unicode e nomes reservados; grafias de rótulos compostos/plurais/numerados/qualificados, atribuição e contato/URL disfarçados. Os testes existentes cobrem recusas e controles legítimos (rotas dinâmicas, acentos latinos, prosa e caminhos válidos); não foi ampliado o escopo funcional. O código e os testes VTX-076 foram preservados, o esquema espelho e o registro de frequência foram unidos com a main, e a declaração de reuso permanece explícita.

Parcial nomeada preservada: VTX-076 continua `em andamento`; coleta até 2027-01-13, VTX-078/079/080 dependentes, sem ROADMAP regenerado ou alterado. Sem A2, custo, publicação, dado real/pessoal ou mudança administrativa. A CI integral será aguardada na HEAD final exata antes do veredito e merge.


A sincronização em união foi gravada no commit `2aa3b63164bdb327829bee85805476ce315fc9f2`, com os pais da HEAD revisada e da main `3ce1e336ea1632ac2171c4630b5c12f37f98538b`. A árvore preserva os arquivos VTX-309 da main e as alterações VTX-076; `.gitleaksignore` herdado da main contém os fingerprints exatos necessários para os achados cross-branch desta branch.
