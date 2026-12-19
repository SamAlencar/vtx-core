# VTX-250 — necessidade e inglês do mecanismo: parcial nomeada

Data: 19/12/2026 (produtor nos bastidores, watchdog das 13:20,
America/Sao_Paulo, regra da vaga do orquestrador de Samuel das
11:00 refinada às 11:08, 11:18 e 11:19). Pacote pronto para a
vaga, sem PR aberto pelo produtor. Sincronizado em união
sem reversão sobre a `main` `1df7fc50` pós-merge do #837
(VTX-300), que entrou durante a escrita; arquivos do #837
preservados como estão.

## Aceite conferido

Mestre na `main` `1d27274a8a23c988d7602ece1244577c5a2ffcc0`
(merge do PR #836): VTX-250 "Proteção de branch e portões do
GitHub verificados", `em andamento`, entregável
`knowledge/processos/pontos-de-aprovacao.md`. Fila reconfirmada
pela API antes de produzir: um único PR aberto, o #837 da
VTX-300 drenando, área disjunta desta tarefa e dos pacotes
prontos aguardando a vaga. Nenhuma das 36 pendentes do ROADMAP
fecha integral agora sem decisão ou evidência de Samuel, coleta
da VTX-076, validação comercial ou concepção aprovada; o passo
executável sem A2 foi fechar lacunas restantes do contrato que
impede o documento de afirmar portão que o GitHub não impõe.

## Reverificação somente-leitura

Pela API do helper (`branch-protection`), sem nenhuma
configuração administrativa alterada: `main` com
`protected: true` na HEAD acima; ruleset 29515867
`Proteção da main`, `target: branch`, `source_type: Repository`,
`enforcement: active`, escopo `refs/heads/main`, sem atores de
bypass e `allow_auto_merge: false`; regras de bloqueio de
exclusão e de non-fast-forward, PR obrigatório com métodos
`merge`, `squash` e `rebase` e checks `unittest`, `lint-python`,
`qualidade` e `ci-required` com política estrita. Lacunas
inalteradas: `required_approving_review_count: 0`,
`dismiss_stale_reviews_on_push: false`,
`require_code_owner_review: false`,
`require_last_push_approval: false` e
`required_review_thread_resolution: false`. O retrato
versionado segue idêntico ao ruleset vivo campo a campo.
Nenhuma configuração administrativa foi tocada neste pacote e a
recusa de push direto segue sem ensaio controlado autorizado.

## Variantes sondadas e fechadas no mesmo contrato

Sondagem só com frases sintéticas reproduziu 18 variantes do
mesmo mecanismo escapando da varredura do contrato:

- sinal verde dado como pré-requisito, ausência do ok do revisor dada
  como PR parado, aprovação de terceiro dada como
  indispensável, GitHub dado como só liberando o botão de merge
  depois da aprovação, merge dado como travado até alguém
  aprovar, aval prévio dado como condição sine qua non e trava
  de aprovação dada como já de pé passavam;
- necessidade dada como fato (preciso, precisa de, só podendo
  ser mesclado com, sem aprovação de outra pessoa dado como
  nada entrando) passava, inclusive com a vírgula separando a
  condição da consequência;
- o inglês do mecanismo (merge dado como exigindo revisão
  aprovadora, proteção dada como exigindo uma aprovação,
  aprovação dada como requerida, revisões dadas como
  requeridas, auto-merge dado como habilitado e push direto
  dado como rejeitado) passava.

Correção fail-closed no mesmo contrato em
`tests/test_vtx250_protecao_main.py`: padrões novos para as
formas acima e reunificação da vírgula antes da consequência,
sem sobrebloquear prosa negada nem plano futuro (regressão nova
com 18 recusadas e 8 controles). Documento, mestre só na nota
da VTX-250, diário de 2026-12-19 com uma entrada
`em andamento`, INDEX e frequência em união reconciliados;
ROADMAP fora do diff, status inalterado, paridade no gate
`qualidade`.

## Pendência nomeada

Parcial nomeada preservada, não concluída, dono Samuel: decisão
A2 para ativar aprovação mínima, descarte de aprovações
obsoletas, resolução de conversas e revisão de dono de código,
junto com a identidade distinta do revisor (VTX-227/VTX-172);
depois da ativação, evidência observável da recusa de push
direto em teste controlado e autorizado. Sem A2 executada,
custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa; só sintético e leitura de metadados.

## Declaração de reuso

- Reaproveitado: contrato e retrato da VTX-250 em
  `tests/test_vtx250_protecao_main.py` e
  `.github/rulesets/protecao-main.json`, documento
  `knowledge/processos/pontos-de-aprovacao.md` e evidências
  anteriores da tarefa, úteis para fechar as variantes no mesmo
  mecanismo sem criar validador paralelo.
- Consultado: helper `branch-protection` do conector GitHub VTX
  para a reverificação somente-leitura e o padrão de
  reconciliação de mestre, diário, INDEX e frequência dos
  pacotes anteriores.
- Lacuna: nenhum validador genérico de prosa contraditória
  reutilizável entre tarefas foi encontrado; cada contrato
  mantém os seus padrões. Ruff indisponível local declarado;
  lint fica no CI na HEAD exata da revisão independente.

## Sincronização da vaga (orquestrador, 2026-12-19 14:21)

Pacote aberto pela vaga do orquestrador após o merge do #838
(VTX-147 parcial nomeada, merge
`15daa4e1b67e35d08d88e8cbf526b798f32c39d3`, nova main), com a
fila reconfirmada zerada pela API. Sincronização em união sem
reversão sobre essa main: arquivos do #838 preservados,
diário, INDEX, mestre (só nota VTX-250) e frequência em união
sem duplicar (673 ids únicos), diff só nos 7 arquivos do
escopo e ROADMAP fora do diff (status inalterado). Abertura
não é revisão nem veredito.

## Correção do revisor corretor independente (PR #839, 19/12/2026)

Revisão independente sobre a HEAD despachada, com a fila e a
main reconfirmadas pela API e reverificação somente-leitura do
ruleset 29515867 sem nenhuma configuração administrativa
alterada: lacunas inalteradas, sem bypass e auto-merge
desligado, retrato idêntico ao vivo. Sondagem limitada só com
frases sintéticas achou 17 variantes restantes da mesma classe
escapando do contrato: necessidade e inglês dados como fato,
botão de merge dado como desabilitado até alguém aprovar ou só
habilitando com aval, ausência de aval dada como merge não
saindo, resolução de conversas dada como requerida em inglês,
push direto dado como bloqueado no singular e auto-merge dado
como ligado em outra grafia inglesa. Correção fail-closed no
mesmo contrato, sem sobrebloquear negação nem plano futuro
(regressão nova com 17 recusadas e 6 controles; suíte do
arquivo 9/9 local, validadores de backlog e INDEX ok, ruff
indisponível local declarado, lint no CI da HEAD final exata).
Documento, mestre só na nota da VTX-250, diário com uma
entrada `em andamento`, INDEX e frequência em união
reconciliados sem reversão; ROADMAP fora do diff, status
inalterado. Parcial nomeada preservada, não concluída:
pendência nomeada inalterada, dono Samuel, decisão A2 dos
portões junto com a identidade distinta do revisor
(VTX-227/VTX-172) e evidência posterior da recusa de push
direto em teste controlado autorizado. Sem A2 executada,
custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa; só sintético e leitura de metadados.

Declaração de reuso do revisor: reaproveitados o contrato e o
retrato da VTX-250, o documento de pontos de aprovação, esta
evidência e o padrão de reconciliação de mestre, diário, INDEX
e frequência; consultado o helper somente-leitura do conector
GitHub VTX. Lacuna: nenhum validador genérico de prosa
contraditória reutilizável entre tarefas; ruff local não
encontrado.
