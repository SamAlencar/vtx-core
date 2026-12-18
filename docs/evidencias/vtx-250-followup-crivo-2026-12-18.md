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
  filtro e peneira de revisão, trava e mecanismo de
  aprovação e exigência de aval dados como ativos, e trava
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
