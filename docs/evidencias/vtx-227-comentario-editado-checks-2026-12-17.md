# VTX-227 — comentário editado, checks obrigatórios e bloqueio em outras grafias (parcial nomeada)

Data: 2026-12-17. Base/main da auditoria:
`01c66b971fff587315e886f9c656f953e2863946`, sincronizada em união sem
reversão sobre a main `52e0de70f853659154fac63935ad034482647a1d`
(merge do PR #722/VTX-062 durante a produção; mestre, diário e
frequência preservando a VTX-062). PR aberto ao fechar a produção, em
área disjunta e não tocado: o de número 721 (VTX-030); frentes do
ChatGPT VTX-091/147/187/302/261/285/300/081 não duplicadas.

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
`VTX_EXIGIR_IDENTIDADE_REVISOR=1`, review formal na HEAD exata, sinais
conflitantes que não liberam e fase atual só com o executor. Ruleset
`29515867` reverificado somente-leitura: ativo em `refs/heads/main`,
sem bypass, `protected=true`, `allow_auto_merge=false`,
`required_approving_review_count=0`, `require_code_owner_review=false`,
`dismiss_stale_reviews_on_push=false`,
`require_last_push_approval=false`,
`required_review_thread_resolution=false` e checks obrigatórios
`unittest`, `lint-python`, `qualidade` e `ci-required`. Nenhuma
configuração foi alterada, nenhuma conta foi criada.

## Lacunas fail-open encontradas por sondagem sintética

Sobre o portão mesclado, só com casos sintéticos (stub de `gh`, sem
rede nem conta real), liberavam o merge sem revisão independente
íntegra ou sem o CI do portão:

- **Comentário liberador editado liberava:** a API expõe o login de
  quem criou o comentário, não de quem o editou. Um comentário do
  revisor editado depois (inclusive por outra pessoa com escrita no
  repositório) mantinha a identidade aparente e o texto novo liberava
  na posição da edição, atrás inclusive de bloqueio posterior à
  criação.
- **Checks obrigatórios ausentes liberavam no script:** um único
  check genérico em `pass`, ou só `unittest`/`qualidade`, ou
  obrigatório em `skipping` com outro `pass`, ou bucket `pass` com
  state `FAILURE` passavam pelo portão; só o ruleset no servidor
  seguraria, e o script se apresentava como CI verde conferido.
- **Bloqueio explícito em outras grafias era ignorado:** link,
  código inline, itálico com underscore, entidade HTML ou fullwidth
  no separador, meio de linha, separador `-` e tabela sem dois-pontos
  ficavam escondidos atrás de aprovação anterior.
- **Sinal sem instante ficava escondido:** bloqueio sem
  `created_at`/`updated_at` ordenava antes da aprovação e sumia da
  fila; liberação sem instante também não prova ordem.
- **Metadado malformado passava ou derrubava sem nome:** `isDraft`
  numérico era tratado como não-rascunho, etiqueta com nome não-texto
  derrubava o `jq` sem recusa nomeada, etiqueta sensível com caractere
  invisível não exigia o aval delegado, e o portão integraria PR de
  outro repositório com o mesmo formato.

## Correção entregue

- **Comentário liberador só sem edição:** liberação por comentário
  exige `created_at` igual a `updated_at`, ambos instantes válidos;
  editado recusa nomeando isso e veredito novo se publica em
  comentário novo. Bloqueio editado continua bloqueando na posição da
  edição. Limite declarado: edição dentro do mesmo segundo da criação
  não é distinguível pelos instantes da API; review formal segue o
  caminho preferido quando a identidade distinta existir.
- **Checks obrigatórios por nome:** `unittest`, `lint-python`,
  `qualidade` e `ci-required` precisam de ao menos um registro
  pass/SUCCESS e nenhum registro com outro bucket/state; bucket e
  state divergentes em qualquer check contam como vermelho; entrada
  de check malformada recusa. A fixture histórica do PR #36 é mantida
  e o conjunto verde dos testes a completa com os dois obrigatórios
  que ela ainda não tinha.
