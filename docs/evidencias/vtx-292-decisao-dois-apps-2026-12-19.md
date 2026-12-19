# VTX-292/VTX-227 — decisão A2-2026-013: dois GitHub Apps

Parcial nomeada, não concluída. Registro da decisão de Samuel, sem
provisionamento.

## Decisão

Samuel aprovou em 2026-12-19 06:41 (America/Sao_Paulo), no chat, a
ferramenta concreta da conta de serviço da VTX-292 e da identidade
distinta do revisor da VTX-227: **dois GitHub Apps por papel, um
produtor e um revisor**.

Contexto apresentado a ele: um app único daria identidade à VTX, mas
produtor e revisor continuariam a mesma identidade para o GitHub, e
a aprovação formal do próprio PR seguiria proibida, como hoje com a
conta compartilhada. Dois apps transformam a regra operacional
"produtor não aprova o próprio PR" em regra do próprio GitHub.
Dentro do mesmo papel, os agentes se distinguem pelo registro de
frequência e pela evidência de cada PR, sem um app por agente.

Condições da decisão: custo zero, permissões mínimas por
repositório, instalação só nos repositórios da operação, chaves
guardadas como segredos fora do chat e do repositório, revogação em
um clique. Criar os apps é passo manual de Samuel na própria conta,
agrupado com o token da VTX-305 no roteiro
`docs/operacao/roteiro-apps-github-e-token-2026-12-19.md`.

## O que este pacote faz

- Registra a decisão como A2-2026-013 em `backlog/decisoes.yaml`
  (próximo número livre na main conferida; o PR #828 aberto não usa
  número A2).
- Reconcilia as notas da VTX-292 e da VTX-227 no mestre e no diário
  de 2026-12-19, mantendo as duas em andamento.
- Entrega o roteiro agrupado do passo manual: app produtor, app
  revisor e token da VTX-305 numa sessão só, com permissões exatas e
  proibição de chave no chat.
- INDEX e registro de frequência do produtor.

## Coordenação e fila

