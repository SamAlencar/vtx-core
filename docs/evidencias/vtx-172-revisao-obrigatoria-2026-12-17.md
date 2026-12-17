# VTX-172 — Revisão obrigatória antes do merge: parcial nomeada (2026-12-17)

## Resultado

Parcial nomeada (não concluída). O pacote executável sem decisão A2
foi entregue inteiro; a trava administrativa do GitHub continua
pendente de decisão do Samuel, nomeada abaixo com dono. Nenhuma
configuração administrativa foi alterada.

## Aceite conferido antes de escrever

- Backlog mestre na `main` `6aeddeaa`: VTX-172, "Revisão obrigatória
  antes do merge (auditoria P0 item 6)", status `aguardando`,
  entregável `.github/pull_request_template.md + .github/CODEOWNERS +
  knowledge/processos/governanca-e-aprovacoes.md`. A nota antiga dizia
  que branch protection era impossível no plano (API 403) e mandava
  não executar até o Samuel decidir; essa premissa ficou superada
  pelo repositório público temporário e pelo ruleset ativo da
  VTX-250, então a parte executável sem A2 deixou de estar bloqueada.
- Nenhum PR aberto duplicava a tarefa: abertos eram #633 (VTX-158),
  #634 (VTX-162), #635 (VTX-203) e #636 (VTX-252), em áreas disjuntas.
- Conferido pela API: `.github/pull_request_template.md` e
  `.github/CODEOWNERS` não existiam (404);
  `knowledge/processos/governanca-e-aprovacoes.md` existia sem seção
  de revisão obrigatória.
- Ruleset ativo "Proteção da main" (29515867), lido pela API: exige
  PR, bloqueia deleção e non-fast-forward, exige checks `unittest`,
  `lint-python`, `qualidade` e `ci-required`; mas
  `required_approving_review_count=0`,
  `require_code_owner_review=false`,
  `dismiss_stale_reviews_on_push=false` e
  `required_review_thread_resolution=false`. O arquivo versionado
  `.github/rulesets/protecao-main.json` diverge do ruleset vivo em
  métodos de merge permitidos e `strict_required_status_checks_policy`;
  essa divergência é da VTX-250 e não foi mexida aqui para não
  reivindicar configuração não aplicada.

## Entregue

- `.github/pull_request_template.md`: checklist em todo PR novo —
  tarefa inteira e aceite, evidência por critério, testes/`ruff`
  antes do push, declaração de reuso, reconciliação mestre+diário,
  ROADMAP só pelo gerador, registro de frequência, limites A2,
  bloqueio nomeado com dono e instruções ao revisor (veredito na HEAD
  exata, correção inclusive de CI vermelho sem ampliar escopo).
- `.github/CODEOWNERS`: dono declarado só das áreas sensíveis
  (`.github/`, `AGENTS.md`, `SECURITY.md`, `backlog/`, `registro/`,
  governança, porta-para-produção e `scripts/mesclar_pr.sh`), sem
  curinga global, com aviso explícito de que sozinho não bloqueia
  merge enquanto `require_code_owner_review=false`.
- `knowledge/processos/governanca-e-aprovacoes.md` §10: regra,
  estado administrativo conferido e caminho de ativação.
- `tests/test_vtx172_revisao_obrigatoria.py`: contrato do pacote,
  incluindo a garantia de que nada reivindica a trava como ativa.
- Reconciliação: mestre `aguardando` para `em andamento` com nota da
  parcial, diário de 2026-12-17 com uma entrada, registro de
  frequência do produtor e ROADMAP regenerado somente pelo gerador
  oficial no mesmo diff (35 pendentes; `aguardando` para
  `em andamento` move a VTX-172 para as executáveis da previsão).

## Declaração de reuso

Reaproveitado sem duplicar fonte: a regra de revisão independente e
veredito na HEAD exata de `AGENTS.md` e de
`knowledge/processos/porta-para-producao.md` (classes de risco e
etiqueta `precisa do Samuel`); os níveis A0–A3 e o formato de pedido
da própria governança; o padrão de teste de contrato documental de
`tests/test_governanca_aprovacoes.py`; o gerador oficial
`scripts/gerar_roadmap.py` e o esquema de
`registro/frequencia-acesso/README.md`. Nada foi copiado de
documento externo; os arquivos novos só apontam para essas fontes.

## Pendências nomeadas

- Dono Samuel (A2, com a VTX-250): ativar a trava administrativa —
  `require_code_owner_review=true` e
  `required_approving_review_count>=1`, decidindo também
  `dismiss_stale_reviews_on_push` e
  `required_review_thread_resolution`.
- Pré-condição VTX-227: identidade distinta do revisor (conta ou
  GitHub App) configurada antes de ligar a exigência; sem ela, autor
  e dono são a mesma conta, o autor não pode aprovar o próprio PR e
  a trava bloquearia todo PR em vez de proteger.
- Após ativar: evidência real de recusa (PR sem aprovação/code owner
  não mescla) e de aceite (com revisão distinta, mescla), registrada
  no diário; só então a VTX-172 pode fechar como concluída.

## Limites

Sem A2 executado, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa. Produtor não mescla nem revisa o próprio PR;
aguarda revisão independente na HEAD final exata.
