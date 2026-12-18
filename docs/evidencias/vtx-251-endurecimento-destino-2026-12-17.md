# VTX-251 — terceiro endurecimento fail-closed: destino plantado (parcial nomeada, 2026-12-17)

## Estado reverificado

Sobre a `main` `28a43225` do `vtx-core`, com os PRs #723 (VTX-227), #725
(VTX-285), #726 (VTX-081) e #727 (VTX-300) abertos em áreas disjuntas:
mestre `em andamento`, entregável
`knowledge/operacao/backup-e-restauracao.md + script de espelho + registro de ensaio`,
diário de 2026-12-17 com uma entrada `em andamento`, ROADMAP com 37
pendentes listando a tarefa (gerador rodado localmente, saída idêntica à
da `main`) e a decisão A2-2026-002 já fixou espelho privado gratuito.
Pendências com dono Samuel inalteradas: manifesto real, destino externo
independente (criar repositório/conta ou mudar visibilidade é dele),
metas de RPO/RTO por classe, ativação das classes B–E com evidência
própria e restauração operacional completa documentada com desvios.
Nenhuma A2 executada, custo, conta, publicação, segredo, dado real/pessoal
ou mudança administrativa; só sintético.

## Declaração de reuso

- Reaproveitado: `scripts/backup.py` já mesclado (espelho, bundle,
  retenção GFS, `--verificar` com restauração em temporário via
  `_bundle_restauravel`), a fixture de bundle Git real sintético de
  `tests/test_backup.py` e o documento operacional. Nenhuma cópia de
  mecanismo de outra tarefa; a prova de restauração existente passou a
  guardar também o conjunto mantido pela retenção.
- Novo: validação do conjunto mantido na retenção, varredura de link
  simbólico em qualquer profundidade do espelho, perfil permitido da
  config local do espelho (leitura em texto puro, sem invocar o Git),
  recusa de redirecionamento por arquivo regular e conferência de
  cronologia/RPO do relatório contra as próprias datas. Só stdlib
  (`os`/`re`/`datetime` já usados pelo script).

## Sondagem adversarial sintética (antes da correção)

1. Retenção aplicada com um bundle corrompido de nome/carimbo válidos
   como o mais recente, ao lado de um bundle real de 400 dias: o
   corrompido contou como snapshot mantido e o real antigo foi
   **apagado**, restando só lixo que não restaura nada. Link pendurado e
   bundle no futuro já não contavam; conteúdo corrompido contava.
2. Link simbólico aninhado em `refs/heads` do espelho: a atualização
   seguiu o link e escreveu a ref **fora do destino**. Só as entradas de
   topo do espelho eram recusadas.
3. Config local do espelho com chave de comando (`core.sshCommand`,
   `credential.helper`, `include.path`) e arquivos de redirecionamento
   (`commondir`, `objects/info/alternates`) não eram recusados: fora do
   ambiente do produtor (cujo Git sanitiza config local, observado na
   sondagem), o Git executaria/seguiria o plantado na atualização, e
   `alternates` faria o bundle incluir objetos de outro repositório.
4. Relatório com bundle real e hash certo, mas snapshot depois do fim da
   execução registrada, RPO 0 com último dado recuperável de 365 dias
   antes do snapshot e `duracao_total_segundos` inválida: o
   `--verificar` declarava **saudável**.

## Correção (mesmo contrato)

- Retenção: só entra no conjunto mantido quem prova restauração (clone
  espelho + `fsck` em temporário, a mesma prova do `--verificar`); quem
  não prova é preservado como não reconhecido e a seleção GFS é refeita
  sem ele, até o mantido inteiro ser restaurável. O excedente removido
  não precisa provar nada; o custo é proporcional ao conjunto mantido
  (no máximo as janelas GFS). Fixtures de retenção dos testes viraram
  bundle Git real sintético, para continuarem contando como snapshot.
- Espelho: link simbólico em qualquer profundidade recusa antes de
  qualquer operação Git; `commondir`, `config.worktree` e
  `objects/info/alternates`/`http-alternates` recusam; a config local só
  pode ter o perfil que o `clone --mirror` grava (leitura em texto puro,
  linha fora da gramática simples ou chave fora do perfil recusa).
  Autenticação legítima vem do ambiente (SSH agent, Credential Manager
  global, `GIT_SSH_COMMAND`), nunca da config local do espelho —
  registrado no documento operacional.
