# VTX-227 — identidade na fase atual e bloqueio em outras grafias (parcial nomeada)

Data: 2026-12-17. Base/main: `de823e97365b8c96f46fe006b66adbbed08dcecf`
(auditoria iniciada sobre `238f6970`; conteúdo do escopo idêntico nas
duas). PRs abertos ao despachar, em áreas disjuntas e não tocados: os de
número 691 (VTX-149), 692 (VTX-081), 693 (VTX-251) e 694 (VTX-300); ao
fechar a produção, o 691 já mesclado e os demais abertos. Frentes do ChatGPT
VTX-203/261/062/292/279/285/305/306/308, revisor dedicado e produtores
VTX-252/VTX-187 não duplicados.

## Aceite do mestre e reverificação

Dar ao revisor uma identidade própria (conta GitHub ou GitHub App) e
fazer `scripts/mesclar_pr.sh` aceitar o veredito só dessa identidade:
comentário no formato de veredito publicado por outra identidade é
recusado; o veredito da identidade do revisor na HEAD exata é aceito.

Reverificado pela API na main acima: mestre `em andamento`, entregável
`scripts/mesclar_pr.sh`, depende de VTX-214; diário de 2026-12-17 com
uma entrada VTX-227 `em andamento`; ROADMAP lista a tarefa; nenhuma
decisão de ativação em `backlog/decisoes.yaml`. O mecanismo já está
mesclado: allowlist `VTX_REVISOR_LOGINS`, modo de ativação fail-closed
`VTX_EXIGIR_IDENTIDADE_REVISOR=1`, review formal na HEAD exata e sinais
conflitantes que não liberam. Ruleset `29515867` reverificado
somente-leitura: ativo em `refs/heads/main`, sem bypass,
`required_approving_review_count=0`, `require_code_owner_review=false`,
`dismiss_stale_reviews_on_push=false`,
`require_last_push_approval=false`,
`required_review_thread_resolution=false` e `allow_auto_merge=false`.
Nenhuma configuração foi alterada, nenhuma conta foi criada.

## Lacunas fail-open encontradas por sondagem sintética

Sobre o portão mesclado, só com casos sintéticos (stub de `gh`, sem
rede nem conta real), liberavam o merge atrás de aprovação anterior ou
sem revisão independente:

- **Sem allowlist, qualquer identidade liberava:** na fase atual o
  veredito liberador do próprio autor do PR e o de um terceiro qualquer
  contavam, embora a regra registrada seja que o autor nunca escreve a
  linha de veredito. Só o usuário autenticado que executa o portão é
  identidade conhecida nesse modo.
- **Bloqueio explícito em grafias não reconhecidas era ignorado:**
  sem negrito nenhum, com negrito só no valor, em cabeçalho, checkbox,
  tabela ou HTML (`<strong>`), após citação dentro de lista e com
  BOM/invisível partindo a palavra «Veredito».
- **Etiqueta sensível em outra caixa não exigia o aval delegado:**
  `Precisa do Samuel` era tratada como PR comum e o `Aprovado` simples
  liberava.
- **Rascunho e base fora da `main` passavam pelo portão:** o script não
  lia `isDraft` nem `baseRefName`, então integraria PR em rascunho ou
  empilhado em outra branch como se fosse a porta da `main`.

## Correção entregue

- **Fase atual com identidade conhecida:** sem `VTX_REVISOR_LOGINS`, só
  o veredito liberador do usuário autenticado (executor, já conferido
  distinto do autor) conta; autor e terceiro qualquer são recusados
  nomeando isso. Bloqueio explícito continua amplo em qualquer fase, e
  com allowlist nada muda: só identidade listada e distinta do autor
  libera ou bloqueia.
- **Bloqueio em qualquer grafia:** o corpo é normalizado (invisíveis e
  BOM removidos, espaço não separável vira espaço) e a linha de bloqueio
  é reconhecida sem negrito, com negrito só no valor ou só no rótulo, em
  HTML, e após prefixos repetíveis de citação, lista, checkbox, tabela
  e cabeçalho em qualquer ordem. Só sinal com todas as HEAD citadas
  antigas continua ignorado, inclusive sem negrito. A liberação segue
  exigindo a primeira linha no formato exato.
- **Etiqueta sensível sem caixa:** o nome da etiqueta é comparado em
  minúsculas e sem espaços nas bordas.
- **Rascunho e base:** `isDraft` e `baseRefName` entram na leitura do
  PR; rascunho recusa e base diferente de `main` recusa nomeando a base.
- Documentação alinhada em `AGENTS.md` e em
  `knowledge/processos/porta-para-producao.md` §1.

## Evidência e limites declarados

- `tests/test_mesclar_pr.py`: 4 testes novos com stub de `gh` (autor e
  terceiro sem allowlist recusados; 10 grafias de bloqueio recusadas e
  bloqueio só de HEAD antiga sem negrito ignorado; etiqueta sensível em
  outra caixa; rascunho e base fora da `main`), totalizando 50 testes
  no arquivo. O teste da fase atual passou a usar o veredito do executor,
  que é a identidade que o portão reconhece sem allowlist.
- Suíte do arquivo executada localmente pelo produtor sobre árvore
  mínima montada pela API; ruff indisponível no ambiente local
  (declarado; `lint-python` do CI na HEAD exata é o portão).
- ROADMAP sem diff esperado: status, título e entregável da VTX-227
  inalterados; paridade do gerador oficial conferida pelo gate de
  qualidade do CI. ROADMAP nunca editado à mão.
- O script mantém o modo executável; a escrita é por lote da API com
  modo `100755` declarado e o diff do PR deve ser conferido na revisão.

## Declaração de reuso

Reusado sem duplicar: allowlist, modo de ativação, fila de vereditos,
`bloqueio_no_corpo`, stub de `gh` e fixture de checks das entregas
anteriores da VTX-227, roteiro de ativação de `porta-para-producao.md`
§3, esquema de frequência de acesso e gerador oficial do ROADMAP. Esta
entrega não edita governança, CODEOWNERS, template de PR nem retrato da
proteção, para não duplicar VTX-172/250.

## Limite nomeado — por que segue parcial

Nenhuma conta GitHub ou GitHub App do revisor foi criada, nenhuma
credencial foi gerada e nenhuma variável foi configurada em ambiente
real: isso é decisão A2/conta de Samuel, junto com ligar aprovação
obrigatória e revisão de dono no ruleset (VTX-172/VTX-250). A VTX-227
permanece `em andamento` (parcial nomeada), não concluída. Fechamento
exige, na ordem do roteiro: Samuel criar/configurar a identidade,
definir `VTX_REVISOR_LOGINS` e `VTX_EXIGIR_IDENTIDADE_REVISOR=1` no
ambiente do verificador, registrar evidência real de veredito aceito
dessa identidade e de outra recusada na HEAD exata e só depois a trava
do ruleset.

Sem A2 executado, custo, conta nova, segredo, dado pessoal ou real,
publicação ou mudança administrativa; só sintético. Classe sensível
(portão de merge e regra de processo): etiqueta `precisa do Samuel`.
Produtor não mescla nem revisa o próprio PR; merge só após CI verde e
veredito independente na HEAD final exata.
