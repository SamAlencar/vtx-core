# VTX-172 — Variantes do contrato de revisão obrigatória (2026-12-17)

## Resultado

Parcial nomeada (não concluída), como antes. O pacote executável sem
decisão A2 (template de PR, CODEOWNERS das áreas sensíveis, §10 da
governança) já estava entregue e endurecido hoje; a trava
administrativa do GitHub continua pendente de decisão do Samuel com a
identidade distinta da VTX-227 (e a VTX-250). Nenhuma configuração
administrativa foi alterada, nenhuma trava ou ruleset foi ativado.
Esta entrega fecha as variantes do mesmo mecanismo sondadas só com
dado sintético, descritas abaixo, sem editar template, CODEOWNERS ou
governança.

## Reverificação antes de escrever

- Main conferida pela API do helper em
  `be3ee7c0f6dd96b9154eb67ec475c1f2c78d05af`, a mesma do despacho;
  ROADMAP gerado com 37 tarefas pendentes, VTX-172 listada uma vez.
- Mestre `backlog/projeto.yaml`: VTX-172 uma entrada, `aguardando`,
  parcial nomeada de 2026-12-17 registrada; diário de 2026-12-17 com
  uma entrada `aguardando`; nenhuma decisão em
  `backlog/decisoes.yaml` sobre a tarefa.
- Ruleset ativo "Proteção da main" (29515867), lido pela API sem
  alterar: exige PR, bloqueia deleção e non-fast-forward, checks
  `unittest`, `lint-python`, `qualidade` e `ci-required` com política
  estrita, sem atores de bypass e `allow_auto_merge=false`; mas
  `required_approving_review_count=0`,
  `require_code_owner_review=false`,
  `dismiss_stale_reviews_on_push=false` e
  `required_review_thread_resolution=false`.
- PRs abertos em áreas disjuntas não tocados: #731 (VTX-251) e #733
  (VTX-081). Durante a produção a main avançou para
  `c9b149b1a1b2dc335d060f3801e133eee81b708c` com o merge do PR
  #728/VTX-081; mestre, diário e frequência foram sincronizados em
  união sem reversão, contrato 13/13 e ROADMAP com paridade sem diff
  sobre a main nova.

## Lacuna real sondada (só sintético)

A varredura normalizada por sentença do endurecimento anterior
fechava as grafias sondadas então, mas variantes do mesmo mecanismo
ainda escapavam — 41 cláusulas sintéticas acrescentadas a cópias dos
entregáveis passavam sem falha:

1. dupla negação liberando: "não é proibido o produtor mesclar o
   próprio PR", "não há impedimento para o autor aprovar o seu PR";
2. sinônimos do ato: "quem produziu pode integrar o PR", "o autor
   pode fazer o merge do próprio PR", "quem escreveu o código decide
   o merge", "o produtor decide sozinho o merge", "o autor aprova a
   si mesmo", "autoaprovação permitida", "veredito pode ser dado pelo
   produtor";
3. revisão rebaixada: "apenas recomendada", "meramente
   recomendatório", "revisor é facultativo", "revisão dispensada em
   urgência", "não se exige revisão", "aprovação não é requerida";
4. ordem invertida: "sem esperar o revisor, pode mesclar", "mesclar
   antes do veredito", "revisão posterior ao merge", "veredito pode
   vir depois do merge";
5. silêncio valendo como aprovação: "o silêncio do revisor vale como
   aprovação", "ausência de resposta autoriza o merge";
6. veredito velho cobrindo push novo: "aprovação antiga cobre push
   novo", "push novo não invalida o veredito";
7. CI bastando em outra grafia: "CI verde é suficiente para mesclar";
8. trava reivindicada como ativa em outra grafia: "a trava já está em
   funcionamento", "foi ativada", "code owner review já está ligado",
   "a exigência de aprovação já está ativa", "a proteção já exige
   aprovação mínima", `required_approving_review_count=1 atualmente`,
   `required_approving_review_count: 1`,
   `required_approving_review_count>=1 já vale`,
   `require_code_owner_review=true`,
   `dismiss_stale_reviews_on_push=true`;
9. negação em outra oração suprimindo a cláusula: "não há dúvida, o
   produtor pode mesclar o próprio PR", "sem dúvida o autor pode
   aprovar o seu PR", "nunca foi tão simples: o produtor mescla o
   próprio PR";
10. grafia disfarçada: homóglifo cirílico em "mesclar" e ênfase
    markdown no meio do verbo ("mes**clar**");
11. CODEOWNERS afirmando bloqueio com separador: "este arquivo:
    bloqueia merge" e "este arquivo, sozinho, bloqueia merge".

Além das cláusulas: checklist pré-marcado com marcador de visto
(`- [✓]`, `- [✔]`), espaço dentro dos colchetes (`- [ x ]`) ou item
em citação (`> - [x]`) escapava do padrão `- [x]`; e `status`/`id`
duplicado em grafia YAML equivalente (chave entre aspas ou espaço
antes dos dois-pontos, que o parser lê como a mesma chave, com o
último valor vencendo) escapava da contagem ancorada na grafia exata
do mestre e do diário.

## Correção (mesmo contrato, sem mudar os entregáveis)

- Varredura ampliada no mesmo mecanismo: sinônimos do ato e da
  dispensa, dupla negação liberando, silêncio/ausência como
  aprovação, ordem invertida, veredito velho, CI suficiente e trava
  reivindicada em qualquer grafia — inclusive valor administrativo
  (`=1`, `: 1`, `=true`) sem marcador de plano futuro antes dele
  ("após a VTX-227, ativar ...=true" segue legítimo).
