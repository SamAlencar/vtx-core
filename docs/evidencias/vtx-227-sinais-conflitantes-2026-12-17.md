# VTX-227 — sinais conflitantes ou ambíguos não liberam o merge (parcial nomeada)

Data: 2026-12-17. Base/main: `301451a3fb7e533589c69afb859f277547a37d98`
(auditoria iniciada sobre `52f4b7aa`; pacote sincronizado sem
reversão após o merge do PR #678 VTX-251). PRs abertos ao fechar a
produção, em áreas disjuntas e não tocados: #676 VTX-081, #677
VTX-261, #679 VTX-252, #680 VTX-187 e #681 VTX-158. Frentes do
ChatGPT em VTX-172/250/091 e produtores VTX-158/252 da rodada não
duplicados.

## Aceite do mestre e reverificação

Dar ao revisor uma identidade própria (conta GitHub ou GitHub App) e
fazer `scripts/mesclar_pr.sh` aceitar o veredito só dessa identidade:
comentário no formato de veredito publicado por outra identidade é
recusado; o veredito da identidade do revisor na HEAD exata é aceito.

Reverificado pela API na main acima: mestre `em andamento`, entregável
`scripts/mesclar_pr.sh`, depende de VTX-214; diário de 2026-12-17 com
uma entrada VTX-227 `em andamento`; ROADMAP lista a tarefa; nenhuma
decisão de ativação em `backlog/decisoes.yaml`. O mecanismo de
identidade já está mesclado: allowlist `VTX_REVISOR_LOGINS` (parcial de
2026-12-16) e modo de ativação fail-closed
`VTX_EXIGIR_IDENTIDADE_REVISOR=1` com review formal na HEAD exata no
PR #640 (merged=true reverificado, merge `3a4aeb90`, HEAD final
`4cc698f2`). Ruleset `29515867` reverificado somente-leitura: ativo em
`refs/heads/main`, sem bypass, `required_approving_review_count=0`,
`require_code_owner_review=false`, `dismiss_stale_reviews_on_push=false`,
`require_last_push_approval=false`,
`required_review_thread_resolution=false` e `allow_auto_merge=false`.
Nenhuma configuração foi alterada.

## Lacunas fail-open encontradas por auditoria do portão

A sondagem sobre o script mesclado, só com casos sintéticos, mostrou
sinais conflitantes ou ambíguos liberando o merge:

- linha liberadora fora do formato exato passava: negação ou ressalva
  entre o veredito e o HEAD, ou texto depois do fechamento, era
  ignorada e o `Aprovado` liberava;
- review formal `CHANGES_REQUESTED` com linha `Aprovado` (ou aval
  delegado em PR sensível) no corpo liberava, porque a linha do corpo
  prevalecia sobre o estado formal mesmo em conflito;
- veredito negativo explícito em review `COMMENTED` era ignorado e
  ficava escondido atrás de aprovação anterior, embora `COMMENTED`
  liberador já não liberasse;
- empate de instante entre sinal liberador e bloqueador era
  desempatado pela ordem interna da fila, podendo liberar;
- autor e executor eram comparados com caixa, embora login do GitHub
  não distinga caixa.

## Correção entregue

- **Formato exato para liberar:** a primeira linha vale como
  `` **Veredito: <texto>** (HEAD `<sha>`) ``; texto fora desse formato
  transforma liberação em «Aprovado (formato ambíguo recusado)» e o
  merge é recusado nomeando isso. Bloqueio fora do formato exato
  continua bloqueando.
- **Estado formal em conflito não libera:** `CHANGES_REQUESTED` com
  linha liberadora no corpo vale como «Mudanças necessárias (review
  formal)», inclusive com aval delegado em PR sensível. `APPROVED`
  com linha bloqueadora continua bloqueando, e `APPROVED` com aval
  delegado continua valendo em PR sensível.
- **`COMMENTED` negativo bloqueia:** reviews são lidos sempre;
  `APPROVED`/`CHANGES_REQUESTED` positivos só contam com allowlist
  configurada, mas veredito negativo explícito em `COMMENTED` na HEAD
  entra na fila bloqueando em qualquer fase. `COMMENTED` liberador
  continua sem liberar.
- **Empate bloqueia:** no instante mais recente da fila, havendo sinal
  bloqueador e liberador, vale o bloqueador; ordem ambígua nunca
  libera.
