# VTX-227 — portão pronto para ativação da identidade do revisor (parcial nomeada)

Data: 2026-12-17. Base/main: `637cc5c931e7fcdc5b12581bd4965b5f7fae9d23`
(35 tarefas pendentes; PRs abertos ao produzir: #638 VTX-030 e #639
VTX-250, áreas disjuntas; #637 VTX-172 já mesclado na base).

## Aceite do mestre

Dar ao revisor uma identidade própria (conta GitHub ou GitHub App) e
fazer `scripts/mesclar_pr.sh` aceitar o veredito só dessa identidade.
Aceite testável: comentário no formato de veredito publicado por outra
identidade é recusado; o veredito da identidade do revisor na HEAD
exata é aceito. A parcial de 2026-12-16
(`vtx-227-identidade-revisor-2026-12-16.md`) entregou a allowlist
`VTX_REVISOR_LOGINS`. Esta entrega fecha o restante executável sem
criar conta, identidade ou credencial e sem mudar ruleset/proteção,
que são decisão A2 de Samuel junto com VTX-172 e VTX-250.

## Estado conferido pela API antes de escrever (somente leitura)

- `main` protegida, HEAD `637cc5c9`; ruleset `29515867` ativo exige PR
  e checks `unittest`, `lint-python`, `qualidade` e `ci-required`,
  bloqueia exclusão e non-fast-forward, e segue com
  `required_approving_review_count=0`,
  `require_code_owner_review=false`,
  `dismiss_stale_reviews_on_push=false`,
  `required_review_thread_resolution=false` e
  `allow_auto_merge=false`. Nenhuma configuração foi alterada.
- Como o ruleset não dispensa review antigo em push novo, aprovação
  formal stale continuaria contando para ele; o portão local compensa
  exigindo `commit_id` igual à HEAD exata (abaixo).

## O que esta entrega prova

- **Modo de ativação fail-closed:** com
  `VTX_EXIGIR_IDENTIDADE_REVISOR=1`, a ausência de
  `VTX_REVISOR_LOGINS` recusa o merge em vez de cair para a fase atual
  (mesma conta) — configuração perdida nunca vira silêncio. Valor
  diferente de `1`/`0`/ausente também recusa. Sem a variável, o aviso
  explícito da fase atual permanece.
- **Allowlist só com o autor** é recusada nomeando o erro de
  configuração, em vez de falhar depois como «sem veredito».
- **Review formal na mesma fila:** com allowlist configurada,
  `APPROVED`/`CHANGES_REQUESTED` da identidade revisora com
  `commit_id` igual à HEAD exata contam como veredito, junto com o
  comentário no formato; o mais recente vence. Review de commit
  antigo (stale), `DISMISSED` e `PENDING` não contam; review de outra
  identidade não libera e é recusado nomeando a identidade. Linha de
  veredito no corpo do review prevalece sobre o estado (inclusive o
  aval delegado em PR sensível); aprovação formal sem essa linha não
  substitui o aval delegado.
- **Edição vale na posição da edição:** a fila ordena por
  `updated_at` do comentário e `submitted_at` do review, então
  comentário antigo editado por último não fica escondido atrás de
  veredito posterior à criação dele.
- **Roteiro de ativação registrado** em
  `knowledge/processos/porta-para-producao.md` §3: opções conta
  dedicada × GitHub App com trade-off (recomendação: conta dedicada,
  que também fecha o CODEOWNERS da VTX-172), permissões mínimas,
  credencial no cofre já decidido, variáveis do ambiente, ensaio de
  aceite/recusa que fecha o aceite, ordem segura em relação a
  VTX-172/VTX-250 (identidade primeiro, trava do ruleset depois) e
  reversão. `AGENTS.md` alinhado.

## Evidência executada

- `python3 -m unittest discover -s tests -p 'test_mesclar_pr.py'`:
  36 testes, OK (14 novos: exigência sem allowlist, valor inválido,
  exigência com allowlist, allowlist só com autor, review formal
  aprovado de revisor/outra identidade/commit antigo/dispensado,
  mudanças necessárias formal depois da aprovação e o inverso,
  comentário editado por último, PR sensível com review formal sem e
  com aval delegado; review COMMENTED com texto de veredito recusado). Stub de `gh` no PATH, sem rede e sem conta real.
- `bash -n scripts/mesclar_pr.sh`: OK. O script mantém o modo
  executável; a escrita é por lote da API com modo declarado e o diff
  do PR deve ser conferido na revisão.
- ROADMAP regenerado pelo gerador oficial sobre a base: paridade byte
  a byte com o arquivo da main (35 pendentes, status/título/entregável
  da VTX-227 inalterados), sem diff.
- Ruff não está disponível no ambiente do produtor (declarado);
  lint fica para o CI na HEAD exata do PR. Suíte completa não rodou
  localmente (árvore mínima montada pela API); o CI integral é o
  portão.

## Declaração de reuso

Reusado sem duplicar: allowlist e formato de veredito da parcial de
2026-12-16, stub de `gh` e fixture de checks de
`tests/test_mesclar_pr.py`, gerador oficial do ROADMAP, esquema de
frequência de acesso e o roteiro de ativação vizinho da VTX-172
(governança §10) e da VTX-250 — esta entrega não edita governança,
CODEOWNERS, template de PR nem retrato da proteção, para não duplicar
PRs #637/#639.

## Correção do revisor independente

Na HEAD despachada `c8d406ef`, o CI tinha 20 checks verdes e só
`lint-markdown` vermelho (MD018: linha da declaração de reuso começando
com `#637/#639.`), com `ci-required` vermelho em consequência. O revisor
corrigiu a linha para `PRs #637/#639.` e sincronizou o PR com a main
`ab5eb598` (VTX-250 mesclada durante a produção): união de diário,
mestre e frequência sem reversão, arquivos da VTX-250 preservados e
ROADMAP sem diff esperado (status inalterado; paridade conferida pelo
gate de qualidade do CI na HEAD final). Ruleset `29515867` reverificado
somente-leitura pelo revisor (ativo, sem bypass,
`required_approving_review_count=0`, `require_code_owner_review=false`,
`allow_auto_merge=false`); nenhuma configuração administrativa,
identidade ou credencial foi criada ou alterada.

## Limite nomeado — por que segue parcial

Nenhuma conta GitHub ou GitHub App do revisor foi criada, nenhuma
credencial foi gerada e nenhuma variável foi configurada em ambiente
real: isso é decisão A2/conta de Samuel, junto com ligar aprovação
obrigatória/revisão de dono no ruleset (VTX-172/VTX-250). Sem essa
ativação, o portão segue na fase atual com aviso, e a VTX-227
permanece `em andamento` (parcial nomeada), não concluída. Fechamento
exige, na ordem do roteiro: Samuel criar/configurar a identidade,
definir `VTX_REVISOR_LOGINS` e `VTX_EXIGIR_IDENTIDADE_REVISOR=1` no
ambiente do verificador e registrar evidência real de veredito aceito
dessa identidade e de outra recusada.

Sem A2 executado, custo, conta nova, segredo, dado pessoal,
publicação ou mudança administrativa. Classe sensível (portão de
merge e regra de processo): etiqueta `precisa do Samuel`. Produtor
não mescla nem revisa o próprio PR; merge só após CI verde e veredito
independente na HEAD final exata.
