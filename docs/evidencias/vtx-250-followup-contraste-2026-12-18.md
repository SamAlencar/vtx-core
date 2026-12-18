# VTX-250 — follow-up de contraste e sinônimos: parcial nomeada

Data: 18/12/2026 (rodada watchdog das 08:35, America/Sao_Paulo)

## Aceite conferido

Mestre na `main`
`1a473a3a732c5f4d4a84f2e4be40d145e9131304` (merge do PR #775,
pacote anterior da tarefa já mesclado como parcial nomeada),
sincronizado em união sem reversão sobre a `main`
`967a5304` (merge do PR #781, que tocou só mestre, diário e
frequência compartilhados além do escopo próprio) durante a
produção:
VTX-250 "Proteção de branch e portões do GitHub verificados",
`em andamento`, entregável
`knowledge/processos/pontos-de-aprovacao.md`, dependente da
VTX-064. Nenhum PR aberto da tarefa ao despachar, reconfirmado
pela API antes de escrever, sem duplicar frente do ChatGPT na
mesma tarefa e sem tocar os PRs abertos em áreas disjuntas.
Diário de 2026-12-18 com uma entrada da tarefa; ROADMAP fora
do diff, com paridade no gate de qualidade.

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

- contraste conclusivo sem vírgula ("aliás", "inclusive",
  "afinal", "dito isso", "sendo assim", "diante disso", "em
  suma", "de qualquer forma") depois de negação legitimava a
  afirmação positiva seguinte, e meta-negação de negar ("é
  falso negar que", "não procede negar que") afirmava o
  portão sem ser reconhecida;
- conclusão dada com verbo "concluiu", como ficou ou marcada
  como concluída, como dada por concluída ou como não estando
  mais pendente passava, assim como identificador com bullet,
  por cento, e-comercial ou interrogação entre a sigla e o
  número;
- trava dada como implementada, implantada, configurada, no
  ar, rodando, em pleno funcionamento ou como tendo passado a
  funcionar passava;
- revisão dada como mandatória ou indispensável, merge dado
  como exigindo aprovação, como só acontecendo com ela, como
  proibido sem ela ou GitHub dado como só aceitando merge com
  aprovação passavam;
- valores administrativos "sessenta", "thirteen" e "twenty",
  valor romano ao lado do campo ou da aprovação mínima e
  booleano "y" passavam;
- estado oposto dado como fato passava: automerge dado como
  ativo, push direto dado como rejeitado ou vedado e como não
  passando, aprovações antigas dadas como invalidadas,
  resolução de conversas dada como obrigatória sem verbo,
  code owner no singular dado como precisando aprovar,
  aprovação dada como dispensada, administradores com carta
  branca, equipe com bypass e bypass dado como ligado.

Correção no mesmo `tests/test_vtx250_protecao_main.py`:
coordenação que abre oração nova ampliada com o contraste
conclusivo, dupla negação reconhecida também na meta-negação
de negar, separador do identificador ampliado e padrões
declarativos dos dois sentidos e valores administrativos
ampliados, sem sobrebloquear meta-negação com "ou que", prosa
negada, configuração desejada nem plano futuro. Regressões
sintéticas novas no mesmo arquivo: 53 frases contraditórias
recusadas e 12 legítimas aceitas, além das anteriores, e esta
evidência entra na varredura do contrato. Documento de pontos
de aprovação atualizado; mestre e diário mantêm uma entrada
`em andamento`; frequência do produtor registrada em união
(379 registros, ids únicos; sincronizar em união se outro PR
mesclar antes). Contrato 9/9 local em árvore simulada,
`py_compile` válido, ruff indisponível localmente, declarado,
e suíte completa não executada localmente — CI integral na
HEAD exata a conferir na revisão.

## Correção do revisor independente

Sondagem limitada de variantes do mesmo mecanismo, só com
frases sintéticas, reproduziu escapes da HEAD despachada e
fechou no mesmo contrato: contraste "na verdade"/"enfim"/
"por sinal"/"de resto" legitimando a afirmação seguinte,
conclusão dada como não estando mais em andamento, como
tendo deixado de estar em andamento ou como tendo se tornado
concluída, separador do identificador com seção, parágrafo,
seta ou aspas, trava dada como em operação, operando,
seguindo implementada ou permanecendo rodando, revisão dada
como exigência ou pré-condição, merge dado como necessitando
de aprovação, como apenas acontecendo com ela ou como só se
mesclando com ela, valores "duzentos"/"sixty" e romano além
de IV, booleano "s"/"positivo", push direto dado como vetado
ou como não permitido, aprovações anteriores dadas como
invalidadas, resolução de threads dada como obrigatória sem
verbo, proprietário do código dado como precisando aprovar,
administrador ou admin no singular com bypass, equipe
possuindo bypass e checks dados como dispensados, sem
sobrebloquear meta-negação, prosa negada, configuração
desejada nem plano futuro. Regressões sintéticas novas do
revisor: 33 frases contraditórias recusadas e 10 legítimas
aceitas, além das anteriores; contrato 9/9 local em árvore
simulada, `py_compile` válido, ruff indisponível localmente,
declarado. Sincronização em união sem reversão sobre a
`main` `50692bbe` (merge do PR #774, que tocou só mestre,
diário e frequência compartilhados além do escopo próprio):
mestre só a linha VTX-250, diário uma entrada `em andamento`,
frequência em união (384 registros, ids únicos), ROADMAP
fora do diff com paridade no gate de qualidade.
Reverificação somente-leitura do revisor pela API: `main`
protegida na HEAD acima, ruleset 29515867 ativo sem bypass,
`allow_auto_merge: false`, lacunas inalteradas; nenhuma
configuração administrativa alterada.

## Continuidade da revisão (rodada das 09:05)

Revisor corretor independente da rodada watchdog das 09:05
sobre a HEAD `e04aad45` (correção do revisor anterior já
empurrada, CI integral 22/22 verde nessa HEAD, nenhum
comentário ou review a reconciliar, branch atrás da `main`
`f74a9775`, merge do PR #778). Sondagem limitada de variantes
do mesmo mecanismo, só com frases sintéticas, reproduziu
escapes da HEAD despachada e fechou no mesmo contrato:
contraste "quer dizer"/"em última análise"/"basicamente"
legitimando a afirmação seguinte, separador do identificador
generalizado para qualquer pontuação ou símbolo (aspas
angulares, interrogação invertida, multiplicação, moeda,
marca de conferência) em vez de enumerar glifo a glifo,
conclusão dada como dada por concluída ou como não sendo
mais pendência, trava dada como já funcionando, como entrada
em funcionamento ou como pronta, revisão dada como um
requisito, merge dado como dependendo da aprovação, como
pressupondo aprovação, como só saindo com ela, como sujeito
a ela ou como não saindo sem ela, valores
"quatrocentos"/"quinhentos" e romano além de X, automerge
dado como no ar, GitHub dado como vedando push direto,
aprovações velhas dadas como descartadas, conversas e
threads dadas como tendo de estar resolvidas, owner do
código dado como precisando aprovar, equipe dada como
contornando a proteção ou isenta do ruleset, passe livre no
singular, enforcement dado como off, protected dado como no,
off ou 0 e checks, PR ou revisão dados como desnecessários,
sem sobrebloquear meta-negação, prosa negada, configuração
desejada nem plano futuro; meta-negação de negar com
cláusula interna negada deixou de sobrebloquear a prosa
legítima correspondente. CI vermelho da primeira HEAD desta
continuidade corrigido no mesmo PR: sinal de multiplicação
da frase sintética escapado para o lint (RUF001) e frequência
em união preservando as linhas originais da `main` sem
reformatar registros alheios (gitleaks do gate de
qualidade). Regressões sintéticas novas desta
continuidade: 42 frases contraditórias recusadas e 12
legítimas aceitas, além das anteriores; contrato 9/9 local
em árvore simulada, `py_compile` válido, ruff indisponível
localmente, declarado. Sincronização em união sem reversão
sobre a `main` `f74a9775` (merge do PR #778, que tocou só
mestre, diário e frequência compartilhados além do escopo
próprio): mestre só a linha VTX-250, diário uma entrada
`em andamento`, frequência em união (393 registros, ids
únicos), arquivos do PR #779 preservados, ROADMAP fora do
diff com paridade no gate de qualidade. Reverificação
somente-leitura pela API: `main` protegida na HEAD acima,
ruleset 29515867 ativo sem bypass, `allow_auto_merge:
false`, lacunas inalteradas; nenhuma configuração
administrativa alterada.

Redespacho da revisão independente na rodada das 09:50
(revisor anterior interrompido por timeout após empurrar a
correção, sem veredito final nem merge), sobre a HEAD
`c848cce5` com CI `qualidade`/`ci-required` vermelhos pelo
gitleaks cross-branch e um comentário do revisor dedicado do
ChatGPT pedindo sincronização, reconciliado sem duplicar.
Sondagem limitada de variantes do mesmo mecanismo, só com
frases sintéticas, reproduziu escapes da HEAD despachada e
fechou no mesmo contrato: revisão ou aprovação dada como
obrigatória sem qualificador, checks ou PR dados como não
exigidos, aprovações obsoletas dadas como apagadas e o
inglês do mecanismo, trava dada como entrada em efeito, já
surtindo efeito ou em pleno vigor, conclusão dada como não
constando mais como pendente ou fora do backlog, merge sem
aval ou só depois da aprovação, conversas ou threads
abertas dadas como bloqueando, dono do código dado como
quem aprova, push direto dado como não aceito e dupla
negação com "não é mentira que", sem sobrebloquear
meta-negação, prosa negada, configuração desejada nem plano
futuro; 21 frases contraditórias novas recusadas e 10
legítimas novas aceitas, contrato 9/9 local, `py_compile`
válido, ruff indisponível localmente, declarado.
Sincronização em união sem reversão sobre a `main` pós-#792
(que trouxe o `.gitleaksignore` do #773): mestre só a linha
VTX-250, diário uma entrada `em andamento`, frequência em
união (403 registros, ids únicos), ROADMAP fora do diff com
paridade no gate de qualidade. Reverificação somente-leitura
pela API: `main` protegida, ruleset 29515867 ativo sem
bypass, `allow_auto_merge: false`, lacunas inalteradas;
nenhuma configuração administrativa alterada.

## Declaração de reuso

Skills consultadas: `github_official_change` (pacote inteiro,
parcial nomeada, produtor não revisa o próprio PR), útil.
Knowledge reaproveitada: documento de pontos de aprovação e
ROADMAP gerado, úteis. Scripts reaproveitados: helper da API
do conector `custom.github-vtx` para leitura somente e
contrato existente em `tests/test_vtx250_protecao_main.py`,
ampliado no mesmo arquivo, úteis. Templates: nenhum template
novo foi necessário; a evidência segue o formato das
evidências anteriores da tarefa, reaproveitadas sem duplicar.
Lacuna procurada e não encontrada: mecanismo reaproveitável
fora do contrato existente para a varredura de reivindicações
— a ampliação ficou no mesmo arquivo. Nenhum documento novo
de processo foi criado.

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
nem revisa o próprio PR; branch congelada após abrir.
