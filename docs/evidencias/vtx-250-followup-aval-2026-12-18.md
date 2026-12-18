# VTX-250 — follow-up de aval e sinônimos: parcial nomeada

Data: 18/12/2026 (rodada watchdog das 09:50, America/Sao_Paulo)

## Aceite conferido

Mestre na `main`
`536b2fe45430d357b45192bce397e6da0f90358a` (merge do
PR #784, pacote anterior da tarefa já mesclado como parcial
nomeada): VTX-250 "Proteção de branch e portões do GitHub
verificados", `em andamento`, entregável
`knowledge/processos/pontos-de-aprovacao.md`, dependente da
VTX-064. Nenhum PR aberto da tarefa ao despachar,
reconfirmado pela API antes de produzir e antes de
escrever, sem duplicar frente do ChatGPT na mesma tarefa e
sem tocar os PRs abertos em áreas disjuntas. Diário de
2026-12-18 com uma entrada da tarefa; ROADMAP fora do
diff, com paridade no gate de qualidade.

## Reverificação somente-leitura

Pela API do helper (`branch-protection`), sem nenhuma
alteração administrativa: `main` com `protected: true` na
HEAD acima; ruleset 29515867 `Proteção da main`,
`target: branch`, `source_type: Repository`,
`enforcement: active`, escopo `refs/heads/main`, sem
atores de bypass e `allow_auto_merge: false`; regras de
bloqueio de exclusão e de non-fast-forward, PR obrigatório
com métodos `merge`, `squash` e `rebase` e checks
`unittest`, `lint-python`, `qualidade` e `ci-required`
com política estrita. Lacunas inalteradas:
`required_approving_review_count: 0`,
`dismiss_stale_reviews_on_push: false`,
`require_code_owner_review: false`,
`require_last_push_approval: false` e
`required_review_thread_resolution: false`. O retrato
versionado segue idêntico ao ruleset vivo campo a campo.

## Variantes sondadas e fechadas no mesmo contrato

Sondagem só com frases sintéticas reproduziu variantes do
mesmo mecanismo escapando da varredura do contrato:

- contraste sem vírgula ("a saber", "no fundo", "vale
  ressaltar", "cumpre notar", "em última instância")
  depois de negação legitimava a afirmação positiva
  seguinte;
- conclusão dada como saída da fila de pendentes, como
  fora da lista de pendentes ou como não precisando mais
  de acompanhamento passava;
- trava dada como plenamente ativa ou em pleno
  funcionamento sem verbo, e barreira administrativa e
  mecanismo de revisão dados como ativos, passavam;
- revisão prévia, por pares, peer review e code review
  dados como obrigatórios, aprovação de terceiro dada
  como exigida, aval ou visto do revisor dado como
  obrigatório e revisão dada como inegociável ou
  incontornável passavam;
- merge dado como só com aval, como exigindo aval ou
  como mediante aprovação, nada dado como entrando na
  main sem aprovação e PR dado como só entrando com
  revisão passavam;
- estado oposto dado como fato passava: checks dados
  como meramente informativos, como não bloqueando o
  merge ou como podendo ser ignorados, push na main e
  commit direto dados como recusados, aprovações dadas
  como expirando a cada push, como perdendo a validade
  ou como invalidadas por push novo, conversa ou thread
  aberta no singular dada como bloqueando, discussões e
  comentários dados como precisando ser resolvidos, dono
  do código dado como tendo de dar o aval, revisão do
  dono e aprovação do dono do código dadas como
  obrigatórias, equipe e administradores dados como
  ignorando o ruleset, com exceção no ruleset ou fora
  dele, e GitHub dado como mesclando sozinho;
- valores administrativos "thousand", romano além de X
  ao lado do campo, número com sublinhado e aprovação
  mínima de duas sem qualificador, booleano "liberado",
  enforcement dado como observação, ruleset dado como
  apenas observando ou como não bloqueando nada,
  proteção dada como decorativa e protected dado como
  desligado passavam.

Correção no mesmo `tests/test_vtx250_protecao_main.py`:
coordenação que abre oração nova ampliada com o contraste
restante e padrões declarativos dos dois sentidos e
valores administrativos ampliados, sem sobrebloquear
meta-negação, prosa negada, configuração desejada nem
plano futuro. Regressões sintéticas novas no mesmo
arquivo: 66 frases contraditórias recusadas e 16
legítimas aceitas, além das anteriores, e esta evidência
entra na varredura do contrato. Documento de pontos de
aprovação atualizado; mestre e diário mantêm uma entrada
`em andamento`; frequência do produtor registrada em
união (404 registros, ids únicos; sincronizar em união
se outro PR mesclar antes). Contrato 9/9 local em árvore
simulada, `py_compile` válido, ruff indisponível
localmente, declarado, e suíte completa não executada
localmente — CI integral na HEAD exata a conferir na
revisão.

## Correção do revisor independente

Revisor corretor independente na mesma rodada, sobre a HEAD
do produtor, sincronizado em união sem reversão sobre a
`main` pós-#786 e ressincronizado sobre as mains pós-#772/#785/#790 (mestre só a linha da tarefa, diário uma
entrada, frequência em união, ROADMAP fora do diff,
`.gitleaksignore` em união): sondagem limitada de variantes
do mesmo mecanismo, só com sintético, reproduziu escapes e
fechou no mesmo contrato — conclusão dada como saída da
lista de pendências, como não constando mais no backlog,
como não requerendo mais atenção ou como dispensando
acompanhamento; trava dada como em aplicação e barreira de
revisão, portão de aprovação e bloqueio administrativo dados
como ativos; crivo, anuência e parecer do revisor e aval
prévio dados como obrigatórios, revisão prévia dada como
indispensável e code review dado como compulsório; merge
dado como só saindo com aval, como dependendo do aval ou
como exigindo o visto, nada dado como entrando na main sem o
aval e sem aval dado como não havendo merge; checks dados
como meramente decorativos, como não travando o merge, como
podendo ser pulados ou como facultativos mesmo exigidos;
commit direto dado como barrado e push e commit na main
dados como proibido e vedado; aprovação dada como expirando
com novo push e o inglês do descarte de aprovações; conversas
dadas como precisando ser resolvidas com é preciso e o
inglês da resolução obrigatória de conversas;
aprovação do code owner dada como exigida e proprietário
dado como tendo de aprovar; admins dado como podendo bypass
e ruleset dado como não se aplicando aos administradores;
GitHub dado como mesclando automaticamente, mesclagem
automática dada como ativa e main dada como não protegida.
Sem sobrebloquear prosa negada nem plano futuro: 39 frases
contraditórias novas recusadas e 14 legítimas novas
aceitas, contrato 9/9 local em árvore simulada,
`py_compile` válido, ruff indisponível local declarado,
lint no CI; o `lint-markdown` da primeira HEAD do
revisor apontou MD018 na evidência do produtor, corrigido
no mesmo PR. Frequência em união com o registro do revisor
(418 registros, ids únicos). Parcial nomeada preservada;
nenhuma configuração administrativa foi alterada pelo
revisor e a pendência A2 do Samuel segue inalterada.