Fila conferida pela API antes da escrita: 4 PRs abertos no
`vtx-core` (#828 VTX-252, #825 VTX-162, #821 VTX-292, #819 VTX-160),
no teto de 4 aprovado por Samuel em 2026-12-18, sem follow-up
parcial novo acima do teto. O PR #821, da mesma VTX-292, endurece o
contrato documental e aguarda exatamente esta decisão; este pacote
não duplica aquele contrato, só registra a decisão e o roteiro.
Áreas compartilhadas (backlog, diário, INDEX, frequência) se
sincronizam em união sem reversão pelo revisor, como no restante da
operação. ROADMAP fora do diff: nenhum status, título ou entregável
mudou, e a paridade do gerador fica no gate de qualidade.

## Pendência nomeada

Dono Samuel: criar os dois apps, instalar só nos repositórios da
operação, guardar as chaves privadas no cofre e o token da VTX-305
como segredo na Cloudflare, seguindo o roteiro. Depois, dono
operação: provisionar o uso pelos agentes e testar produtor abrindo
PR e revisor aprovando formalmente, com evidência sanitizada e
recusa de autoaprovação demonstrada. Só então VTX-292 e VTX-227
fecham. Trava administrativa no ruleset segue decisão separada da
VTX-250, não ativada por este registro.

## Declaração de reuso

Consultados e úteis: `knowledge/operacao/contas-de-servico.md`
(padrão normativo que esta decisão concretiza),
`backlog/decisoes.yaml` (formato e numeração A2), mestre e diário
(status e notas), `knowledge/INDEX.md` e `knowledge/ROADMAP.md`
(fila e paridade). Lacuna procurada e não encontrada: roteiro
agrupado dos apps com o token da VTX-305, criado neste pacote.
Nenhuma conta, credencial, permissão, custo ou publicação criados;
nenhum segredo lido.

## Reconciliação independente com a main (watchdog 07:05)

A branch foi reconstruída sobre a main `dc100006010facc03ace2b1758be6c5fc05e9a93`, preservando em união sem reversão os registros desta parcial e as alterações já mescladas do PR #828: VTX-252 no mestre/diário, evidência VTX-252, INDEX e frequência. A VTX-292 e a VTX-227 permanecem em andamento; o ROADMAP não foi alterado porque nenhum status, título ou entregável mudou. A colisão A2 foi reconferida: PR #829 segue aberto e não mesclado, portanto este PR conserva A2-2026-013; se #829 mesclar primeiro, o revisor corretor renumerará esta decisão para o próximo número livre em todas as superfícies. Declaração de reuso: reaproveitados o mestre, diário, INDEX e frequência da main, a evidência do PR #828 e os artefatos desta parcial; nenhum conteúdo de outro PR foi alterado.

## Reconciliação independente com a main (watchdog 07:50)

Main reconferida em `559d6c7351e68ed3f5ea82587d5873002d1b3ccc`. O PR #829 já está mesclado e sua decisão foi renumerada para A2-2026-014; esta parcial conserva A2-2026-013, vinculada à VTX-292, sem colisão. A branch foi reconstruída sobre a main atual por união sem reversão: preservados VTX-251 e sua decisão A2-2026-014, evidência e atualização normativa de backup/restauração; reintegrados o diário VTX-292/VTX-227, a decisão A2-2026-013, o roteiro e esta evidência; INDEX e frequência mantidos em união. ROADMAP não alterado: status, título e entregável não mudaram; paridade segue no gate do gerador oficial. Reuso: mestre, diário, decisão A2-014, evidência VTX-251, conhecimento de backup/restauração, INDEX e frequência da main; contrato de contas de serviço, roteiro e evidência da parcial. Registro de frequência do revisor acrescentado. Nenhum outro PR foi modificado; nenhum App foi criado, A2 executada, permissão, custo, publicação ou segredo alterado.

## Reconciliação independente com a main (watchdog 08:20)

Main reconferida em `2f1ba5b05a4c045f86b1c815573c71f680c45220`, posterior à sincronização anterior e contendo os merges concorrentes já presentes na linha principal. Branch reconstruída sobre essa main em união sem reversão: os registros de VTX-160 e das demais parciais já mescladas foram preservados; VTX-292 e VTX-227 foram reintegradas ao diário, A2-2026-013 foi adicionada sem colisão (A2-2026-014 permanece vinculada à VTX-251 e A2-2026-015 à VTX-282), e o roteiro agrupado e esta evidência foram reaplicados. O INDEX da main já continha o link desta evidência e foi preservado sem duplicação. ROADMAP não foi editado manualmente; o gate de qualidade verifica a paridade com o gerador oficial.

Diagnóstico do CI da HEAD anterior `0401605432fb23ae945006451b5f2dcff60792c0`: `unittest` e `ci-required` falharam porque a linha de frequência do revisor usava `tarefa: VTX-292/VTX-227`, fora do padrão de identificador único do esquema. O registro foi corrigido para `VTX-292`; VTX-227 permanece documentada como tarefa associada no backlog/evidência. O valor de CI no registro histórico de 07:50 foi normalizado para `desconhecido` (a execução ainda estava pendente naquele momento), e esta rodada 08:20 registra o resultado vermelho observado, sem alterar código ou testes.

Declaração de reuso: reaproveitados o diário e as decisões A2-2026-014/A2-2026-015 da main, as evidências e registros de frequência concorrentes; mantidos o roteiro, a evidência e a decisão A2-2026-013 desta parcial. Nenhum arquivo de #832, #831, #825 ou #821 foi editado diretamente; nenhum outro PR foi alterado. Sem criação de App, execução de A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa. A parcial nomeada e a etiqueta `precisa do Samuel` permanecem; pendência manual: Samuel criar os dois GitHub Apps e o token da VTX-305 conforme o roteiro agrupado.

## Reconciliação independente com a main pós-#832

A main foi novamente reconferida em `8ae4fe08eba9d97cbd5693c2b57fc60d5ea8bc2f`, após o merge do PR #832 (VTX-187). A branch desta parcial foi reconstruída sobre esse commit em união sem reversão. Foram preservados os artefatos de migração e limpeza documental de #832, os registros de backlog e frequência adicionados nessa integração, e as atualizações do INDEX; reintegrados apenas os registros VTX-292/VTX-227, a decisão A2-2026-013, o roteiro agrupado e esta evidência. O link desta evidência foi reinserido no INDEX porque não estava presente na versão pós-#832. A2-2026-014 (VTX-251) e A2-2026-015 (VTX-282) foram preservadas; #829, #831 e #832 seguem mesclados e não foram alterados. ROADMAP permaneceu exatamente como veio da main, sem edição manual; o gerador oficial continua sendo verificado pelo gate de qualidade.

A correção da frequência permanece restrita ao registro deste PR: identificador de tarefa único `VTX-292` (VTX-227 permanece associado na evidência e no backlog), CI histórico 07:50 como `desconhecido`, e execução 08:20 como `vermelho` no momento observado. Nenhum código ou teste foi alterado. Reuso: diário, decisões, evidências, INDEX, frequência e alterações de #832 reaproveitados; roteiro e decisão A2-2026-013 desta parcial reintegrados. Nenhum PR paralelo foi editado; sem criação de App, execução de A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa. Parcial nomeada e etiqueta `precisa do Samuel` preservadas; passo manual pendente continua sendo Samuel criar os dois GitHub Apps e o token da VTX-305 pelo roteiro agrupado.

## Reconciliação independente com a main pós-#825

A main foi reconferida em `c17e054d3dcdeff9c4fe591248f09513cb3293b8`, após o merge do PR #825 (VTX-162), posterior aos merges #832 (VTX-187), #831 (VTX-282), #819 e #829. A branch foi reconstruída sobre esse commit por união sem reversão: preservados os novos registros de VTX-162 no diário, manifesto/evidência, INDEX, conhecimento, testes e frequência; reintegrados apenas os registros VTX-292/VTX-227, A2-2026-013, roteiro e evidência desta parcial. A2-2026-014 (VTX-251) e A2-2026-015 (VTX-282) permanecem preservadas. O INDEX da main não continha a entrada desta evidência, portanto o link foi reinserido uma única vez. ROADMAP mantido como veio da main, sem edição manual; gate de qualidade verifica o gerador oficial.

A correção de frequência permanece: o registro 07:50 usa tarefa única `VTX-292` e CI `desconhecido` (estado ainda pendente àquela hora); o registro 08:20 usa tarefa `VTX-292` e CI `vermelho` (falha observada na HEAD anterior). VTX-227 continua associada no backlog/evidência, sem criar tarefa composta inválida no esquema. Nenhum código ou teste foi alterado. Reuso: diário, decisões, evidências, INDEX, frequência e alterações de #825/#832 da main preservados; roteiro e decisão A2-2026-013 reintegrados. Nenhum PR paralelo foi editado; sem criação de App, execução de A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa. Parcial nomeada e etiqueta `precisa do Samuel` preservadas; pendência manual: Samuel criar os dois GitHub Apps e o token da VTX-305 pelo roteiro agrupado.

## Reconciliação independente com a main pós-#834 (watchdog 09:20)

Main reconferida pela API em `4c96a79220e86b69e1d38dd9b4878bec62109e41`, após o merge #834. A branch desta parcial foi reconstruída sobre essa main em união sem reversão: preservados integralmente os registros de #834 nas superfícies compartilhadas (mestre, decisões, frequência e INDEX); reintegrados somente os registros VTX-292/VTX-227, a decisão A2-2026-013, a evidência e o roteiro agrupado desta parcial. A2-2026-014 (VTX-251) e A2-2026-015 (VTX-282) permanecem na ordem e sem duplicação. A evidência e o roteiro haviam sido removidos da main; foram restaurados porque a parcial continua ativa e o INDEX aponta para eles. Os PRs #833 e #821 não foram alterados; #834 foi somente incorporado como base, sem reescrever seus arquivos.

Frequência em união: preservados todos os registros existentes da main, reintegrados os dois registros anteriores do revisor (07:50 e 08:20) e acrescentado o registro 09:20 com identificador único de tarefa `VTX-292`; VTX-227 permanece associada no backlog/evidência, sem violar o esquema de frequência. Declaração de reuso: reaproveitados mestre, decisões A2-014/A2-015, diário, frequência e INDEX da main pós-#834; reutilizados roteiro, decisão A2-013 e evidência da parcial. ROADMAP não editado manualmente porque status, título e entregável não mudaram; o gate de qualidade valida a paridade do gerador oficial. Nenhum código/teste alterado; nenhum App criado, A2 executada, custo, publicação, segredo, dado real/pessoal ou mudança administrativa. Parcial nomeada e status `em andamento` preservados; etiqueta `precisa do Samuel` mantida. Pendência manual: Samuel criar os dois GitHub Apps e o token da VTX-305 conforme o roteiro agrupado.

## Reconciliação independente com a main pós-#835 (watchdog 09:50)

Main reconferida pela API em `15ef5a686db9a1792573c9b1faa5276993247a36`, merge do PR #835 (VTX-062). A branch desta parcial foi reconstruída sobre essa main por união sem reversão. Preservados integralmente os registros do #835 no mestre, diário, INDEX e frequência; reintegrados somente os registros VTX-292/VTX-227 no diário, a decisão A2-2026-013, esta evidência e o roteiro agrupado. A2-2026-014 (VTX-251) e A2-2026-015 (VTX-282) permanecem intactas e na numeração correta. A evidência e o roteiro não existiam na main pós-#835 e foram restaurados porque a parcial continua ativa; o INDEX recebeu uma única entrada para esta evidência/roteiro.

Frequência em união: main pós-#835 preservada, reintegrados os três registros ausentes desta parcial (07:50, 08:20 e 09:20) e acrescentado o registro 09:50; total de 635 registros com IDs únicos, sem reversão de registros concorrentes. O CI 22/22 verde da HEAD anterior `13cfb57e5f116fbdb342367282a2526acd05a6e1` não foi tratado como evidência para esta nova base; esta HEAD sincronizada aguarda a execução integral dos workflows. ROADMAP não foi editado manualmente porque status, título e entregável das duas tarefas permanecem inalterados; o gate verifica a paridade do gerador oficial.

Declaração de reuso: reaproveitados o mestre, diário, decisões A2-014/A2-015, INDEX e frequência da main pós-#835; restaurados o roteiro, a evidência e A2-013 desta parcial; reutilizadas as três entradas de frequência anteriores do revisor e o esquema de frequência. Nenhum arquivo de #835 ou #821 foi reescrito fora da união necessária nas superfícies compartilhadas; nenhum outro PR foi alterado. Nenhum código/teste foi modificado; nenhum App criado, A2 executada, custo, publicação, segredo, dado real/pessoal ou mudança administrativa. Parcial nomeada e etiqueta `precisa do Samuel` preservadas. Pendência manual continua sendo Samuel criar os dois GitHub Apps e o token da VTX-305 pelo roteiro agrupado.

## Revisão independente Devi pós-#833 (2026-12-19 10:26)

HEAD `6f7a5ab1cca318861a42833967adccde2a8ef220` reconfirmada pela
API: PR aberto, sem veredito válido, CI integral 22/22 verde nessa
HEAD, etiqueta `precisa do Samuel` presente e A2-2026-013 livre na
main (A2-2026-014 da VTX-251 e A2-2026-015 da VTX-282 já mescladas,
com 013 reservada a este PR). A main avançou só com o merge do
PR #833 (VTX-030/VTX-302) desde a base; esta revisão sincronizou em
união sem reversão diário, INDEX e frequência (641 registros, IDs
únicos), preservando integralmente os registros do #833.

Correção do revisor: o corpo do PR afirmava notas reconciliadas no
mestre, mas `backlog/projeto.yaml` não trazia a decisão; as notas da
VTX-292 e da VTX-227 foram acrescentadas no mestre e o campo
`decisoes_a2: [A2-2026-013]` na VTX-292, mantendo as duas em
andamento. ROADMAP não editado manualmente: status, título e
entregável inalterados; o gate verifica a paridade do gerador.

Declaração de reuso do revisor: reaproveitados mestre, diário,
decisões, evidência, roteiro, INDEX e frequência da main e da branch;
nenhuma lacuna nova além da pendência nomeada. Nenhum app criado,
A2 executada, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa. Parcial nomeada preservada; pendência manual
segue Samuel criar os dois GitHub Apps e o token da VTX-305 pelo
roteiro agrupado.
