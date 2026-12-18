# VTX-250 — variantes do contrato de proteção: parcial nomeada

Data: 18/12/2026 (rodada watchdog das 01:20, America/Sao_Paulo)

## Aceite conferido

Mestre na `main` `0808ffa4f138fdefac895e837a7d31ef9eae7f63`,
sincronizado em união sobre a `main` `5497da97` durante a
produção (arquivos do escopo idênticos; mestre, diário e
frequência em união sem reversão):
VTX-250 "Proteção de branch e portões do GitHub verificados",
`em andamento`, entregável
`knowledge/processos/pontos-de-aprovacao.md`, dependente da VTX-064.
Diário de 2026-12-18 ainda sem entrada da tarefa ao despachar;
ROADMAP gerado com 37 pendentes, listando a VTX-250. Nenhum PR
aberto da tarefa ao despachar; abertos em áreas disjuntas e não
tocados: #751 a #757.

## Reverificação somente-leitura

Pela API do helper (`branch-protection`), sem nenhuma alteração
administrativa: `main` com `protected: true` na HEAD acima; ruleset
29515867 `Proteção da main`, `target: branch`, `source_type:
Repository`, `enforcement: active`, escopo `refs/heads/main`,
`bypass_actors: []`, `allow_auto_merge: false`; regras de bloqueio de
exclusão e de non-fast-forward, PR obrigatório com métodos `merge`,
`squash` e `rebase` e checks `unittest`, `lint-python`, `qualidade` e
`ci-required` com política estrita. Lacunas inalteradas:
`required_approving_review_count: 0`,
`dismiss_stale_reviews_on_push: false`,
`require_code_owner_review: false`,
`require_last_push_approval: false` e
`required_review_thread_resolution: false`. O retrato versionado
segue idêntico ao ruleset vivo campo a campo.

## Variantes sondadas e fechadas no mesmo contrato

Sondagem só com frases e mutações sintéticas reproduziu variantes do
mesmo mecanismo escapando da varredura e da leitura do retrato:

- negação ampla na mesma oração legitimava afirmação seguinte depois
  de dois-pontos ou de contraste, e a dupla negação afirmava o
  portão sem ser reconhecida;
- sinônimos declarativos de portão vigente e do estado oposto
  passavam: merge condicionado à aprovação como fato do GitHub,
  push direto dado como bloqueado ou como permitido, descarte de
  aprovação obsoleta e resolução de conversas dados como fato,
  auto-merge dado como ligado, contorno do ruleset dado como
  liberado e ruleset dado como desativado ou em avaliação;
- valores administrativos por extenso, com zero à esquerda, com
  sinal ou em palavra de ligado passavam ao lado do campo;
- travessão, espaço ou sublinhado no identificador, ênfase, link e
  branco invisível escondiam a reivindicação da normalização;
- chave duplicada no JSON do retrato era resolvida em silêncio pelo
  último valor, e constante não finita era aceita pela leitura comum.

Correção no mesmo `tests/test_vtx250_protecao_main.py`: orações
separadas também por dois-pontos e contraste (valor administrativo
depois de dois-pontos segue junto do campo), negação aceita só
ligada à afirmação, dupla negação reconhecida, normalização de
homóglifos, travessões, marcação e brancos invisíveis, padrões
declarativos dos dois sentidos sem sobrebloquear a configuração
desejada em infinitivo nem a prosa negada, e leitura do retrato com
JSON estrito que recusa chave duplicada e constante não finita.
Diário conferido passa a ser o de 2026-12-18 e a unicidade no mestre
e no diário aceita grafia com aspas ou comentário sem contar duas
vezes. O documento de pontos de aprovação registra as variantes;
mestre e diário mantêm uma entrada `em andamento`; frequência do
produtor registrada; ROADMAP fora do diff, com paridade no gate de
qualidade. Ruff indisponível localmente, declarado; suíte do
contrato executada localmente em árvore simulada e CI integral na
HEAD exata a conferir na revisão.

## Declaração de reuso

Reaproveitados sem duplicar: o documento de pontos de aprovação, o
retrato versionado do ruleset, as evidências de reverificação e de
endurecimento de 17/12/2026 e o contrato existente, ampliado no
mesmo arquivo. Nenhum documento novo de processo foi criado; a
evidência nova registra só a sondagem e as variantes.

## Limites e pendência nomeada

