# VTX-250 — proteção de branch e portões do GitHub: parcial nomeada

Data: 17/12/2026

## Aceite conferido

Mestre na `main` `8c412e63`: VTX-250 `em andamento`, entregável
`knowledge/processos/pontos-de-aprovacao.md`, dependente da VTX-064,
com a decisão A2-2026-002. O plano `docs/planos/2026-12-13-vtx-250.md`
mantém abertos aplicar a proteção completa (PR, `ci-required`, uma
aprovação independente, conversas resolvidas e bloqueio de
force-push/exclusão) e testar pela API que push direto é recusado.
Nenhum PR aberto duplicava a tarefa: só o #637 (VTX-172) estava
aberto, em área disjunta, e a evidência dele registrou a divergência
entre `.github/rulesets/protecao-main.json` e o ruleset vivo, deixada
para esta tarefa.

## Verificação somente-leitura

Consultas pela API (helper `branch-protection`, estendido nesta rodada
para retornar também `target`, `source_type`, `bypass_actors`
minimizados a tipo/modo e `allow_auto_merge`), sem nenhuma alteração
administrativa:

- `GET /repos/SamAlencar/vtx-core/branches/main`: `protected: true`,
  HEAD `8c412e63d91c69b3d8138b27a37a40b06a828b67`.
- `GET /repos/SamAlencar/vtx-core/rulesets/29515867`: `Proteção da
  main`, `target: branch`, `source_type: Repository`,
  `enforcement: active`, escopo `refs/heads/main`,
  `bypass_actors: []`.
- Regras: bloqueio de exclusão, bloqueio de non-fast-forward, PR
  obrigatório com `allowed_merge_methods: [merge, squash, rebase]` e
  checks obrigatórios `unittest`, `lint-python`, `qualidade` e
  `ci-required` (integração 15368) com
  `strict_required_status_checks_policy: true` e
  `do_not_enforce_on_create: false`.
- Repositório: `allow_auto_merge: false`.
- Lacunas reverificadas e não maquiadas:
  `required_approving_review_count: 0`,
  `dismiss_stale_reviews_on_push: false`,
  `require_code_owner_review: false`,
  `require_last_push_approval: false`,
  `required_review_thread_resolution: false` e
  `required_reviewers: []`. Revisão independente segue regra de
  processo (produtor não mescla nem revisa o próprio PR, veredito na
  HEAD exata), ainda não trava administrativa.

## Entregue nesta rodada

- `.github/rulesets/protecao-main.json` reconciliado campo a campo
  com o ruleset vivo. Divergências corrigidas no retrato: nome
  `protecao-main` para `Proteção da main`; escopo `~DEFAULT_BRANCH`
  para `refs/heads/main`; `allowed_merge_methods` de só `squash` para
  `merge, squash, rebase`; `strict_required_status_checks_policy` de
  `false` para `true`; e os campos vivos que faltavam
  (`required_reviewers`, `require_extra_approval_for_unattributed_changes`
  e `do_not_enforce_on_create`). O arquivo é retrato conferido, não
  configuração-alvo nem mecanismo de aplicação.
- `knowledge/processos/pontos-de-aprovacao.md` com a seção de estado
  observado em 17/12/2026, as lacunas e o caminho de fechamento.
- `docs/planos/2026-12-13-vtx-250.md` com a reconciliação desta data;
  os dois itens abertos do plano seguem abertos.
- Contrato `tests/test_vtx250_protecao_main.py` fixando retrato,
  e `tests/test_pre_push_main.py` alinhado ao escopo vivo
  `refs/heads/main` (a primeira HEAD ficou vermelha só nessa
  asserção antiga, corrigida pelo produtor),
  lacunas e a não reivindicação de conclusão: se a configuração
  administrativa mudar, o teste falha até a reconciliação acompanhar.
- Mestre e diário de 2026-12-17 com uma entrada `em andamento`,
  registro de frequência do produtor e ROADMAP regenerado pelo
  gerador oficial em paridade byte a byte, sem diff (35 pendentes;
  status, título e entregável inalterados).

## Declaração de reuso

Reaproveitados sem duplicar: o documento de pontos de aprovação da
VTX-064 e seu contrato, o plano da VTX-250, o retrato versionado do
ruleset e a evidência de reconciliação da VTX-010. Nenhum documento
novo de processo foi criado; a evidência nova registra só a
reverificação e a reconciliação do retrato.

## Limites e pendência nomeada

Nenhuma configuração administrativa, de proteção, de ruleset ou de
permissão foi alterada. A VTX-250 segue parcial nomeada, não
concluída. Falta, com dono Samuel (A2, junto com VTX-172 e VTX-227):
ativar aprovação mínima de ao menos uma revisão independente,
descarte de aprovações obsoletas, resolução de conversas e revisão
de dono de código somente junto com a identidade distinta do revisor
(VTX-227), sem a qual autor e dono são a mesma conta e a trava
bloquearia todo PR; depois, registrar a evidência observável de
recusa de push direto em teste controlado e autorizado, não ensaiado
nesta rodada. Sem custo, publicação, segredo ou dado real. Produtor
não mescla nem revisa o próprio PR.