- `--verificar`: `duracao_total_segundos` precisa ser métrica válida;
  snapshot fora do intervalo da execução registrada
  (`executado_em` − duração até `executado_em`, tolerâncias de 1–2 s)
  alerta `snapshot_fora_da_execucao`; RPO divergente da diferença entre
  as datas declaradas (com o mesmo clamp em zero do produtor, para
  commit datado no futuro não virar falso alerta) ou presente sem último
  dado (e vice-versa) alerta `rpo_inconsistente`. Relatório antigo sem
  `duracao_total_segundos` alerta até a próxima execução gravá-lo, como
  já acontecia com o hash.
- Documento operacional e INDEX atualizados com as regras acima.

## Verificação

- `tests/test_backup.py`: 35/35 locais (4 testes novos: retenção com
  bundle corrompido recente, link aninhado, config executável/
  redirecionamento com 5 variantes, cronologia/RPO forjados com 3
  variantes).
- Ensaio sintético pela CLI: backup com `--aplicar-retencao` saída 0 e
  `--verificar` saudável saída 0, sem alertas.
- Ruff indisponível no ambiente do produtor e suíte completa não
  executada localmente (declarado; CI integral na HEAD exata).
- ROADMAP regenerado pelo gerador localmente, idêntico ao da `main`
  (status, título e entregável inalterados), sem diff esperado.

## Pendências nomeadas (inalteradas)

Dono Samuel: manifesto real e destino externo independente (espelho
privado gratuito já decidido, sem custo novo; criar repositório/conta ou
mudar visibilidade é dele), metas de RPO/RTO por classe, ativação das
classes B–E com evidência própria e restauração operacional completa
documentada com desvios. VTX-251 segue parcial nomeada, não concluída.
Produtor não revisa nem mescla o próprio PR.

## Correção do revisor (CI vermelho na HEAD `5eb6ec7c`)

O CI integral da HEAD sincronizada `5eb6ec7c` (Git 2.56.1 do runner,
run 50201492255) falhou em `unittest`/`ci-required` (20/22): o perfil
por chave recusava `remote.origin.tagopt = --no-tags`, que o próprio
`git clone --mirror` grava no Git atual, quebrando a segunda execução
de `espelhar()` em 2 testes (veredito de mudanças necessárias,
comentário 7827001157). Correção do revisor, sem abrir chave executável
nem de redirecionamento: o perfil passa a conferir chave **e valor**
(`tagopt` só `--no-tags`; sondas de `init` `core.symlinks`/
`ignorecase`/`precomposeunicode`/`hideDotFiles` e extensões
`objectFormat`/`refStorage` só com valores fechados), recusa chave
duplicada (segunda `url`/`fetch`), valor plantado (`fetch` que apaga
ref, `mirror`/`bare` falsos, `tagopt` com outra opção ou sem valor),
obrigatória ausente (`core.bare`, `remote.origin.url`/`fetch`/
`mirror`) e comando/redirecionamento (`core.worktree`,
`extensions.worktreeConfig`, `remote.origin.uploadpack`/`promisor`,
`includeIf`); o diagnóstico nomeia a chave recusada, nunca o valor.
Regressão sintética nova em `tests/test_backup.py` (perfil completo do
Git atual aceito na segunda execução; 16 variantes recusadas).
Sincronização em união sem reversão sobre a `main` `af2d944d`
(merges #730/#729/#732/#723/#728/#734 preservados em mestre/diário/INDEX/
frequência), frequência do revisor registrada. Verificação: CI
integral na HEAD final exata desta correção (ruff e suíte completa no
CI, como declarado pelo produtor). Pendências nomeadas inalteradas,
dono Samuel: manifesto real, destino externo independente, metas de
RPO/RTO por classe, classes B–E e restauração operacional completa.
VTX-251 segue parcial nomeada, não concluída.

## Follow-up da revisão do PR #731 (variantes fora da HEAD mesclada)