- **Bloqueio em qualquer ponto do corpo:** o reconhecimento passa a
  procurar o sinal em qualquer posição da linha, com separador `:`,
  `-`, travessão ou `|`, normalizando entidade HTML e fullwidth;
  só sinal com todas as HEAD citadas antigas segue ignorado,
  inclusive em link, e prosa liberadora com ponto final não vira
  bloqueio. A liberação segue exigindo a primeira linha exata.
- **Instante válido ou recusa:** sinal contado (comentário ou review)
  sem instante no formato da API recusa nomeando isso, em vez de
  ordenar antes da aprovação.
- **Repositório e metadados íntegros:** o portão só integra
  `SamAlencar/vtx-core`; tipos de estado, HEAD, URL, base, rascunho,
  autor e etiquetas são conferidos antes de qualquer decisão, e a
  etiqueta sensível é reconhecida também com invisível no nome.
- Documentação alinhada em `AGENTS.md` e em
  `knowledge/processos/porta-para-producao.md` §1.

## Evidência e limites declarados

- `tests/test_mesclar_pr.py`: 5 testes novos com stub de `gh`
  (comentário liberador editado; checks obrigatórios/bucket-state;
  outro repositório, metadado malformado e etiqueta com invisível;
  sinal sem instante; bloqueio em link/código/entidade/fullwidth/
  meio de linha e variantes), totalizando 55 testes no arquivo.
- Suíte do arquivo executada localmente pelo produtor sobre árvore
  mínima montada pela API: 55/55 verdes. Ruff indisponível no
  ambiente local (declarado; `lint-python` do CI na HEAD exata é o
  portão) e suíte completa só no CI.
- ROADMAP sem diff esperado: status, título e entregável da VTX-227
  inalterados; paridade do gerador oficial conferida pelo gate de
  qualidade do CI. ROADMAP nunca editado à mão.
- O script mantém o modo executável; a escrita é por lote da API com
  modo `100755` declarado e o diff do PR deve ser conferido na
  revisão.

## Correção do revisor independente (mesma entrega)

Sondagem sintética do revisor sobre a HEAD do produtor reproduziu
variantes do mesmo mecanismo ainda fail-open, fechadas no mesmo
contrato sem ampliar escopo: só o primeiro sinal de cada linha era
varrido (bloqueio depois de liberação na mesma linha sumia), negação
entre parênteses depois de valor liberador
(`Veredito: Aprovado (não mesclar)`) era ignorada, separador `=`, `;`
ou nenhum antes do valor, entidade `&colon;` ou sem ponto e vírgula,
homoglifo cirílico e combinante na palavra e valor na linha seguinte
ficavam escondidos atrás de aprovação anterior; instante com formato
certo mas data fora do calendário ordenava depois do bloqueio; e
etiqueta sensível com outro invisível (hífen suave, U+061C, seletor
de variação), espaço Unicode ou espaços duplos não exigia o aval
delegado. Agora todos os sinais do corpo são varridos, resto depois
de valor liberador que não é só a citação da HEAD bloqueia como
ambíguo, instante exige data real do calendário e a etiqueta é
normalizada (invisíveis ampliados, espaços Unicode e múltiplos,
homoglifos), sem sobrebloquear aprovação legítima com prosa nem
bloqueio só de HEAD antiga. Regressões sintéticas nos mesmos testes
(2 testes novos), documentação alinhada acima. Pendência nomeada
inalterada: identidade do revisor é A2/conta de Samuel, não executada.

## Declaração de reuso

Reusado sem duplicar: allowlist, modo de ativação, fila de vereditos,
`bloqueio_no_corpo`, stub de `gh` e fixture de checks das entregas
anteriores da VTX-227, roteiro de ativação de
`porta-para-producao.md` §3, retrato de checks obrigatórios do
ruleset reverificado na VTX-250, esquema de frequência de acesso e
gerador oficial do ROADMAP. Esta entrega não edita governança,
CODEOWNERS, template de PR nem retrato da proteção, para não duplicar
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
dessa identidade e de outra recusada na HEAD exata e só depois a trava
do ruleset.

Sem A2 executado, custo, conta nova, segredo, dado pessoal ou real,
publicação ou mudança administrativa; só sintético. Classe sensível
(portão de merge e regra de processo): etiqueta `precisa do Samuel`.
Produtor não mescla nem revisa o próprio PR; merge só após CI verde e
veredito independente na HEAD final exata.
