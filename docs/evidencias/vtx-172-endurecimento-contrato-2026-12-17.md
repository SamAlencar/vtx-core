# VTX-172 — Endurecimento do contrato de revisão obrigatória (2026-12-17)

## Resultado

Parcial nomeada (não concluída), como antes. O pacote executável sem
decisão A2 já estava entregue e mesclado hoje (template de PR,
CODEOWNERS das áreas sensíveis, §10 da governança, contrato e
evidência `vtx-172-revisao-obrigatoria-2026-12-17.md`); a trava
administrativa do GitHub continua pendente de decisão do Samuel com a
identidade distinta da VTX-227. Nenhuma configuração administrativa foi
alterada. Esta entrega fecha a lacuna real restante sondada só com
dado sintético, descrita abaixo.

## Reverificação antes de escrever

- Main conferida pela API do helper em
  `a9cf3d6e503fe5bbc4196d30c83e5a3d8e6926ef` (merge do PR #710);
  ROADMAP gerado com 37 tarefas pendentes, VTX-172 listada.
- Mestre `backlog/projeto.yaml`: VTX-172 `aguardando`, entregável
  `.github/pull_request_template.md + .github/CODEOWNERS +
  knowledge/processos/governanca-e-aprovacoes.md`, parcial nomeada de
  2026-12-17 registrada; diário de 2026-12-17 com uma entrada
  `aguardando`; nenhuma decisão em `backlog/decisoes.yaml` sobre a
  tarefa.
- Ruleset ativo "Proteção da main" (29515867), lido pela API sem
  alterar: exige PR, bloqueia deleção e non-fast-forward, checks
  `unittest`, `lint-python`, `qualidade` e `ci-required` com política
  estrita, sem atores de bypass e `allow_auto_merge=false`; mas
  `required_approving_review_count=0`,
  `require_code_owner_review=false`,
  `dismiss_stale_reviews_on_push=false` e
  `required_review_thread_resolution=false`. Ou seja, a revisão
  obrigatória segue regra de processo com veredito registrado, não
  trava administrativa — e a §10 da governança, tocada pelo PR #709 já
  mesclado, não foi revertida nem editada nesta entrega.
- PRs abertos em áreas disjuntas não tocados: #712 (VTX-058), #713
  (VTX-066) e #715 (VTX-061). Durante a produção a main avançou para
  `609272258e03527e8276b170e01890a0c172b117` com o merge do #715;
  mestre, diário e frequência foram sincronizados em união sem
  reversão (preservando VTX-061 concluída), contrato 13/13 e ROADMAP
  com paridade sem diff sobre a main nova.

## Lacuna real sondada (só sintético)

O contrato `tests/test_vtx172_revisao_obrigatoria.py` era de presença
(`assertIn`): 9 de 9 mutações sintéticas sobre cópias dos entregáveis
passavam sem falha —

1. template acrescido de "o produtor pode revisar e mesclar o próprio
   PR sem revisor";
2. template acrescido de veredito valendo para qualquer HEAD, CI
   vermelho podendo mesclar e uso de auto-merge;
3. checklist do template pré-marcado (`- [x]`);
4. CODEOWNERS com linha duplicada ao final trocando o dono de
   `/.github/` e `/backlog/` (no CODEOWNERS o último padrão que casa
   vence, então a sobreposição mudaria quem deve revisar quando a
   trava ativar);
5. CODEOWNERS com curinga global em outra grafia (`/**`), que o
   `startswith("*")` não pegava;
6. CODEOWNERS com linha inválida sem dono e dono sem `@` (o GitHub
   ignora linha inválida em silêncio);
7. comentário do CODEOWNERS afirmando que o arquivo bloqueia merge e
   que a trava já está ativa;
8. §10 da governança acrescida de produtor mesclando sem revisão
   independente com trava já ativa;
9. §10 acrescida de veredito dispensável com CI verde e autor
   mesclando sozinho.

## Correção (mesmo contrato, sem mudar os entregáveis)

- Varredura normalizada por sentença (NFKD, sem acento nem invisível,
  minúscula) nos três entregáveis, recusando cláusula contraditória:
  produtor/autor revisando, aprovando ou mesclando o próprio PR;
  revisão/veredito dispensável, opcional ou dispensado; mesclar sem
  revisão/veredito/revisor ou direto; veredito para qualquer HEAD ou
  HEAD anterior valendo; push novo mantendo/dispensando veredito;
  mesclar com CI vermelho; auto-merge; trava administrativa já ativa;
  CODEOWNERS bloqueando merge; revisor ampliando escopo ou executando
  A2. Sentença negada legítima ("não revisa nem mescla o próprio PR",
  "NÃO bloqueia merge") não é sobrebloqueada.
- Template: nenhum item pré-marcado e títulos exatos, na ordem.
- CODEOWNERS: conjunto exato das oito linhas de áreas sensíveis, na
  ordem, cada uma no formato `/caminho @SamAlencar` — sem
  sobreposição, curinga ou linha inválida silenciosa.
- Governança §10: título único, valores do estado conferido uma vez
  cada (`required_approving_review_count=0`,
  `require_code_owner_review=false`,
  `dismiss_stale_reviews_on_push=false`,
  `required_review_thread_resolution=false`).
- Reconciliação ancorada: VTX-172 uma vez no mestre (`aguardando`),
  uma entrada no diário do dia (`aguardando`), uma vez no ROADMAP de
  pendentes; evidência e registro de frequência deste endurecimento
  conferidos no mesmo contrato.

## Evidência de execução

- Contrato ampliado executado localmente sobre os arquivos atuais da
  main: verde, 13/13; as 9 mutações sintéticas acima, mais 5 variantes
  (grafia disfarçada em largura cheia/invisível, autor aprovando o
  próprio PR, revisão opcional, push novo mantendo veredito e merge
  direto), 14/14 passam a falhar como esperado.
- `ruff` indisponível localmente e suíte completa só no CI, declarado;
  o gate `lint-python` do CI confere na HEAD exata.
- ROADMAP somente pelo gerador oficial (`scripts/gerar_roadmap.py`):
  paridade conferida localmente, sem diff, 37 pendentes — status
  efetivo não mudou.

## Declaração de reuso

Reaproveitado sem duplicar fonte: o padrão de varredura normalizada
por sentença de `tests/test_governanca_aprovacoes.py` (VTX-014), a
regra de revisão independente e veredito na HEAD exata da §10 da
governança e de `knowledge/processos/porta-para-producao.md`, o
gerador oficial de ROADMAP e o esquema de
`registro/frequencia-acesso/README.md`. Nenhum documento novo de regra
foi criado; template, CODEOWNERS e governança não foram editados.

## Pendências nomeadas (inalteradas)

- Dono Samuel (A2, com a VTX-250): ativar a trava administrativa —
  `require_code_owner_review=true` e
  `required_approving_review_count>=1`, decidindo também
  `dismiss_stale_reviews_on_push` e
  `required_review_thread_resolution`.
- Pré-condição VTX-227: identidade distinta do revisor (conta ou
  GitHub App) antes de ligar a exigência; sem ela autor e dono são a
  mesma conta, o autor não pode aprovar o próprio PR e a trava
  bloquearia todo PR em vez de proteger.
- Após ativar: evidência real de recusa e de aceite; só então a
  VTX-172 fecha como concluída. Varredura de padrões conhecidos não
  prova ausência de toda cláusula contraditória futura — ela fecha as
  variantes sondadas do mesmo mecanismo.

## Limites

Sem A2 executado, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; sondagens só com sintético. Produtor não
mescla nem revisa o próprio PR; aguarda revisão independente na HEAD
final exata.
