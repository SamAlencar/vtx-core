# VTX-250 — endurecimento do contrato do retrato: parcial nomeada

Data: 17/12/2026 (rodada watchdog das 20:20, America/Sao_Paulo)

## Aceite conferido

Mestre e diário de 2026-12-17 na `main`
`a9cf3d6e503fe5bbc4196d30c83e5a3d8e6926ef` (merge do PR #710),
  sincronizado em união sobre a `main`
  `609272258e03527e8276b170e01890a0c172b117` (merge do PR #715):
VTX-250 "Proteção de branch e portões do GitHub verificados",
`em andamento`, entregável
`knowledge/processos/pontos-de-aprovacao.md`, decisão A2-2026-002
liberando só o trabalho de evidência do ruleset, sem concluir a
tarefa. O pacote de reverificação e reconciliação do retrato já foi
entregue e mesclado hoje (PR #639), com evidência em
`docs/evidencias/vtx-250-protecao-main-2026-12-17.md`. Abertos ao
fechar a produção, em áreas disjuntas e não tocados: #712 (VTX-058)
e #713 (VTX-066). ROADMAP gerado com 37 pendentes, listando
a VTX-250.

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
`require_last_push_approval: false`,
`required_review_thread_resolution: false` e
`required_reviewers: []`. O retrato versionado segue idêntico ao
ruleset vivo campo a campo.

## Lacuna real sondada e fechada no mesmo contrato

Sondagem só com mutações sintéticas do retrato reproduziu fail-open
do contrato anterior, que conferia presença e campos selecionados:

- regra `pull_request` duplicada era sobrescrita no dicionário por
  tipo e passava, mesmo declarando contagem diferente;
- regra extra inventando portão inexistente passava;
- chave desconhecida no topo, parâmetro desconhecido e parâmetros
  numa regra de bloqueio passavam;
- `require_extra_approval_for_unattributed_changes` invertido
  passava, porque o campo não tinha asserção;
- contagem de aprovações como booleano igualava 0 em Python e
  passava;
- afirmação contraditória de conclusão da tarefa ou de portão
  administrativo vigente no documento passava, porque a varredura era
  só de presença.

Correção no mesmo `tests/test_vtx250_protecao_main.py`: comparação do
retrato inteiro com igualdade recursiva estrita de tipo (booleano não
iguala inteiro, conjunto de chaves exato, ordem e tamanho de listas),
recusa explícita de regra duplicada, 18 mutações sintéticas recusadas
em regressão, varredura normalizada (NFKD, sem acento) de documento e
das duas evidências contra reivindicação que o estado vivo não
sustenta, sem sobrebloquear a prosa negada legítima, e unicidade
ancorada da entrada no mestre, no diário e no ROADMAP. O documento de
pontos de aprovação registra o endurecimento; mestre e diário mantêm
uma entrada `em andamento`; frequência do produtor registrada;
ROADMAP regenerado pelo gerador oficial em paridade, sem diff (37
pendentes; status, título e entregável inalterados). Ruff
indisponível localmente e suíte completa só no CI, declarado.

## Declaração de reuso

Reaproveitados sem duplicar: o documento de pontos de aprovação, o
retrato versionado do ruleset, a evidência de reverificação de hoje e
o contrato existente, ampliado no mesmo arquivo. Nenhum documento novo
de processo foi criado; a evidência nova registra só a sondagem e o
endurecimento.

## Limites e pendência nomeada

Nenhuma configuração administrativa, de proteção, de ruleset ou de
permissão foi alterada, e nenhum ensaio de escrita na `main` foi
feito. A VTX-250 segue parcial nomeada, não concluída. Falta, com dono
Samuel (A2, junto com VTX-172 e VTX-227): ativar aprovação mínima de
ao menos uma revisão independente, descarte de aprovações obsoletas,
resolução de conversas e revisão de dono de código somente junto com
a identidade distinta do revisor (VTX-227), sem a qual autor e dono
são a mesma conta e a trava bloquearia todo PR; depois, registrar a
evidência observável de recusa de push direto em teste controlado e
autorizado, não ensaiado nesta rodada. Sem custo, publicação, segredo
ou dado real. Produtor não mescla nem revisa o próprio PR.
