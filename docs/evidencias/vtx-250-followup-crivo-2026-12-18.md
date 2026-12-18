# VTX-250 — follow-up de crivo e sinônimos: parcial nomeada

Data: 18/12/2026 (rodada watchdog das 12:05, America/Sao_Paulo)

## Aceite conferido

Mestre na `main`
`57c767d69037b43953cd369a0a86d49d6e46835f` (merge do
PR #795, pacote anterior da tarefa já mesclado como parcial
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

- contraste sem vírgula ("em bom português", "diga-se de
  passagem" e afins) depois de negação legitimava a
  afirmação positiva seguinte;
- conclusão dada como constando ou aparecendo como
  concluída, como dada por encerrada, como baixa ou
  riscada do backlog ou como fora da pauta de pendências
  passava;
- trava dada como em plena vigência, crivo administrativo,
  filtro e peneira de revisão, trava e mecanismo dados
  como ativos, exigência de aval dada como ativa, e trava
  dada como barrando ou impedindo merge sem aprovação
  passavam;
- aval e visto de terceiro, aprovação externa, revisão
  cruzada, anuência e parecer prévios dados como
  obrigatórios, revisão prévia dada como pré-condição do
  merge e sem revisão prévia dado como não havendo merge
  passavam;
- merge dado como requerendo anuência ou demandando
  parecer, nenhum PR dado como entrando ou mesclando sem
  aval ou aprovação, PR sem aval dado como não entrando e
  main dada como só aceitando PR aprovado passavam;
- estado oposto dado como fato passava: checks dados como
  meramente ilustrativos ou como podendo ser atropelados,
  ci-required, unittest e checks verdes dados como
  opcionais, commit direto dado como recusado, push na
  main dado como não aceito ou não entrando e ninguém dado
  como empurrando direto, aprovações dadas como anuladas,
  caducando, derrubadas, resetadas ou perdendo efeito a
  cada push ou commit, conversas dadas como obrigatórias
  de resolver e o inglês das threads, aprovação e revisão
  do proprietário dadas como exigidas, code owner dado
  como tendo de aprovar e o inglês do code owner
  mandatório, bypass dado como existente para a equipe e
  administradores e equipe dados como furando ou escapando
  do ruleset, GitHub dado como integrando sozinho e merge
  dado como automático;
- valores administrativos "million" e aprovação mínima de
  mil sem qualificador, booleano dado como aberto, ruleset
  dado como em modo somente leitura e proteção dada como
  apenas simbólica passavam.

Correção no mesmo `tests/test_vtx250_protecao_main.py`:
coordenação que abre oração nova ampliada com o contraste
restante e padrões declarativos dos dois sentidos e
valores administrativos ampliados, sem sobrebloquear
meta-negação, prosa negada, configuração desejada nem
plano futuro. Regressões sintéticas novas no mesmo
arquivo: 68 frases contraditórias recusadas e 20
legítimas aceitas, além das anteriores, e esta evidência
entra na varredura do contrato. Documento de pontos de
aprovação atualizado; mestre e diário mantêm uma entrada
`em andamento`; frequência do produtor registrada em
união (422 registros, ids únicos; sincronizar em união
se outro PR mesclar antes). Contrato 9/9 local em árvore
simulada, `py_compile` válido, ruff indisponível
localmente, declarado, e suíte completa não executada
localmente — CI integral na HEAD exata a conferir na
revisão.

Correção do revisor corretor independente na mesma
rodada: sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu escapes da HEAD despachada e
fechou no mesmo contrato — contraste sem vírgula dado como
legitimando a afirmação seguinte, conclusão dada como tida
como concluída, como não constando mais entre as
pendências, como dispensada de acompanhamento ou como fora
do radar de pendências, crivo, filtro e peneira de revisão
dados como ativos ou em vigor, consentimento prévio dado
como obrigatório, parecer favorável e visto do revisor
dados como condição do merge, exigência de visto dada como
ativa, sem consentimento dado como não havendo merge, main
dada como só recebendo PR com aval, checks dados como
decorativos ou como não travando nada, commit direto dado
como barrado, ninguém dado como subindo código direto,
commit novo dado como apagando as aprovações, inglês do
owner approval mandatório, GitHub dado como mesclando por
conta própria, ruleset dado como só observador ou como não
impondo nada, proteção dada como só de fachada e valores
dozen, approval count e required approvals — sem
sobreblquear prosa negada nem plano futuro (33 frases
contraditórias novas recusadas, 18 legítimas novas
aceitas). Esta evidência passa a entrar também na
varredura de reivindicações do contrato, como já
declarado acima, com a frase do produtor ajustada para a
forma dada como. Frequência do revisor registrada em
união (423 registros, ids únicos). Declaração de reuso do
revisor: skill `github_official_change`, documento de
pontos de aprovação, evidências anteriores da tarefa,
contrato existente ampliado no mesmo arquivo e helper da
API do conector `custom.github-vtx`, todos úteis; nenhum
template novo; lacuna procurada e não encontrada:
mecanismo reaproveitável fora do contrato existente para a
varredura. Contrato local em árvore simulada e
`py_compile` conferidos na revisão, ruff indisponível
localmente, declarado; CI integral na HEAD final exata a
conferir antes do veredito e do merge.

Redespacho da revisão na rodada das 12:35 sobre a HEAD
`2ca86d353233fb27562da0a0acb0868a30e46cf3` (correção do
revisor anterior, sem comentário nem review a duplicar),
com CI vermelho no `unittest` e conflito com a `main`
que avançou até o merge do PR #799: o vermelho era o
registro de frequência do produtor com resultado inválido
para o esquema, corrigido no mesmo PR, e a sincronização
foi em união sem reversão (arquivos do merge preservados,
mestre só a nota da VTX-250, diário uma entrada
`em andamento`). Sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes da HEAD
despachada e fechou no mesmo contrato: crivo de aprovação
dado como valendo, anuência prévia dada como condição do
merge, main dada como só recebendo código aprovado,
checks dados como só enfeite e checks verdes dados como
facultativos, aprovação antiga dada como sumindo a cada
commit, conversas dadas como tendo de estar fechadas,
owner dado como tendo de dar o ok, GitHub dado como
fazendo merge automático, ruleset dado como só observação
e o inglês read-only e only symbolic, required approvals
com valor em inglês, PR dado como só entrando com visto
do revisor e sem visto dado como não entrando, trava de
aprovação dada como de pé e conclusão dada como saída do
radar de pendências — sem sobrebloquear prosa negada nem
plano futuro (18 frases contraditórias novas recusadas,
18 legítimas novas aceitas). Frequência em união com o
registro deste revisor (434 registros, ids únicos).
Declaração de reuso deste revisor: skill
`github_official_change`, documento de pontos de
aprovação, evidências anteriores da tarefa, contrato
existente ampliado no mesmo arquivo e helper da API do
conector `custom.github-vtx`, todos úteis; nenhum template
novo; lacuna procurada e não encontrada: mecanismo
reaproveitável fora do contrato existente para a
varredura. Contrato local em árvore simulada e
`py_compile` conferidos na revisão, ruff indisponível
localmente, declarado; CI integral na HEAD final exata a
conferir antes do veredito e do merge.

Redespacho da revisão na rodada das 13:50 sobre a HEAD
`236a1b69b8ad044fa6b7f391bea5366a95aee931` (revisores anteriores
interrompidos por timeout, sem comentário nem review a duplicar;
etiqueta `precisa do Samuel` mantida), já sincronizada em união
sem reversão sobre a main
`26c864ac4e06f547fd979dd8e13a3c9a73f64303` pós-#802 e
reverificado somente-leitura (ruleset 29515867 ativo sem bypass,
`allow_auto_merge: false`, lacunas inalteradas). O CI nessa HEAD
tinha 20 checks verdes e `qualidade`/`ci-required` vermelhos
pelo gitleaks, que varre todas as refs; o vermelho não veio do
diff deste PR, cujas HEADs anteriores tinham `qualidade` verde.
Sondagem limitada de variantes do mesmo mecanismo, só com
sintético (40 casos), reproduziu escapes da HEAD despachada e
fechou no mesmo contrato: crivo de revisão e filtro de aprovação
dados como de pé, crivo administrativo dado como valendo, sem
anuência prévia ou parecer favorável dado como não havendo
merge, merge dado como só saindo com anuência ou parecer, PR
dado como só entrando com anuência e sem parecer dado como não
entrando, main dada como só recebendo código com aval, checks
verdes dados como só enfeite, threads dadas como tendo de estar
fechadas, dono do código dado como tendo de dar o ok, required
approvals e approval count com valor em inglês depois de dois-
pontos, exigência de anuência dada como ativa e consentimento
prévio dado como condição do merge — sem sobrebloquear prosa
negada nem plano futuro (17 frases contraditórias novas
recusadas, 13 legítimas novas aceitas). Frequência em união com
o registro deste revisor (435 registros, ids únicos), mestre só
a nota da VTX-250, diário uma entrada `em andamento`, ROADMAP
fora do diff com paridade no gate qualidade. Declaração de reuso
deste revisor: skill `github_official_change`, documento de
pontos de aprovação, evidências anteriores da tarefa, contrato
existente ampliado no mesmo arquivo e helper da API do conector
`custom.github-vtx`, todos úteis; nenhum template novo; lacuna
procurada e não encontrada: mecanismo reaproveitável fora do
contrato existente para a varredura. Contrato 9/9 local em
árvore simulada e `py_compile` conferidos na revisão, ruff
indisponível localmente, declarado; CI integral na HEAD final
exata a conferir antes do veredito e do merge.


Drenagem pós-gitleaks na rodada das 14:20 sobre a HEAD
`de8c38bfddf2978fc3f6b47a32b42934e5f4cfd1` (sem comentário nem
review a duplicar; etiqueta `precisa do Samuel` mantida),
sincronizada em união sem reversão sobre a main pós-#805, que
trouxe os dois fingerprints exatos dos falsos positivos
cross-branch no `.gitleaksignore`; a branch não tinha
fingerprint obsoleto próprio e os da main foram preservados
sem afrouxar regra. Reverificado somente-leitura (ruleset
29515867 ativo sem bypass, `allow_auto_merge: false`, lacunas
inalteradas). Sondagem limitada de variantes do mesmo
mecanismo, só com sintético (40 casos), reproduziu escapes da
HEAD despachada e fechou no mesmo contrato: sem visto prévio
dado como não havendo merge, nenhum PR dado como entrando sem
parecer favorável, ci-required e unittest dados como só
enfeite, sem revisão prévia dado como o PR não entrando,
merge dado como dependendo de parecer favorável, checks
verdes dados como não bloqueando e descarte de aprovações
obsoletas dado como ativo — sem sobrebloquear prosa negada
nem plano futuro (11 frases contraditórias novas recusadas, 8
legítimas novas aceitas). Frequência em união com o registro
deste revisor, mestre só a nota da VTX-250, diário uma entrada
`em andamento`, ROADMAP fora do diff com paridade no gate
qualidade. Declaração de reuso deste revisor: skill
`github_official_change`, documento de pontos de aprovação,
evidências anteriores da tarefa, contrato existente ampliado
no mesmo arquivo e helper da API do conector
`custom.github-vtx`, todos úteis; nenhum template novo;
lacuna procurada e não encontrada: mecanismo reaproveitável
fora do contrato existente para a varredura. `py_compile`
conferido na revisão, ruff indisponível localmente, declarado;
CI integral na HEAD final exata a conferir antes do veredito
e do merge.

## Declaração de reuso

Skills consultadas: `github_official_change` (pacote
inteiro, parcial nomeada, produtor não revisa o próprio
PR), útil. Knowledge reaproveitada: documento de pontos
de aprovação e ROADMAP gerado, úteis. Scripts
reaproveitados: helper da API do conector
`custom.github-vtx` para leitura somente e contrato
existente em `tests/test_vtx250_protecao_main.py`,
ampliado no mesmo arquivo, úteis. Templates: nenhum
template novo foi necessário; a evidência segue o formato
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
