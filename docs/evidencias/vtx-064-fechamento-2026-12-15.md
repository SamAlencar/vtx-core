# VTX-064 — fechamento: pontos de aprovação do Samuel

Data: 15/12/2026

## Aceite

Pontos de aprovação do Samuel documentados e verificáveis — branch
protegida, revisões e release — em
`knowledge/processos/pontos-de-aprovacao.md`, com o estado administrativo
real observado, sem afirmar portão que a configuração não impõe.

## Evidência

- O documento foi reconciliado com o estado real no PR #495 (merge
  `73c8e6db`), aprovado como parcial nomeada: faltava só o fechamento
  formal (mestre/diário e ROADMAP pelo gerador oficial), com as lacunas
  administrativas e o teste de recusa de push direto na VTX-250.
- Reverificação somente-leitura pela API em 15/12/2026, sobre a `main`
  `eb845f8b`: `GET /repos/SamAlencar/vtx-core/branches/main` retorna
  `protected: true`; `GET /repos/SamAlencar/vtx-core/rulesets/29515867`
  retorna o ruleset `Proteção da main`, `enforcement: active`, aplicado a
  `refs/heads/main`, com bloqueio de exclusão, bloqueio de
  non-fast-forward, PR obrigatório e checks obrigatórios `unittest`,
  `lint-python`, `qualidade` e `ci-required`
  (`strict_required_status_checks_policy: true`).
- Lacunas reverificadas no mesmo ruleset, nomeadas no documento e não
  maquiadas: `required_approving_review_count: 0`,
  `dismiss_stale_reviews_on_push: false`,
  `required_review_thread_resolution: false` e
  `require_code_owner_review: false`. Ou seja: a revisão independente é
  regra de processo (produtor não mescla o próprio PR, veredito na HEAD
  exata), ainda não exigência administrativa do ruleset.
- Marcos documentados com condição verificável e autoridade: abrir PR,
  integrar na `main`, preparar release, publicar em produção (A2
  individual do Samuel; silêncio não aprova) e encerrar release. Merge na
  `main` não é release nem autorização para produção.
- Contrato protegido por `tests/test_pontos_aprovacao.py`: seções na
  ordem, checks obrigatórios nomeados, lacunas administrativas nomeadas,
  fronteira merge/produção e encaminhamento das lacunas à VTX-250.

## Limites

Nenhuma alteração administrativa, de permissão ou de ruleset foi feita ou
autorizada por este fechamento. As lacunas de revisão no ruleset e o
teste controlado de recusa de push direto seguem na VTX-250
(`em andamento`, dependente desta tarefa), sem A2 executado aqui. Sem
custo, conta nova, segredo, dado pessoal ou publicação.
