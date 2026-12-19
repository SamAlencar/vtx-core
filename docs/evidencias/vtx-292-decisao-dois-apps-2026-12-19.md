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