O PR #731 foi aprovado e mesclado pelo revisor dedicado na HEAD final
`596d5f5f` (merge `2c2cbc29`); nenhuma sincronização, veredito ou merge
foi duplicado por este revisor. Sondagem adversarial sintética das
variantes do mesmo mecanismo, reproduzidas fora da HEAD mesclada:

1. Bundle **válido de outro repositório** (restaura íntegro, sem commit
   em comum) com nome/carimbo válidos como mais recente autorizava a
   retenção aplicada a apagar o bundle real antigo — só o corrompido
   não contava. Correção no mesmo contrato: a prova de restauração
   devolve também os commits alcançáveis e a retenção confere a
   identidade contra a referência (snapshot recém-criado protegido, ou
   o mais recente); divergente no conjunto mantido é preservado como
   não reconhecido com a seleção refeita sem ele, e divergente válido
   no excedente é preservado em vez de apagado (corrompido continua
   removível). Histórico reescrito sem commit em comum é preservado
   pelo mesmo critério, nunca apagado no escuro.
2. Hook plantado como arquivo regular em `hooks/` do espelho
   (`reference-transaction`) era aceito — só link era recusado; fora de
   ambiente que sanitiza hooks, o Git o executaria na atualização das
   refs. `shallow`/`info/grafts` plantados também só falhavam depois,
   na restauração do bundle já criado. Correção: qualquer entrada em
   `hooks/` que não seja amostra `.sample` do `clone --mirror` recusa
   antes de qualquer operação Git, assim como `shallow`/`info/grafts`.
3. Relatório com bundle real/hash certo e cronologia/RPO consistentes,
   mas `duracao_segundos`/`rto_observado_segundos` ordens de grandeza
   acima de `duracao_total_segundos`, era declarado saudável.
   Correção: duração do item maior que o total, RTO maior que a
   duração do item ou soma das durações maior que o total alertam
   `metricas_inconsistentes` (tolerância de arredondamento de ~1 s).

Regressões sintéticas novas em `tests/test_backup.py` (39/39 locais;
ruff indisponível local declarado, CI integral na HEAD final exata é
do revisor deste follow-up), documento operacional e INDEX alinhados,
mestre/diário uma entrada `em andamento`, frequência do revisor
registrada, ROADMAP sem diff esperado (status, título e entregável
inalterados). Pendências nomeadas inalteradas, dono Samuel: manifesto
real, destino externo independente, metas de RPO/RTO por classe,
classes B–E e restauração operacional completa. VTX-251 segue parcial
nomeada, não concluída. Sem A2 executada, custo, conta, publicação,
segredo, dado real/pessoal ou mudança administrativa; só sintético.
Produtor deste follow-up não revisa nem mescla o próprio PR.

## Follow-up da revisão do PR #742 (variantes fora da HEAD mesclada)

O PR #742 foi aprovado e mesclado pelo revisor dedicado na HEAD final
`86662d9f` (merge `e6e88608`, CI integral verde); nenhuma sincronização,
veredito ou merge foi duplicado por este revisor. Variantes do mesmo
mecanismo reproduzidas só com sintético fora da HEAD mesclada e fechadas
no mesmo contrato: fork plantado compartilhando um commit real (história
própria alcançável fora da referência) contava como snapshot na retenção
— identidade agora exige commits não vazios contidos nos da referência,
no conjunto mantido e no excedente; relatório com
`ultimo_dado_recuperavel_em` dias depois do snapshot e RPO zero era
declarado saudável (o `max(0, ...)` escondia o futuro) — agora alerta
`rpo_inconsistente` além de 1 h de relógio de committer. Regressões nos
mesmos testes sintéticos, documento operacional e INDEX alinhados,
mestre/diário uma entrada `em andamento`, frequência do revisor
registrada, ROADMAP sem diff esperado. Pendências nomeadas inalteradas,
dono Samuel: manifesto real, destino externo independente, metas de
RPO/RTO por classe, classes B–E e restauração operacional completa.
VTX-251 segue parcial nomeada, não concluída. Sem A2 executada, custo,
conta, publicação, segredo, dado real/pessoal ou mudança administrativa;
só sintético. Produtor deste follow-up não revisa nem mescla o próprio PR.