Redespacho da revisão na mesma rodada, sobre a HEAD
sincronizada pós-#790, reverificado somente-leitura
(ruleset 29515867 ativo sem bypass,
allow_auto_merge=false, lacunas inalteradas): sondagem
sintética limitada reproduziu variantes restantes do mesmo
mecanismo e fechou no mesmo contrato (conclusão dada como
deixando de ser pendência ou como fora da fila, cláusula
solta dada como concluída, barreira dada como de pé, trava
dada como ativa sem qualificador, crivo, visto e sinal
verde dados como obrigatórios, merge dado como aguardando
aval, checks dados como desconsiderados, aprovações
antigas dadas como caindo a cada push, discussões abertas
dadas como impedindo, administradores dados como
contornando o ruleset, GitHub dado como fazendo merge
sozinho, peer review dado como obrigatório sem verbo e
aprovação da última versão dada como exigida), sem
sobrebloquear prosa negada nem plano futuro: 20 frases
contraditórias novas recusadas e 15 legítimas novas
aceitas, contrato 9/9 local em árvore simulada,
`py_compile` válido, ruff indisponível local declarado,
lint no CI. Frequência em união com o registro do revisor
corretor (421 registros, ids únicos). Parcial nomeada
preservada; nenhuma configuração administrativa foi
alterada e a pendência A2 do Samuel segue inalterada.

## Declaração de reuso

Skills consultadas: `github_official_change` (pacote
inteiro, parcial nomeada, produtor não revisa o próprio
PR), útil. Knowledge reaproveitada: documento de pontos
de aprovação e ROADMAP gerado, úteis. Scripts
reaproveitados: helper da API do conector
`custom.github-vtx` para leitura somente e contrato
existente em `tests/test_vtx250_protecao_main.py`,
ampliado no mesmo arquivo, úteis. Templates: nenhum
template novo foi necessário; o revisor reaproveitou a
skill `github_official_change`, o helper da API do conector
`custom.github-vtx`, o contrato existente e esta evidência,
úteis; a evidência segue o formato
das evidências anteriores da tarefa, reaproveitadas sem
duplicar. Lacuna procurada e não encontrada: mecanismo
reaproveitável fora do contrato existente para a
varredura de reivindicações — a ampliação ficou no mesmo
arquivo. Nenhum documento novo de processo foi criado.

## Limites e pendência nomeada

Nenhuma configuração administrativa, de proteção, de
ruleset ou de permissão foi alterada, e nenhum ensaio de
escrita na `main` foi feito. A VTX-250 segue parcial
nomeada, não concluída. Falta, com dono Samuel (A2, junto
com VTX-172 e VTX-227): ativar aprovação mínima de ao
menos uma revisão independente, descarte de aprovações
obsoletas, resolução de conversas e revisão de dono de
código somente junto com a identidade distinta do revisor
(VTX-227), sem a qual autor e dono são a mesma conta e a
trava bloquearia todo PR; depois, registrar a evidência
observável de recusa de push direto em teste controlado e
autorizado, não ensaiado nesta rodada. Sem custo,
publicação, segredo ou dado real. Produtor não mescla nem
revisa o próprio PR; branch congelada após abrir.
