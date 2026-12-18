# VTX-250 — follow-up de coordenação e sinônimos: parcial nomeada

Data: 18/12/2026 (rodada watchdog das 06:50, America/Sao_Paulo)

## Aceite conferido

Mestre na `main`
`5b9dd48a0e9ee3dec20007f214d07475d59827f4` (merge do PR #757),
sincronizado em união sobre a `main` `8fab22f7` (merge do
PR #771, que tocou só mestre, diário e frequência
compartilhados além do escopo próprio) durante a produção:
VTX-250 "Proteção de branch e portões do GitHub verificados",
`em andamento`, entregável
`knowledge/processos/pontos-de-aprovacao.md`, dependente da
VTX-064. Pacote anterior da tarefa, PR #764, já mesclado como
parcial nomeada; nenhum PR aberto da tarefa ao despachar
(abertos em áreas disjuntas e não tocados). Diário de 2026-12-18 com uma entrada da tarefa;
ROADMAP fora do diff, com paridade no gate de qualidade.

## Reverificação somente-leitura

Pela API do helper (`branch-protection`), sem nenhuma alteração
administrativa: `main` com `protected: true` na HEAD acima;
ruleset 29515867 `Proteção da main`, `target: branch`,
`source_type: Repository`, `enforcement: active`, escopo
`refs/heads/main`, `bypass_actors: []`,
`allow_auto_merge: false`; regras de bloqueio de exclusão e de
non-fast-forward, PR obrigatório com métodos `merge`, `squash`
e `rebase` e checks `unittest`, `lint-python`, `qualidade` e
`ci-required` com política estrita. Lacunas inalteradas:
`required_approving_review_count: 0`,
`dismiss_stale_reviews_on_push: false`,
`require_code_owner_review: false`,
`require_last_push_approval: false` e
`required_review_thread_resolution: false`. O retrato
versionado segue idêntico ao ruleset vivo campo a campo.

## Variantes sondadas e fechadas no mesmo contrato

Sondagem só com frases sintéticas reproduziu variantes do mesmo
mecanismo escapando da varredura do contrato:

- coordenação com "ou", "porque", "ora" ou "pois" e advérbio
  temporal depois de predicado completo legitimavam a afirmação
  positiva seguinte, no mesmo espírito do bloqueio P1 anterior;
- identificador com dois-pontos, barra vertical, cerquilha,
  sinal de mais ou hífen-bullet, e conclusão dada como pronta,
  entregue ou done passavam;
- trava dada como ativada, ligada, em vigor ou seguindo ativa,
  revisão dada como passada a exigida, GitHub dado como
  exigindo agora, merge dado como apenas/somente com aprovação,
  dependente de aprovação ou com aprovação como pré-requisito
  passavam;
- valores administrativos por extenso além de três e em inglês,
  hexadecimal ou octal com zero à esquerda e booleano dado como
  enabled, ativado ou habilitado passavam ao lado do campo;
- dupla negação com introdução do tipo "é falso que" ou "não
  procede que" afirmava o portão sem ser reconhecida;
- estado oposto dado como fato passava: administradores dados
  como isentos ou pulando a proteção, mesclagem automática dada
  como habilitada, ruleset dado como suspenso, main dada como
  desprotegida, enforcement dado como disabled depois de verbo,
  required reviewers dados como configurados, stale reviews
  dadas como descartadas, threads dadas como obrigatórias e
  checks ou PR dados como opcionais.

Correção no mesmo `tests/test_vtx250_protecao_main.py`:
coordenação que abre oração nova ampliada e temporal depois de
predicado completo não alcança a afirmação seguinte, separador
do identificador e homóglifos ampliados, padrões declarativos
dos dois sentidos e valores administrativos ampliados, dupla
negação reconhecida nas novas introduções, sem sobrebloquear
meta-negação com "ou que", prosa negada, configuração desejada
nem plano futuro. Regressões sintéticas novas no mesmo arquivo:
51 frases contraditórias recusadas e 14 legítimas aceitas,
além das anteriores. Documento de pontos de aprovação
atualizado; mestre e diário mantêm uma entrada `em andamento`;
frequência do produtor registrada (350 registros, ids únicos). Contrato executado
localmente em árvore simulada; ruff indisponível localmente,
declarado, e suíte completa não executada localmente — CI
integral na HEAD exata a conferir na revisão.

## Declaração de reuso

Reaproveitados sem duplicar: o documento de pontos de
aprovação, o retrato versionado do ruleset, as evidências de
reverificação, de endurecimento e de variantes e o contrato
existente, ampliado no mesmo arquivo. Nenhum documento novo de
processo foi criado; a evidência nova registra só a sondagem e
as variantes. Lacuna procurada e não encontrada: mecanismo
reaproveitável fora do contrato existente para a varredura de
reivindicações — a ampliação ficou no mesmo arquivo.

## Correção do revisor independente

Sondagem limitada do revisor, só com frases sintéticas, reproduziu
variantes restantes do mesmo mecanismo escapando da HEAD despachada e
fechou no mesmo contrato: contraste com "no entanto" legitimando a
afirmação seguinte, separadores restantes do identificador,
conclusão dada como terminada ou cumprida e forma com
"encontra-se pronta", trava dada como operacional, operante,
instalada ou como tendo entrado em operação, aprovação dada como
condição ou requisito do merge, valores novos depois de dois-pontos
(por extenso além de três, hexadecimal e octal com zero e binário)
e dupla negação com introdução do tipo "não procede afirmar que".
Regressões sintéticas novas no mesmo arquivo: 25 frases
contraditórias recusadas e 5 legítimas aceitas, sem sobrebloquear
prosa negada nem plano futuro; contrato 9/9 local em árvore
simulada, ruff indisponível local declarado, lint e suíte completa
no CI integral da HEAD final. Reverificação somente-leitura do
revisor confirmou as mesmas lacunas, sem nenhuma alteração
administrativa. Frequência do revisor registrada em união
(354 registros após ressincronização em união sobre a main pós-#770, ids únicos). Declaração de reuso do revisor:
reaproveitados o contrato, o documento de pontos de aprovação, o
retrato versionado e esta evidência, ampliados sem duplicar;
nenhum mecanismo novo foi criado.

## Limites e pendência nomeada

Nenhuma configuração administrativa, de proteção, de ruleset
ou de permissão foi alterada, e nenhum ensaio de escrita na
`main` foi feito. A VTX-250 segue parcial nomeada, não
concluída. Falta, com dono Samuel (A2, junto com VTX-172 e
VTX-227): ativar aprovação mínima de ao menos uma revisão
independente, descarte de aprovações obsoletas, resolução de
conversas e revisão de dono de código somente junto com a
identidade distinta do revisor (VTX-227), sem a qual autor e
dono são a mesma conta e a trava bloquearia todo PR; depois,
registrar a evidência observável de recusa de push direto em
teste controlado e autorizado, não ensaiado nesta rodada. Sem
custo, publicação, segredo ou dado real. Produtor não mescla
nem revisa o próprio PR.

## Continuidade da revisão (rodada das 07:20)

Revisor corretor independente retomou o PR após interrupção do
revisor anterior, sem veredito nem merge dele; o parecer favorável
do revisor dedicado do ChatGPT na HEAD então vigente foi
reconciliado e fica supersedido pela correção abaixo, que exige
veredito novo na HEAD final exata. Sondagem limitada, só com frases
sintéticas, reproduziu variantes restantes do mesmo mecanismo
escapando e fechou no mesmo contrato: contraste sem vírgula
("apesar disso", "então", "por isso") legitimando a afirmação
seguinte, conclusão com "encontra-se" ou depois de dois-pontos,
trava posta em vigor ou operacional com "encontra-se", merge
condicionado à aprovação ou só depois dela, valores por extenso
além de dez e em inglês além de cinco, dupla negação com "não é
correto dizer que" ou "não procede a afirmação de que" e checks
ou PR dados como facultativos, sem sobrebloquear a meta-negação
correspondente, prosa negada nem plano futuro. Regressões
sintéticas novas no mesmo arquivo: 16 frases contraditórias
recusadas e 8 legítimas aceitas; contrato 9/9 local em árvore
simulada, ruff indisponível local declarado, lint e suíte
completa no CI integral da HEAD final. Reverificação
somente-leitura confirmou `main` protegida, ruleset 29515867
ativo sem bypass e `allow_auto_merge: false`, com as mesmas
lacunas e nenhuma alteração administrativa. Frequência deste
revisor registrada em união (362 registros após ressincronização
em união sobre a main pós-#766, ids únicos).
Declaração de reuso: reaproveitados o contrato, o documento de
pontos de aprovação, o retrato versionado e esta evidência,
ampliados sem duplicar; nenhum mecanismo novo foi criado.

## Continuidade da revisão (rodada das 08:05)

Revisor corretor independente retomou o PR na HEAD
`6de13cbc7d2e86d5d5f9f49704e95187223fc11b`, CI 22/22 verde
reconferido; o parecer favorável do revisor dedicado do
ChatGPT (comentário 7838323482) cobria a HEAD anterior
`603da6306f2599ca10faa000b35690ed3b924066` e foi reconciliado
sem duplicar, supersedido pela correção abaixo, que exige
veredito novo na HEAD final exata. Sincronização em união sem
reversão sobre a `main`
`552aa35ef89b7462810114c21637de0fc1dec657` (pós-#756: mestre
só a linha VTX-250 sobre a nota VTX-154 da main, diário uma
entrada `em andamento`, frequência em união, arquivos da main
preservados, ROADMAP fora do diff com paridade no gate de
qualidade). Sondagem limitada, só com frases sintéticas,
reproduziu variantes restantes do mesmo mecanismo escapando e
fechou no mesmo contrato: contraste sem vírgula ("por outro
lado", "de fato", "na prática", "na realidade", "ao mesmo
tempo", "em compensação", "de outro lado") legitimando a
afirmação seguinte, conclusão com verbo no passado, trava
dada como acionada, habilitada, em funcionamento ou de pé,
exigência de revisão dada como ativa, merge dado como só
entrando ou indo com aprovação, valores "trinta" e "eleven",
checks ou PR dados como dispensáveis, revisão ou aprovação
dada como opcional, facultativa ou dispensável, bypass dado
como configurado e administradores com passe livre, sem
sobrebloquear a meta-negação correspondente, prosa negada nem
plano futuro. Regressões sintéticas novas no mesmo arquivo:
23 frases contraditórias recusadas e 8 legítimas aceitas
(sondagem do revisor 29/29 e 10/10); contrato local em árvore
simulada, ruff indisponível local declarado, lint e suíte
completa no CI integral da HEAD final. Reverificação
somente-leitura confirmou `main` protegida, ruleset 29515867
ativo sem bypass e `allow_auto_merge: false`, com as mesmas
lacunas e nenhuma alteração administrativa. Frequência deste
revisor registrada em união (376 registros após
ressincronização em união sobre a main pós-#776, ids únicos;
CI integral 22/22 verde na HEAD anterior à ressincronização e
regateado na HEAD final).
Declaração de reuso: reaproveitados o contrato, o documento de
pontos de aprovação, o retrato versionado e esta evidência,
ampliados sem duplicar; nenhum mecanismo novo foi criado.
Parcial nomeada preservada: pendência dono Samuel (A2, com
VTX-172/VTX-227) inalterada, incluindo a evidência de recusa
de push direto em teste controlado e autorizado.