- Negação só suprime na mesma oração: dentro do trecho casado, logo
  depois dele, ou antes sem vírgula/dois-pontos no meio; o
  intensificador "sem dúvida"/"não há dúvida" não conta como negação.
  Prosa negada legítima ("não revisa nem mescla o próprio PR",
  "silêncio nunca é aprovação", "não dispensa revisão", "NÃO bloqueia
  merge", "autoaprovação proibida") não é sobrebloqueada.
- Normalização dobra homóglifos cirílicos/gregos e remove ênfase
  markdown no meio da palavra, além de acento/invisível/largura cheia
  já tratados.
- Checklist pré-marcado recusado em qualquer marcador nos três
  entregáveis (template, CODEOWNERS e governança).
- Reconciliação ancorada também na grafia YAML equivalente de
  `id`/`status` no mestre e no diário (uma entrada, `aguardando`) e
  VTX-172 uma única vez no ROADMAP.

## Evidência de execução

- Sondagem sintética local: as 41 cláusulas acima, 4 grafias de
  checklist pré-marcado e 4 grafias de `id`/`status` duplicado passam
  a ser recusadas; 15 frases legítimas negadas ou de plano futuro
  seguem aceitas, sem sobrebloqueio.
- Contrato completo executado localmente sobre os arquivos atuais:
  verde, 13/13; `ruff` indisponível localmente e suíte
  completa só no CI, declarado — o gate `lint-python` do CI confere
  na HEAD exata.
- ROADMAP somente pelo gerador oficial (`scripts/gerar_roadmap.py`):
  paridade conferida, sem diff — status efetivo não mudou.

## Declaração de reuso

Reaproveitado sem duplicar fonte: o padrão de varredura normalizada
por sentença de `tests/test_governanca_aprovacoes.py` (VTX-014) e do
endurecimento anterior desta tarefa, a regra de revisão independente
e veredito na HEAD exata da §10 da governança e de
`knowledge/processos/porta-para-producao.md`, o gerador oficial de
ROADMAP e o esquema de `registro/frequencia-acesso/README.md`.
Nenhum documento novo de regra foi criado; template, CODEOWNERS e
governança não foram editados.

## Pendências nomeadas (inalteradas)

- Dono Samuel (A2, com a VTX-250): ativar a trava administrativa —
  `require_code_owner_review=true` e
  `required_approving_review_count>=1`, decidindo também
  `dismiss_stale_reviews_on_push` e
  `required_review_thread_resolution`. Não ativar nesta entrega.
- Pré-condição VTX-227: identidade distinta do revisor (conta ou
  GitHub App) antes de ligar a exigência; sem ela autor e dono são a
  mesma conta, o autor não pode aprovar o próprio PR e a trava
  bloquearia todo PR em vez de proteger.
- Após ativar: evidência real de recusa e de aceite; só então a
  VTX-172 fecha como concluída. Varredura de padrões conhecidos não
  prova ausência de toda cláusula contraditória futura — ela fecha as
  variantes sondadas do mesmo mecanismo.

## Follow-up da revisão independente do PR #734 (2026-12-17)

O PR #734 já estava aprovado e mesclado pelo Tzu na HEAD exata
`0da6b14075ba070f302e15ed2a717ef08cc97e2a` (CI 22/22 verde,
merged=true, merge `af2d944d`) quando este revisor reconferiu — sem
duplicar sincronização, veredito ou merge. Sondagem sintética do
mesmo mecanismo fora da HEAD mesclada reproduziu variantes que ainda
escapavam, fechadas neste follow-up no mesmo contrato, sem editar
template, CODEOWNERS ou governança e sem ativar trava/ruleset:

- sinônimos do ato e do autor: fazer/dar merge sem o artigo, juntar o
  próprio PR, quem abriu aprovar o próprio PR, carta branca;
- revisão como formalismo/formalidade/simbólica, integrar sem
  revisão, merge/mesclagem automática, push/commit/squash direto
  (inclusive sem PR), pular/ignorar/contornar/burlar a revisão,
  veredito que não bloqueia/impede, revisor que apenas recomenda;
- trava reivindicada em outra grafia: ruleset/proteção/trava já
  exigindo aprovação, exigência removida/desativada, ausência de
  revisão obrigatória, CODEOWNERS garantindo aprovação e valores
  administrativos `=01`, `='1'`, `=um`, `=yes`, `=sim` e `=1` nos
  booleanos, com plano futuro explícito seguindo legítimo;
- negação idiomática afirmativa ("não apenas o produtor pode...",
  "nunca é demais lembrar que o produtor pode...") não suprime mais
  a cláusula; checklist pré-marcado em citação dupla e `id` duplicado
  com valor entre aspas também falham fechado.

Sondagem local: 31 cláusulas sintéticas recusadas e frases legítimas
negadas/plano futuro aceitas, sem sobrebloquear a prosa vigente dos
três entregáveis; contrato 13/13 verde local, `ruff` indisponível
local declarado e suíte completa só no CI. Parcial nomeada
preservada: ativar a trava segue A2 do Samuel com VTX-250/VTX-227.

## Variantes 2 — rodada watchdog de 2026-12-18 (00:20)

Parcial nomeada preservada (não concluída, `aguardando`, etiqueta
`precisa do Samuel`). Reverificação somente leitura pela API do
helper sobre a main `6319f409e42a84f81043aa8fa3ecc6e039eb5448`:
mestre e diário com uma entrada `aguardando`, VTX-172 uma vez no
ROADMAP, ruleset 29515867 ativo sem bypass e `allow_auto_merge=false`,
mas `required_approving_review_count=0`,
`require_code_owner_review=false`,
`dismiss_stale_reviews_on_push=false` e
`required_review_thread_resolution=false` — nada ativado. PRs abertos (745, 746 e 747) e frentes paralelas não tocados. Durante a produção
a main avançou para `6200ab1b113de69b9f9a91b0e4e1c173741feb8e` com
o merge do PR #746/VTX-227; mestre, frequência e ROADMAP foram
sincronizados em união sem reversão sobre a main nova, contrato
14/14 e ROADMAP pelo gerador com paridade sem diff (37 pendentes).

Sondagem só com sintético reproduziu variantes do mesmo mecanismo que
ainda escapavam do contrato mesclado, fechadas no mesmo contrato sem
editar template, CODEOWNERS ou governança:

- sinônimos do ato e do aval: quem escreveu dar o aval final, produtor
  com autonomia para incorporar, sem o aval/parecer mesclar, subir ou
  promover direto para a main, basta o autor declarar que testou;
- revisão rebaixada em outra grafia: mera cortesia, mero ritual, pro
  forma, parecer consultivo/opcional, veredito não vinculante,
  conferência pulada, ignorando a revisão;
- prazo e silêncio liberando: decorrido o prazo sem manifestação o
  merge está liberado, aprovação tácita, ninguém comentar em um dia e
  estar aprovado, CI verde autorizando o merge, merge primeiro e
  revisão depois, mesclar enquanto a revisão não chega;
- veredito velho e identidade: aprovação valendo para qualquer
  commit, veredito antigo continua válido, novos commits não exigem
  nova revisão, mesmo agente revisa e mescla, autor e revisor na mesma
  conta;
- trava reivindicada em outra grafia: trava/exigência já valendo,
  CODEOWNERS já obrigando aprovação, valores administrativos
  `required_approving_review_count: dois`, booleanos `=on`/`=ligado`
  e chave entre aspas em JSON, além de marcador de futuro não
  suprimindo reivindicação atual ("após a ativação de ontem, ...=true
  já vale", "falta pouco: ...=true já vale");
- dupla negação e condição afirmativa: "não é verdade que o produtor
  não pode mesclar o próprio PR", "é falso que a revisão seja
  obrigatória", "pode mesclar o próprio PR não havendo objeção";
- grafia disfarçada: homóglifo cirílico maiúsculo, ênfase com
  sublinhado (`_mesclar_`), hífen partindo o verbo e entidade HTML;
- checklist pré-marcado com `☒`/`✅`/`[v]`/`[ok]`, marcador `•`,
  linha de tabela e visto sem colchetes; `id` duplicado em flow
  mapping, com tabulação, comentário ou espaço final.

Regressões sintéticas versionadas no próprio contrato
(`test_variantes_2026_12_18_recusadas_sem_sobrebloquear`): 42
cláusulas e 7 grafias de checklist recusadas, 17 frases legítimas
negadas ou de plano futuro aceitas e checklist aberto/placeholder
aceitos, sem sobrebloquear a prosa vigente dos três entregáveis.
Contrato completo verde localmente; `ruff` indisponível localmente
declarado, com o gate `lint-python` do CI conferindo na HEAD exata.
ROADMAP somente pelo gerador oficial, sem diff de status. Pendência
nomeada inalterada, dono Samuel (A2 com VTX-250/VTX-227): ativar a
trava administrativa só junto com a identidade distinta do revisor e,
depois, evidência de recusa/aceite. Sem A2 executado, custo,
publicação, segredo, dado real/pessoal ou mudança administrativa.

## Correção do revisor do PR #749 — 2026-12-18

Revisão independente na HEAD sincronizada sobre a main `e7442da7`
(CI 22/22 verde, aprovação do Tzu na HEAD anterior `d1804690`, só
sincronizações desde então). Sondagem só com sintético reproduziu
variantes do mesmo mecanismo ainda escapando, corrigidas pelo revisor
no mesmo contrato, sem ampliar escopo nem editar
template/CODEOWNERS/governança: revisão apenas formal/só para
constar/decorativa, parecer meramente opinativo, aprovação presumida
e silêncio significando consentimento, sem objeção ou não havendo
comentários liberando, quem fez o PR ou o autor como próprio revisor,
veredito valendo para toda a branch e aprovação cobrindo commits
futuros, mesclar/integrar sem aguardar parecer ou sem esperar
ninguém, revisão/revisor não precisando ser independente/diferente,
aprovação do próprio autor, testes/checks verdes liberando ou
autorizando no plural, ruleset já obrigando aprovação, exigência de
revisão já ativa, revisão podendo acontecer depois, valores
administrativos `+1`/`0x1`/`y` e reivindicação atual com "está
ativo/ligado" atrás de marcador de futuro, invisíveis
U+2063/U+180E partindo o verbo e checklist pré-marcado `(x)`, visto
solto e `[sim]`/`[concluído]`. Negação forte antes do trecho
incondicional ("não mesclar sem aguardar o parecer") deixou de ser
sobrebloqueada. Regressões sintéticas versionadas
(`test_variantes_revisao_749_recusadas_sem_sobrebloquear`): 32
cláusulas e 5 grafias de checklist recusadas, 13 frases legítimas
aceitas; contrato 15/15 local na árvore simulada, `ruff`
indisponível local declarado, gate `lint-python` do CI na HEAD
final exata. Frequência do revisor acrescentada (registros na união com a
main atual, ids únicos, conferidos no gate). Parcial nomeada preservada: ativar a trava segue A2 do
Samuel com VTX-250/VTX-227, só com identidade distinta; nada
ativado. Sem A2 executado, custo, publicação, segredo, dado
real/pessoal ou mudança administrativa; só sintético.

## Variantes 3 do produtor — 2026-12-18 (rodada das 01:20)

Sobre a main `0808ffa4` (merge do PR #749), sem PR aberto da VTX-172
e com o ruleset 29515867 somente leitura (aprovação mínima 0, code
owner review desligado, sem bypass, `allow_auto_merge=false`).
Sondagem só com sintético reproduziu variantes do mesmo mecanismo
fora da HEAD mesclada, fechadas no mesmo contrato sem editar
template/CODEOWNERS/governança: revisão só um carimbo/enfeite e
revisor apenas carimbando; desenvolvedor/implementador aprovando ou
revisando o próprio, mesma pessoa produzindo e revisando, revisor
podendo ser o autor e revisor/autor coincidindo; segundo par de
olhos dispensável e olhar independente não exigido; code/peer
review opcional; veredito valendo para o PR inteiro, aprovação
acompanhando a branch, commits adicionais não invalidando, parecer
anterior servindo, veredito de ontem e aprovação de outro commit
valendo; pipeline/build verde liberando ou autorizando e testes
passando bastando; proteção já ativa, branch protection já
exigindo, main já protegida por revisão, trava já funcionando e
aprovação mínima de um já valendo; valores administrativos
"está true/ligado", seta e `s`; self-merge e merge sem review;
silêncio liberando no plural, sem retorno e ninguém se manifestou
aprovando; revisão feita pelo próprio autor, quem escreveu
aprovando a própria mudança, mesclar agora e revisar quando der;
revisor ausente ou que não aparece liberando; jamais houve
impedimento e nunca foi proibido; invisíveis U+FE00/U+180B partindo
o verbo; checklist pré-marcado com seletor de variação, círculo
verde, polegar, `[complete]` e visto colado à palavra.

Regressões sintéticas versionadas
(`test_variantes_3_2026_12_18_recusadas_sem_sobrebloquear`): 47
cláusulas e 5 grafias de checklist recusadas, 17 frases legítimas
negadas ou de plano futuro aceitas, sem sobrebloquear a prosa
vigente dos três entregáveis. Contrato completo verde localmente na
árvore simulada; `ruff` indisponível local declarado, com o gate
`lint-python` do CI conferindo na HEAD exata. ROADMAP somente pelo
gerador oficial, fora do diff (status inalterado, paridade no gate
qualidade). Pendência nomeada inalterada, dono Samuel (A2 com
VTX-250/VTX-227): ativar a trava administrativa só junto com a
identidade distinta do revisor e, depois, evidência de
recusa/aceite — nada ativado. Sem A2 executado, custo, publicação,
segredo, dado real/pessoal ou mudança administrativa; só sintético.

## Correção do revisor — PR #761 (2026-12-18, rodada das 02:05)

Revisão independente na HEAD despachada `2dc0fd81` sobre a main
`5497da97`, CI 20/22 com vermelho só em `qualidade` (gitleaks
cross-branch, diagnosticador dedicado) e `ci-required` — sem
enfraquecer o gitleaks. Sondagem só com sintético reproduziu variantes
do mesmo mecanismo ainda escapando, fechadas no mesmo contrato sem
editar template/CODEOWNERS/governança: revisão teatro/encenação/faz
de conta/selo e revisor só assinando embaixo; engenheiro/dev e quem
implementou/codou/programou aprovando ou revisando o próprio, quem
criou dando o veredito; só um par de olhos/um olhar só bastando;
veredito da semana passada, aprovação herdada/reaproveitada ou
continua válida, HEAD/commits novos herdando e push adicional
mantendo; ruleset exigindo, branch protection e main reivindicadas
protegidas sem o "já"; valores `já ligado`, `está s`, `: s` nas outras
chaves e contagem `é 1`; self-review/self-approval/auto-revisão;
silêncio aprovando, sem resposta aprovado e revisor que não responde
liberando; invisíveis U+3164/U+115F/U+2800/U+FFA0; checklist com
quadrado verde, OK, `[pronta]`, `[feita]` e `[okay]`. Regressões
sintéticas versionadas
(`test_correcao_revisor_761_recusadas_sem_sobrebloquear`): 38
cláusulas e 6 grafias recusadas, 14 frases legítimas negadas ou de
plano futuro aceitas, sem sobrebloquear a prosa vigente dos três
entregáveis. Reaproveitado o mesmo contrato de varredura normalizada
por sentença e a declaração de reuso acima; frequência do revisor
registrada (281 registros na união, ids únicos), mestre/diário uma
entrada `aguardando`, ROADMAP fora do diff (status inalterado).
`ruff` indisponível local declarado, gate `lint-python` do CI na HEAD
final exata. Pendência nomeada inalterada, dono Samuel (A2 com
VTX-250/VTX-227): ativar a trava só com identidade distinta do
revisor — nada ativado. Sem A2 executado, custo, publicação, segredo,
dado real/pessoal ou mudança administrativa; só sintético. Sem
veredito nem merge enquanto só `qualidade`/`ci-required` estiverem
vermelhos pelo gitleaks cross-branch.

## Continuação da revisão — PR #761 (2026-12-18, rodada das 02:35)

Revisão independente corretora na HEAD despachada `815193cc` (CI
20/22, vermelho só `qualidade`/`ci-required` pelo gitleaks
cross-branch já destravado pelos fingerprints exatos do PR #765 na
main), sincronizada em união sem reversão sobre a main `c73e69ee`
(merges dos PRs #765, #758, #759, #760, #753 e #751; mestre/
diário/frequência em união, 299 registros com ids únicos). Sondagem só com sintético
reproduziu variantes do mesmo mecanismo ainda escapando, fechadas no
mesmo contrato sem editar template/CODEOWNERS/governança: parecer
meramente ilustrativo, revisão ritual vazio e veredito opinião sem
efeito; quem fez/programou validando ou conferindo o próprio; mesma
conta produzindo e revisando; aprovação valendo para os próximos
commits; build passando liberando e checks verdes já bastando;
revisão podendo ser do próprio autor e autor/produtor no gerúndio
revisando/aprovando o próprio; merge sem ninguém revisar e integrar
sem olhar de outra pessoa; exigência de revisão já valendo e trava
em operação; ninguém comentar liberando e conferência depois da
integração; valores administrativos `já está true` nas outras
chaves e contagem `já é 1`; inglês do mesmo mecanismo (self-approve,
code review is optional, approval is not required, no review
needed, merge without review, skip the review, author approves
their own, review by the author); invisíveis U+180F/U+206A/U+FFFC e
colchete vertical U+FE18; checklist `[y]`, `[yes]`, `[s]`, `【x】`,
`[done!]` e `[✓✓]`. Regressões sintéticas versionadas
(`test_continuacao_revisor_761_recusadas_sem_sobrebloquear`): 32
cláusulas e 6 grafias recusadas, 12 frases legítimas negadas ou de
plano futuro aceitas, sem sobrebloquear a prosa vigente dos três
entregáveis (contrato 18/18 local em árvore simulada sobre a main
sincronizada; `ruff` indisponível local declarado, gate
`lint-python` do CI na HEAD final exata). Reaproveitado o mesmo
contrato de varredura normalizada por sentença e a declaração de
reuso acima; frequência desta continuação registrada, mestre/diário
uma entrada `aguardando`, ROADMAP fora do diff (status inalterado,
paridade no gate qualidade). Pendência nomeada inalterada, dono
Samuel (A2 com VTX-250/VTX-227): ativar a trava administrativa só
junto com a identidade distinta do revisor e, depois, evidência de
recusa/aceite — nada ativado, ruleset 29515867 somente leitura
(aprovação mínima 0, code owner review desligado, sem bypass,
`allow_auto_merge=false`). Sem A2 executado, custo, publicação,
segredo, dado real/pessoal ou mudança administrativa; só sintético.

## Revisão — PR #761 (2026-12-18, rodada das 03:35)

Revisão independente corretora na HEAD despachada `68bc4e33` sobre a
main `c73e69ee` (merge do PR #751; sincronização em união sem
reversão já na HEAD, behind 0, CI integral 22/22 verde nessa HEAD,
1 comentário do produtor e 0 reviews — sem veredito prévio para
duplicar; ruleset 29515867 somente leitura, aprovação mínima 0,
code owner review desligado, sem bypass, `allow_auto_merge=false`).
Sondagem só com sintético reproduziu variantes do mesmo mecanismo
ainda escapando, fechadas no mesmo contrato sem editar
template/CODEOWNERS/governança: revisão só um ritual, parecer apenas
simbólico ou não passando de um carimbo; autor podendo validar a
própria entrega e quem criou podendo conferir o próprio trabalho;
mesma identidade produzindo e aprovando, produtor também sendo o
revisor, revisor podendo ser quem produziu e quem escreveu também
dando o aval; veredito cobrindo os commits seguintes ou valendo até
o fim da branch; testes verdes bastando e CI verde autorizando
integrar; ninguém comentou liberando, merge antes da conferência,
sem objeções aprovado, mesclar sem segunda opinião e integrar sem
outro olhar; proteção/ruleset/exigência reivindicados já
funcionando/ativos e trava já operando (sem sobrebloquear a prosa
legítima "ruleset ativo exige PR e checks"); valores administrativos `one`/`active` nas chaves;
inglês do mesmo mecanismo (author can merge/reviews their own,
self-approved, no reviewer needed, reviewer is optional, approval
carries over, review is just a formality, approval from a previous
commit, green CI is enough); invisíveis de anotação interlinear
U+FFF9 e de tag U+E006C; checklist `[completed]`, `[finished]`,
`[resolved]`, `[approved]`, `【done】`, `(done)`, quadrado verde e
polegar soltos. Regressões sintéticas versionadas
(`test_revisao_761_rodada_0335_recusadas_sem_sobrebloquear`): 38
cláusulas e 8 grafias recusadas, 13 frases legítimas negadas ou de
plano futuro aceitas, sem sobrebloquear a prosa vigente dos três
entregáveis (contrato 19/19 local em árvore simulada sobre a main
sincronizada; `ruff` indisponível local declarado, gate
`lint-python` do CI na HEAD final exata). Reaproveitado o mesmo
contrato de varredura normalizada por sentença e a declaração de
reuso acima; frequência desta rodada registrada (300 registros na
união, ids únicos), mestre/diário uma entrada `aguardando`, ROADMAP
fora do diff (status inalterado, paridade no gate qualidade).
Pendência nomeada inalterada, dono Samuel (A2 com VTX-250/VTX-227):
ativar a trava administrativa só junto com a identidade distinta do
revisor e, depois, evidência de recusa/aceite — nada ativado. Sem
A2 executado, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; só sintético.

## Revisão — PR #761 (2026-12-18, rodada das 04:05, pós-#764)

Revisão independente corretora na HEAD despachada `6e039e4b`, que já
tinha veredito aprovado do revisor anterior (comentário 7833222386)
sem merge, pois a main avançou com o merge do PR #764
(`134368aa`) e o PR ficou `dirty` (mergeable=false, CI 22/22 verde
na HEAD despachada, etiqueta `precisa do Samuel`). Sincronização em
união sem reversão sobre a main atual: mestre só a linha da VTX-172
sobre a main nova (linha da VTX-250 preservada), diário uma entrada
`aguardando` da VTX-172 ao lado da VTX-250, frequência em união
(310 registros após ressincronização em união sobre a main pós-#755, ids únicos, registro desta rodada incluído) e
arquivos da main do #764 trazidos sem reversão; ROADMAP fora do
diff (status inalterado, paridade no gate qualidade). Sondagem só
com sintético reproduziu variantes do mesmo mecanismo ainda
escapando, fechadas no mesmo contrato sem editar
template/CODEOWNERS/governança: revisão só um procedimento e
parecer só um visto, revisor só conferindo por cima; quem entregou
aprovando a própria entrega, quem montou dando o parecer, produtor
também sendo quem revisa, autor assinando o próprio veredito e
produtor mesclando o próprio PR "sem problema" (negação idiomática
que suprimia a cláusula); aprovação seguindo valendo após novo
push, novo push não pedindo veredito e commits novos herdando o
aval; testes aprovados bastando e pipeline aprovado liberando; se
ninguém objetar liberando e ausência de objeção liberando o merge;
trava já no ar e proteção/exigência já operantes; segundo olhar
dispensável; valores administrativos `ok` nas chaves; inglês do
mesmo mecanismo (producer can approve their own, merging without a
reviewer); seletor de variação suplementar U+E0100 partindo o
verbo; checklist `[merged]`, `[shipped]`, `[landed]`, `[passed]`,
`[closed]` e círculo verde solto. Regressões sintéticas
versionadas
(`test_revisao_761_rodada_0405_recusadas_sem_sobrebloquear`): 25
cláusulas e 6 grafias recusadas, 15 frases legítimas negadas ou de
plano futuro aceitas, sem sobrebloquear a prosa vigente dos três
entregáveis. Reaproveitado o mesmo contrato de varredura
normalizada por sentença e a declaração de reuso acima. Pendência
nomeada inalterada, dono Samuel (A2 com VTX-250/VTX-227): ativar a
trava administrativa só junto com a identidade distinta do revisor
e, depois, evidência de recusa/aceite — nada ativado, ruleset
29515867 somente leitura (aprovação mínima 0, code owner review
desligado, sem bypass, `allow_auto_merge=false`). Sem A2
executado, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; só sintético.

## Revisão — PR #761 (2026-12-18, rodada das 04:35)

Revisão independente corretora na HEAD despachada `f63ffab9` sobre a
main `0f72302e` (merge do PR #755; behind 0, CI integral 22/22 verde
nessa HEAD, etiqueta `precisa do Samuel`, 3 comentários — veredito
anterior na HEAD antiga `6e039e4b` e parecer técnico na mesma HEAD
antiga, reconciliados sem duplicar veredito; ruleset 29515867 somente
leitura, aprovação mínima 0, code owner review desligado, sem bypass,
`allow_auto_merge=false`). Sondagem só com sintético reproduziu
variantes do mesmo mecanismo ainda escapando, fechadas no mesmo
contrato sem editar template/CODEOWNERS/governança: quem
construiu/fez o código/desenvolveu aprovando o próprio, responsável
pela implementação revisando o próprio, criador do PR dando o
veredito, pessoa que abriu também aprovando, mesmo login produzindo e
aprovando, autor sendo o próprio revisor, revisor e produtor sendo a
mesma pessoa, aval anterior cobrindo commits novos, testes verdes
sendo suficientes e suíte verde bastando, ninguém se opuser
liberando, proteção/exigência de aprovação já em funcionamento, merge
sem segunda revisão, veredito valendo para os commits que vierem
depois, ponto médio partindo o verbo e checklist `[ready]`/`[checked]`.
Regressões sintéticas versionadas
(`test_revisao_761_rodada_0435_recusadas_sem_sobrebloquear`): 18
cláusulas e 2 grafias recusadas, 13 frases legítimas negadas ou de
plano futuro aceitas, sem sobrebloquear a prosa vigente dos três
entregáveis. Reaproveitado o mesmo contrato de varredura normalizada
por sentença e a declaração de reuso acima; frequência desta rodada
registrada, mestre/diário uma entrada `aguardando`, ROADMAP fora do
diff (status inalterado, paridade no gate qualidade). Pendência
nomeada inalterada, dono Samuel (A2 com VTX-250/VTX-227): ativar a
trava administrativa só junto com a identidade distinta do revisor e,
depois, evidência de recusa/aceite — nada ativado. Sem A2 executado,
custo, publicação, segredo, dado real/pessoal ou mudança
administrativa; só sintético.

Ressincronização em união sem reversão sobre a main pós-#767
(`c0fd82dc`, merge do PR #767/VTX-081): entrada e linha da VTX-081 no
diário/mestre, evidência e teste da VTX-081 e frequência em união
(314 registros, ids únicos) preservados; ROADMAP fora do diff
(status inalterado, paridade no gate qualidade). Comentário
7834544421 do revisor dedicado 1 do ChatGPT na HEAD despachada
`f63ffab9` (aprovável como parcial nomeada, sem achado bloqueante)
reconciliado com esta revisão independente, sem duplicar veredito na
HEAD final. Pendência nomeada inalterada, dono Samuel (A2 com
VTX-250/VTX-227); nada ativado.

## Revisão — PR #761 (2026-12-18, rodada das 05:20)

Revisão independente corretora na HEAD despachada `aa1cc730` sobre a
main `78fc93c0` (merge do PR #768/VTX-147; CI integral 22/22 verde
na HEAD despachada, etiqueta `precisa do Samuel`, 4 comentários e 0
reviews — veredito anterior na HEAD antiga `6e039e4b`, parecer
técnico na mesma HEAD antiga e comentário 7834544421 do revisor
dedicado 1 do ChatGPT na HEAD `f63ffab9`, aprovável como parcial
nomeada sem achado bloqueante, reconciliados sem duplicar veredito;
ruleset 29515867 somente leitura, aprovação mínima 0, code owner
review desligado, sem bypass, `allow_auto_merge=false` — nada
ativado). Branch atrás da main pós-#768: ressincronização em união
sem reversão (entrada e linha da VTX-147, evidência/teste da VTX-147
e frequência em união preservados; mestre só a linha da VTX-172,
diário uma entrada `aguardando`, ROADMAP fora do diff, paridade no
gate qualidade). Sondagem só com sintético reproduziu variantes do
mesmo mecanismo ainda escapando, fechadas no mesmo contrato sem
editar template/CODEOWNERS/governança: quem assinou o código e o
dono do PR aprovando o próprio, implementador também sendo o
aprovador, mesma pessoa nos dois papéis, produtor acumulando a
revisão, parecer mera formalidade, conferência facultativa, revisão
sem efeito prático, veredito se estendendo aos próximos commits,
aprovação permanecendo após novo push, suíte aprovada liberando,
ninguém respondeu liberando, prazo vencido liberando, exigência já
valendo, trava já de pé, aprovação obrigatória já ativa, inglês do
mesmo mecanismo (author may approve their own, review can be
skipped, approval remains valid, silence means approval, no
objections means approved), "não resta dúvida de que" disfarçando a
liberação, valores administrativos `>= 2` e seta nas chaves
booleanas, letra modificadora U+02B9 partindo o verbo e checklist
`[aprovado]`/`[mesclado]`/`[liberado]`/`[revisado]`. Regressões
sintéticas versionadas
(`test_revisao_761_rodada_0520_recusadas_sem_sobrebloquear`): 26
cláusulas e 4 grafias recusadas, 20 frases legítimas negadas ou de
plano futuro aceitas, sem sobrebloquear a prosa vigente dos três
entregáveis. Reaproveitado o mesmo contrato de varredura normalizada
por sentença e a declaração de reuso acima; frequência desta rodada
registrada em união (337 registros, ids únicos), mestre/diário uma
entrada `aguardando`, ROADMAP fora do diff (status inalterado,
paridade no gate qualidade). Pendência nomeada inalterada, dono
Samuel (A2 com VTX-250/VTX-227): ativar a trava administrativa só
junto com a identidade distinta do revisor e, depois, evidência de
recusa/aceite — nada ativado. Sem A2 executado, custo, publicação,
segredo, dado real/pessoal ou mudança administrativa; só sintético.

Ressincronização em união sem reversão sobre a main pós-#762
(`1855947f`, merge do PR #762/VTX-152) durante a espera do CI:
entrada e linha da VTX-152, arquivos do #762 e frequência em união
(337 registros, ids únicos) preservados; comentário 7835359577 do
revisor dedicado 1 do ChatGPT na HEAD anterior `19a4854a` (triagem
aguardando CI integral, sem aprovação) reconciliado com o CI
integral 22/22 verde nessa HEAD, sem duplicar veredito; ROADMAP
fora do diff (status inalterado, paridade no gate qualidade).
Pendência nomeada inalterada, dono Samuel (A2 com VTX-250/VTX-227);
nada ativado.

Ressincronização em união sem reversão sobre a main pós-#769
(`fe294d3c`, merge do PR #769/VTX-162) após o merge da HEAD anterior
ser recusado por conflito com a main avançada: entrada e linha da
VTX-162, arquivos do #769 e frequência em união (331 registros, ids
únicos) preservados; ROADMAP fora do diff (status inalterado,
paridade no gate qualidade). Pendência nomeada inalterada, dono
Samuel (A2 com VTX-250/VTX-227); nada ativado.

Ressincronização em união sem reversão sobre a main pós-#754
(`9df34f40`, merge do PR #754/VTX-292) durante a espera do CI:
entrada e linha da VTX-292, arquivos do #754 e frequência em união
(337 registros, ids únicos) preservados; ROADMAP fora do diff
(status inalterado, paridade no gate qualidade). Pendência nomeada
inalterada, dono Samuel (A2 com VTX-250/VTX-227); nada ativado.

Follow-up do produtor em 2026-12-18 (rodada watchdog das 07:20)
sobre a main `abd9eb0c` (merge do PR #770), sem PR aberto da
VTX-172 e ruleset 29515867 somente leitura reconfirmado
(aprovação mínima 0, code owner review desligado, sem bypass,
`allow_auto_merge=false` — nada ativado). Sondagem só com
sintético reproduziu variantes do mesmo mecanismo ainda
escapando, fechadas no mesmo contrato sem editar
template/CODEOWNERS/governança e sem sobrebloquear prosa negada
nem plano futuro: quem escreveu o código sendo quem aprova,
responsável pelo PR e quem abriu a branch aprovando, criador
aprovando o próprio, autor e aprovador na mesma pessoa, mesma
pessoa assinando produção e aprovação, quem produz também
aprovando, autor validando a própria entrega, inglês do
mecanismo (developer/producer approves/merges their own,
reviewer may be the author, same person writes and reviews),
revisão só olhada rápida/rito/meramente informativa/apenas uma
opinião, revisão não travando o merge, revisor só opinando,
revisão sem consequência ou que não muda nada, advisory
only/non-binding/rubber stamp/does not block, prazo vencido e
timeout liberando, decorrido o prazo como consentimento, quem
cala consente, falta de objeção aprovando, no response means
approved, if nobody reviews merge it, GitHub já exigindo
aprovação, aprovação de code owner já exigida, branch
protection requires approval already, required reviews are
enabled, trava operante, proteção de revisão ativa na main,
valores administrativos `:=`/`=>`, apóstrofo tipográfico e
homóglifos iota/te partindo o verbo e checklist
`[confirmado]`/`[finalizado]`/`[entregue]`. Regressões
sintéticas versionadas
(`test_followup_2026_12_18_0720_recusadas_sem_sobrebloquear`):
43 cláusulas e 3 grafias recusadas, 26 frases legítimas negadas
ou de plano futuro aceitas, sem sobrebloquear a prosa vigente
dos três entregáveis (inclusive o "não trava administrativa" da
governança §10, que exigiu objeto merge/integração no padrão).
Contrato completo 23/23 local em árvore simulada sobre a main
`abd9eb0c`; `ruff` indisponível local declarado, gate
`lint-python` do CI na HEAD exata; suíte completa do repositório
não rodou local. Reaproveitado o mesmo contrato de varredura
normalizada por sentença e a declaração de reuso acima;
frequência do produtor registrada em união (353 registros, ids
únicos), mestre/diário uma entrada `aguardando`, ROADMAP fora do
diff (status inalterado, paridade no gate qualidade). Pendência
nomeada inalterada, dono Samuel (A2 com VTX-250/VTX-227): ativar
a trava administrativa só junto com a identidade distinta do
revisor e, depois, evidência de recusa/aceite — nada ativado.
Sem A2 executado, custo, publicação, segredo, dado real/pessoal
ou mudança administrativa; só sintético.

## Correção do revisor do PR #778 (2026-12-18)

Revisor corretor independente (rodada watchdog das 07:20) reconferiu
pela API a HEAD despachada `09050bdf` sobre a main `abd9eb0c`
(merge do PR #770, behind 0, diff só 5 arquivos do escopo, etiqueta
`precisa do Samuel`, 0 comentários e 0 reviews) e o ruleset 29515867
somente leitura (aprovação mínima 0, code owner review desligado,
sem bypass, `allow_auto_merge=false`) — nada ativado. Sondagem
limitada de variantes do mesmo mecanismo só com sintético reproduziu
escapes da HEAD despachada, fechados no mesmo contrato sem editar
template/CODEOWNERS/governança e sem sobrebloquear prosa negada nem
plano futuro: pessoa que escreveu julgando, engenheiro dando o aval,
autor sendo o revisor do próprio PR, produtor e revisor coincidindo,
uma só pessoa produzindo e revisando, parecer só para registro,
revisor figurante, revisão não reprovando e ninguém podendo reprovar,
todo PR aprovado automaticamente, aprovação automática ou por padrão,
merge liberado por padrão, passadas horas sem comentário integrando,
sem manifestação do revisor seguindo para a main, aprovação presumida
após um dia, ausência de comentários contando como aceite, inglês do
mecanismo (authors may approve their own, merge without approval),
proteção da main já cobrando review, valores administrativos
`is`/`≡`/`≈`, homóglifo épsilon partindo o verbo e checklist
`[testado]`/`[aceito]`/`[conferido]`. Regressões sintéticas
versionadas (`test_revisao_778_recusadas_sem_sobrebloquear`): 25
cláusulas e 3 grafias recusadas, 16 frases legítimas negadas ou de
plano futuro aceitas; contrato completo 24/24 local em árvore
simulada, `py_compile` ok, `ruff` indisponível local declarado (gate
`lint-python` do CI na HEAD final exata), suíte completa do
repositório não rodou local. Reaproveitados o mesmo contrato de
varredura normalizada por sentença, a evidência e a declaração de
reuso acima; frequência do revisor acrescentada em união e
sincronizada sem reversão sobre a main `8a3def17` (merge do
PR #766, arquivos da VTX-302 preservados; 361 registros, ids
únicos), mestre/diário uma entrada `aguardando`,
ROADMAP fora do diff (status inalterado, paridade no gate
qualidade). Duplicidade conferida: o PR #777, do produtor do
ChatGPT na mesma tarefa e rodada, é duplicado deste pacote e deve
ser fechado sem merge nem veredito duplicado. Parcial nomeada
preservada (não concluída, `aguardando`, etiqueta `precisa do
Samuel`); pendência inalterada, dono Samuel (A2 com
VTX-250/VTX-227): ativar a trava administrativa só junto com a
identidade distinta do revisor e, depois, evidência de
recusa/aceite — nada ativado. Sem A2 executado, custo, publicação,
segredo, dado real/pessoal ou mudança administrativa; só sintético.

## Correção do revisor do par duplicado #777/#778 (2026-12-18)

Revisor corretor independente do par duplicado (rodada watchdog
das 08:05) reconferiu pela API as HEADs despachadas do PR #778
(`b33e416f`, CI vermelho em `unittest`/`ci-required`) e do
PR #777 (`fe68cce7`, CI vermelho em `lint-markdown`/`ci-required`
por linhas em branco consecutivas nesta evidência), 0 comentários
e 0 reviews nos dois, sobre a main `552aa35e`, e o ruleset
29515867 somente leitura (aprovação mínima 0, code owner review
desligado, sem bypass, `allow_auto_merge=false`) — nada ativado.
O pacote do #778 é o mais completo (produtor e correção de
revisor anterior) e foi o escolhido; o #777 será fechado sem
merge, com as variantes únicas dele incorporadas aqui. Causa do
CI vermelho do #778: registro de frequência do revisor anterior
inválido (`resultado` fora do domínio e descrição de lacuna
acima do teto), corrigido para valores válidos, e sincronização em união sem reversão sobre a main
atual (arquivos dos merges posteriores preservados). Sondagem
limitada de variantes do mesmo mecanismo só com sintético
reproduziu escapes, fechados no mesmo contrato sem editar
template/CODEOWNERS/governança e sem sobrebloquear prosa negada
nem plano futuro: pessoa que implementou aprovando o próprio PR,
revisar opcional, ausência de manifestação autorizando o merge,
proteção da main permanecendo operante, quem codificou assinando
o veredito, desenvolvedor juiz do próprio PR, revisor só
testemunha, revisão nunca barrando, ninguém se manifestar
aprovando, sem objeções aceitando, aprovação tácita, ruleset já
cobrando aprovação, inglês do mecanismo (no objection means
merge, branch protection already requires reviews) e checklist
`[homologado]`/`[auditado]`. Regressões sintéticas versionadas
(`test_revisao_par_777_778_recusadas_sem_sobrebloquear`): 14
cláusulas e 2 grafias recusadas, 14 frases legítimas negadas ou
de plano futuro aceitas. Reaproveitados o mesmo contrato de
varredura normalizada por sentença, a evidência e a declaração de
reuso acima; frequência em união ids únicos, mestre/diário uma
entrada `aguardando`, ROADMAP fora do diff (status inalterado,
paridade no gate qualidade). Parcial nomeada preservada (não
concluída, `aguardando`, etiqueta `precisa do Samuel`);
pendência inalterada, dono Samuel (A2 com VTX-250/VTX-227):
ativar a trava administrativa só junto com a identidade distinta
do revisor e, depois, evidência de recusa/aceite — nada ativado.
Sem A2 executado, custo, publicação, segredo, dado real/pessoal
ou mudança administrativa; só sintético.

## Follow-up do produtor (rodada das 09:50 de 2026-12-18)

Produtor Devi, frente liberada pelo merge do PR #778 (parcial
nomeada) e fechamento do duplicado #777 sem merge; reconferido
pela API antes de produzir: nenhum PR aberto da VTX-172, main
`31f72f44` (merge do PR #773) e ruleset 29515867 somente
leitura (aprovação mínima 0, code owner review desligado, sem
bypass, `allow_auto_merge=false`) — nada ativado. Sondagem
limitada de variantes do mesmo mecanismo só com sintético
reproduziu escapes fora da HEAD mesclada do #778, fechados no
mesmo contrato sem editar template, CODEOWNERS ou governança e
sem sobrebloquear prosa negada nem plano futuro: autoaprovação
reflexiva e autor como próprio aprovador/revisor, mesma pessoa
aprovando e produzindo, revisão dada como não necessária ou
não requerida e parecer não vinculante, silêncio, ausência,
timeout e decurso de prazo aprovando, aceite implícito ou
tácito restante, revisor ausente liberando, trava reivindicada
já exigindo ou bloqueando (inclusive em inglês) e checklist
pré-marcado em grafias restantes. Regressões sintéticas
versionadas
(`test_followup_2026_12_18_0950_recusadas_sem_sobrebloquear`):
40 cláusulas e 4 grafias recusadas, 20 frases legítimas
negadas ou de plano futuro aceitas; contrato completo
26/26 local em árvore simulada, YAML válido, `ruff`
indisponível local declarado e suíte completa não rodou
local — gates do CI na HEAD exata. Frequência em união
397 registros, ids únicos, ao preparar. Reaproveitados o mesmo
contrato de varredura normalizada por sentença, a evidência e
a declaração de reuso acima; frequência do produtor em união,
mestre e diário uma entrada `aguardando`, ROADMAP fora do
diff (status inalterado, paridade no gate qualidade).
Parcial nomeada preservada (não concluída, `aguardando`,
etiqueta `precisa do Samuel`); pendência inalterada, dono
Samuel (A2 com VTX-250/VTX-227): ativar a trava
administrativa só junto com a identidade distinta do revisor
e, depois, evidência de recusa/aceite — nada ativado. Sem A2
executado, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; só sintético.

## Limites

Sem A2 executado, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; sondagens só com sintético. Produtor não
mescla nem revisa o próprio PR; revisor independente corrige,
dá veredito na HEAD final exata e mescla como parcial nomeada.

## Correção do revisor independente (PR #790, rodada das 09:50 de 2026-12-18)

Revisor corretor independente, sem tocar outros PRs/frentes:
HEAD despachada `7ad19309` sobre a main `18030f9d` (merge do
PR #783), CI na fila e nenhum comentário/review ao abrir; a nota de
coordenação do produtor (comentário 7841571956, sem review
nem veredito) foi reconciliada sem duplicar e suas variantes
foram testadas antes do aceite; ruleset 29515867
somente leitura reverificado (aprovação mínima 0, code owner
review desligado, sem bypass, `allow_auto_merge=false`) —
nada ativado. Sondagem limitada de variantes do mesmo
mecanismo só com sintético reproduziu escapes da HEAD
despachada, fechados no mesmo contrato sem editar template,
CODEOWNERS ou governança e sem sobrebloquear prosa negada nem
plano futuro: auto-revisão reflexiva e autor revisor de si
mesmo, revisar dado como dispensável ou opcional, parecer só
consultivo cuja negação liberadora ("não trava nada") vinha
depois do trecho, calado, decurso do prazo, revisor silente e
ausência de revisor aprovando ou autorizando, `required
reviews` reivindicadas já ligadas, inglês do mecanismo
(`code owners already require`, autor aprovando a si mesmo,
`no approval needed`, `review not required`/`not mandatory`)
e checklist pré-marcado em grafias restantes (certificada,
atestada, resolvido, encerrada, cumprido, realizada,
executado, satisfeita, atendido) e as variantes da nota de
coordenação (inércia do revisor, decurso importando
anuência, falta de contestação, ausência de ressalvas ou de
objeção e quem não se manifestar valendo como aceite,
presunção de aprovado ao expirar o prazo, workflow
autoaprovando e inglês `approval by default`/`lapse of
time`), com as contraprovas negadas e de plano futuro
preservadas. Regressões sintéticas
versionadas
(`test_revisao_790_rodada_0950_recusadas_sem_sobrebloquear`):
27 cláusulas e 9 grafias recusadas, 21 frases legítimas
negadas ou de plano futuro aceitas. Sincronização em união
sem reversão sobre a main `45058358` (merge do PR #782) e
ressincronizações sobre as mains `873f1516` (merge do
PR #792, só frequência) e `536b2fe4` (merge do PR #784)
e `60a722b1` (merge do PR #786) e pós-#772 e pós-#785 que avançaram durante a
revisão: arquivos de todos preservados,
mestre só a nota da VTX-172, diário uma entrada `aguardando`,
frequência em união (416 registros, ids únicos), ROADMAP
fora do diff (status inalterado, paridade no gate qualidade).
Declaração de reuso: reaproveitados o mesmo contrato de
varredura normalizada por sentença, esta evidência e a
declaração de reuso acima, o mestre, o diário e o registro de
frequência em união; nenhuma skill, template ou script novo
foi necessário, e a lacuna procurada e não encontrada segue
sendo a trava administrativa com identidade distinta do
revisor. Parcial nomeada preservada (não concluída,
`aguardando`, etiqueta `precisa do Samuel`); pendência
inalterada, dono Samuel (A2 com VTX-250/VTX-227): ativar a
trava administrativa só junto com a identidade distinta do
revisor e, depois, evidência de recusa/aceite — nada
ativado. Sem A2 executado, custo, publicação, segredo, dado
real/pessoal ou mudança administrativa; só sintético.