Nenhuma configuração administrativa, de proteção, de ruleset ou de
permissão foi alterada, e nenhum ensaio de escrita na `main` foi
feito. A VTX-250 segue parcial nomeada, não concluída. Falta, com
dono Samuel (A2, junto com VTX-172 e VTX-227): ativar aprovação
mínima de ao menos uma revisão independente, descarte de aprovações
obsoletas, resolução de conversas e revisão de dono de código
somente junto com a identidade distinta do revisor (VTX-227), sem a
qual autor e dono são a mesma conta e a trava bloquearia todo PR;
depois, registrar a evidência observável de recusa de push direto
em teste controlado e autorizado, não ensaiado nesta rodada. Sem
custo, publicação, segredo ou dado real. Produtor não mescla nem
revisa o próprio PR.

## Correção do revisor corretor independente

Na revisão do PR desta parcial, o `unittest` estava vermelho por
registro de frequência do produtor com descrição de lacuna acima do
teto do validador (254 caracteres, limite de 240): descrição
encurtada sem mudar o sentido e registro do revisor acrescentado,
com a coleta validando sem inválidos. Sondagem adicional só com
sintético reproduziu variantes do mesmo mecanismo fora da HEAD do
produtor — valor administrativo entre aspas, binário ou depois de
"está", "encontra-se" ou "é igual a", conclusão dada como feita ou
depois de dois-pontos, push direto dado como impossível, bypass de
administradores, ruleset dado como em modo de avaliação e expoente que vira
infinito na leitura do retrato — fechadas no mesmo contrato sem
sobre-bloquear a prosa negada (contrato 9/9 local em árvore
simulada; ruff indisponível local, declarado). Nenhuma configuração
administrativa foi alterada nesta correção; a pendência nomeada e o
dono Samuel seguem os mesmos.

## Continuidade da revisão (rodada das 02:35)

Sincronização em união sem reversão sobre a `main` atual (merges
dos PRs #765, #758, #759, #760, #753 e #751; mestre, diário e frequência
em união, registros com ids únicos) e reverificação somente-leitura
pela API: `main` protegida, ruleset 29515867 ativo sem bypass,
`allow_auto_merge: false` e as mesmas lacunas de revisão; nenhuma
configuração administrativa foi alterada. Sondagem adicional só com
sintético reproduziu variantes do mesmo mecanismo fora da HEAD
anterior — status dado como concluído, conclusão invertida, valor
administrativo depois de "vale", "fixado em" ou "definido como",
merge automático dado como liberado, administrador no singular
podendo ignorar a proteção, bypass para administradores, ruleset
em modo evaluate, negação antes de travessão, barra ou parêntese
legitimando a afirmação seguinte, identificador com ponto ou barra
e merge dado como bloqueado sem aprovação — fechadas no mesmo
contrato sem sobre-bloquear a prosa negada nem a configuração
desejada. O lote de frases contraditórias acrescentado pelo
produtor não tinha asserção no teste; passa a ser conferido
inteiro, o que expôs dois-pontos de rótulo separando campo e valor,
também corrigido (contrato 9/9 local em árvore simulada; ruff
indisponível local, declarado). A pendência nomeada e o dono Samuel
seguem os mesmos: parcial nomeada, sem A2 executada, custo,
publicação, segredo ou dado real.

## Correção do bloqueio P1 do revisor 2 (rodada das 03:35)

O revisor 2 do ChatGPT registrou bloqueio na HEAD `f14be817`:
negação de uma afirmação independente suprimia reivindicação
positiva posterior na mesma oração, porque qualquer negação no
prefixo legitimava o achado. Reproduzido só com sintético e
corrigido no mesmo contrato: a negação só legitima quando ligada
à afirmação-alvo — coordenação que abre oração nova ("e",
"enquanto", "ao passo que" e afins), "que" de outra afirmação
("não há dúvida de que ...", "não é segredo que ...") e predicado
completo interveniente não alcançam a reivindicação seguinte.
Mantida a prosa negada legítima: lista sob meta-negação com
"que ... e que ...", coordenação com "nem" e negação da
subordinada como verdade/fato. Quatorze variantes sintéticas
novas recusadas e quatro frases legítimas novas aceitas, sem
sobre-bloquear documento nem evidências (contrato 9/9 local em
árvore simulada; ruff indisponível local, declarado).
Reverificação somente-leitura pela API sobre a `main` atual:
protegida, ruleset 29515867 ativo sem bypass,
`allow_auto_merge: false` e as mesmas lacunas de revisão.
Nenhuma configuração administrativa foi alterada; parcial
nomeada preservada, pendência A2 do Samuel inalterada, sem
custo, publicação, segredo ou dado real.