- **Caixa do login:** autor e executor são comparados em minúsculas,
  como já era feito com a allowlist.
- Documentação alinhada em `AGENTS.md` e em
  `knowledge/processos/porta-para-producao.md` §1.

## Evidência e limites declarados

- `tests/test_mesclar_pr.py`: 7 testes novos com stub de `gh`, sem
  rede e sem conta real (produtor com caixa diferente, liberação fora
  do formato exato em três grafias, bloqueio fora do formato exato,
  `CHANGES_REQUESTED` com linha liberadora inclusive aval delegado,
  `COMMENTED` negativo com e sem allowlist e empate de instante),
  totalizando 43 testes no arquivo.
- Testes e ruff **não rodados localmente pelo produtor** nesta rodada
  (árvore mínima montada pela API, sem executar o código baixado);
  declarado aqui e no PR. O CI integral na HEAD exata do PR é o
  portão, e o revisor independente corrige inclusive CI vermelho
  antes do veredito.
- ROADMAP sem diff esperado: status, título e entregável da VTX-227
  inalterados; paridade do gerador oficial conferida pelo gate de
  qualidade do CI. ROADMAP nunca editado à mão.
- O script mantém o modo executável; a escrita é por lote da API com
  modo `100755` declarado e o diff do PR deve ser conferido na
  revisão.

## Correção do revisor independente

Sondagem sintética do revisor sobre a HEAD despachada reproduziu
bloqueio explícito ainda escondido: linha bloqueadora indentada,
citada, fora da primeira linha, sem HEAD ou com HEAD em caixa alta,
inclusive no mesmo corpo da liberação, `COMMENTED` negativo sem HEAD
ou fora da primeira linha e `APPROVED` com bloqueio no corpo liberavam
atrás de aprovação anterior; checks só `skipping` também liberavam.
Correção no mesmo script: bloqueio explícito em qualquer linha do
corpo entra na fila (só sinal citando HEAD antiga é ignorado), a
liberação continua exigindo a primeira linha no formato exato e pelo
menos um check `pass` é exigido. Três testes de regressão novos com
stub de `gh` (46 no arquivo), reexecutados localmente pelo revisor.
Sondagem posterior do revisor (HEAD já sincronizada, sem veredito)
reproduziu variantes ainda liberando atrás de aprovação anterior:
bloqueio em lista ou numerado, citação dupla, caixa alta, negrito com
`__` ou fechado após os dois-pontos e HEAD antiga citada antes da
atual. Fechadas no mesmo `bloqueio_no_corpo` (prefixos de citação e
lista repetíveis, caixa ignorada, as duas grafias de negrito e todas
as HEAD citadas conferidas; só sinal com todas as HEAD antigas é
ignorado), com regressões no mesmo teste; aprovação sozinha e
bloqueio só de HEAD antiga conferidos sem regressão, só com sintético.

## Declaração de reuso

Reusado sem duplicar: allowlist, modo de ativação, fila de vereditos,
stub de `gh` e fixture de checks das entregas anteriores da VTX-227
(parcial de 2026-12-16 e PR #640), roteiro de ativação de
`porta-para-producao.md` §3, esquema de frequência de acesso e gerador
oficial do ROADMAP. Esta entrega não edita governança, CODEOWNERS,
template de PR nem retrato da proteção, para não duplicar
VTX-172/250.

## Limite nomeado — por que segue parcial

Nenhuma conta GitHub ou GitHub App do revisor foi criada, nenhuma
credencial foi gerada e nenhuma variável foi configurada em ambiente
real: isso é decisão A2/conta de Samuel, junto com ligar aprovação
obrigatória e revisão de dono no ruleset (VTX-172/VTX-250). A VTX-227
permanece `em andamento` (parcial nomeada), não concluída. Fechamento
exige, na ordem do roteiro: Samuel criar/configurar a identidade,
definir `VTX_REVISOR_LOGINS` e `VTX_EXIGIR_IDENTIDADE_REVISOR=1` no
ambiente do verificador, registrar evidência real de veredito aceito
dessa identidade e de outra recusada na HEAD exata e só depois a
trava do ruleset.

Sem A2 executado, custo, conta nova, segredo, dado pessoal ou real,
publicação ou mudança administrativa; só sintético. Classe sensível
(portão de merge e regra de processo): etiqueta `precisa do Samuel`.
Produtor não mescla nem revisa o próprio PR; merge só após CI verde e
veredito independente na HEAD final exata.
