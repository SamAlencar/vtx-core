# VTX-251 — endurecimento fail-closed do monitoramento, retenção e manifesto (parcial nomeada, 2026-12-17)

Base: `main` `fc6818bb`. Reverificação: mestre `em andamento`, entregável
`knowledge/operacao/backup-e-restauracao.md + script de espelho + registro de
ensaio`, aceite "restauração completa documentada, com data, ativo,
integridade, tempo medido, desvios e evidência sanitizada", diário
2026-12-17 com uma entrada `em andamento` e ROADMAP listando a tarefa. Já
mesclados: espelho + bundle + restauração validada, métricas RPO/RTO
observadas, retenção GFS da classe A, ensaio local de restauração após perda
simulada e monitoramento de falhas/defasagem com inventário fora do Git
(`docs/evidencias/vtx-251-monitoramento-inventario-2026-12-17.md`). Sem
duplicar os PRs #674/#675 em revisão, as frentes ChatGPT VTX-285/292 nem os
produtores VTX-261/081 desta rodada.

## Declaração de reuso

- Reusado sem troca de formato: `scripts/backup.py` (manifesto, espelho,
  bundle, relatório JSON, retenção GFS, `--verificar`), o padrão de nome
  datado de bundle/relatório e os alertas já existentes do monitoramento.
- Reusado: `knowledge/operacao/backup-e-restauracao.md` (classes A–E,
  monitoramento, retenção) e a fixture sintética de `tests/test_backup.py`.
- Novo: campo `bundle_sha256` no relatório, conferência de consistência
  carimbo do nome × campos, JSON estrito do relatório, instante canônico,
  link simbólico fora do conjunto de snapshots e manifesto endurecido, tudo
  no mesmo script. Nenhuma dependência nova (só `hashlib`/`hmac` da stdlib).

## Lacunas reproduzidas só com sintético (antes da correção)

Sondagem adversarial sobre o script da `main`, destino e relatório
sintéticos descartáveis:

1. Relatório e bundle antigos no carimbo do nome do arquivo (200 h) com
   `executado_em`/`snapshot_em` recentes: `saudavel=true` — a idade vinha do
   campo forjável do JSON, não do arquivo.
2. Chave JSON duplicada no relatório (`"status": "falha"` escondido atrás de
   `"status": "ok"`, idem `executado_em` antigo atrás do recente):
   `saudavel=true`.
3. Instante não canônico (`2026-12-17`, `20261217T100000+00:00`, com espaço
   ou sem fuso) aceito como prova de idade.
4. Bundle substituído por zeros do mesmo tamanho, bundle como link
   simbólico para fora do destino e `bundle_bytes` não inteiro (`16.0`):
   `saudavel=true` — tamanho sozinho não prova integridade nem presença.
5. Retenção aplicada com link simbólico pendurado como snapshot mais
   recente: apagou os dois bundles reais antigos e manteve só o link.
6. Manifesto aceitava nome duplicado só por caixa (`Teste`/`teste`, que
   colidem em sistema de arquivos insensível a caixa) e opção disfarçada de
   origem (`-oProxyCommand=...@host:path`, `ssh://-oProxyCommand=...@host/`,
   `git@host:-...`), `file://host/...` remoto, porta inválida e espaço na
   URL.

## Correção (fail-closed, mesmo script)

- `espelhar()` grava `bundle_sha256`; `--verificar` confere o hash do
  conteúdo atual (`bundle_hash_divergente`) e alerta `bundle_sem_hash`
  quando o relatório não tem hash — relatório gravado antes deste campo
  alerta até a próxima execução do backup, em vez de declarar saúde sem
  prova de integridade.
- Consistência nome × campos: `snapshot_em` divergente do carimbo do nome
  do bundle alerta `snapshot_inconsistente` e a idade usa o carimbo mais
  antigo; `executado_em` divergente do carimbo do nome do relatório alerta
  `relatorio_inconsistente`.
- Relatório lido com JSON estrito: chave duplicada em qualquer nível e
  constante `NaN`/`Infinity` viram `relatorio_ilegivel`, sem ecoar
  chave/valor; instante só no formato canônico que o script grava (ISO com
  fuso), senão `relatorio_ilegivel`/`snapshot_sem_data`.
- Relatório ou bundle como link simbólico alertam
  (`relatorio_link_simbolico`/`bundle_link_simbolico`); `bundle_bytes` só
  inteiro positivo igual ao tamanho real. Espelho como link simbólico e
  snapshot pré-existente no destino são recusados na escrita.
- Retenção: link simbólico (inclusive pendurado) ou não-arquivo não conta
  como snapshot reconhecido — é preservado e listado em
  `nao_reconhecidos_preservados`, nunca é o "mais recente" que autoriza
  apagar bundles reais.
- Manifesto: duplicidade por caixa recusada; usuário/caminho começando com
  `-`, porta inválida, `file://` com host remoto e espaço/barra invertida
  fora de caminho local recusados. Caminho local absoluto com espaço segue
  aceito.
- Correção do revisor independente (sondagem sintética sobre a HEAD
  despachada): host começando com `-` ainda passava como opção disfarçada
  (`git@-oProxyCommand=...:path`, `ssh://git@-oProxyCommand=.../path`),
  URL com esquema e porta casava com o padrão SCP e escapava da validação
  (`ssh://git@host:99999/path.git` e porta 0 aceitos), `file://` com
  usuário passava e carimbo do nome do relatório até 59 min no futuro, com
  `executado_em` recente, declarava saúde. Fechados no mesmo script:
  host com `-` recusado nas formas SCP e URL, forma SCP só sem esquema
  (usuário/host sem `/`), porta 0 recusada, `file://` sem usuário/senha e
  futuro/idade do relatório por campo × carimbo do nome (futuro por
  qualquer um, idade pelo mais antigo), com regressões em
  `tests/test_backup.py` (24/24 local pelo revisor; ruff indisponível
  local, lint no CI da HEAD final).

## Evidência real (ensaio local descartável, dados sintéticos)

Origem Git local sintética, manifesto de 1 repositório, destino temporário,
pela CLI do script corrigido:

1. Backup: saída 0, `status=ok`, snapshot
   `sintetico-20261217T135411.593537Z.bundle`, 289 bytes, 1 ref,
   `bundle_sha256` começando `fd88b78007f178a1`.
2. `--verificar` com manifesto: `saudavel=true`, saída 0.
3. Bundle adulterado para zeros mantendo o tamanho: `--verificar` saída 1,
   `saudavel=false`, alerta `bundle_hash_divergente`.

## Testes

`tests/test_backup.py`: 4 testes novos do produtor e 1 do revisor (evidência inconsistente/duplicada/
não canônica; bundle sem integridade real — zeros mesmo tamanho, sem hash,
tamanho não inteiro, link; retenção com link pendurado; manifesto com caixa
duplicada e opção injetada) e asserção do `bundle_sha256` no teste de
snapshot — 23/23 no arquivo, executados localmente com
`python3 -m unittest`. Ruff não está instalado no ambiente do produtor
(declarado; lint do CI confere na HEAD do PR). Suíte completa não executada
localmente (sem clone completo); CI integral na HEAD exata. ROADMAP sem
diff esperado (status, título e entregável inalterados), paridade do
gerador a conferir no gate de qualidade.

## Pendências nomeadas (VTX-251 segue em andamento, não concluída)

- Manifesto real e destino externo independente já disponível para a
  primeira execução operacional e restauração completa documentada com
  desvios (dono: Samuel; decisão registrada é espelho privado gratuito, sem
  custo novo — criar repositório/conta ou mudar visibilidade é dele;
  destino com custo é A2).
- Metas de RPO/RTO por classe e validação da frequência/retenção em
  operação (dono: Samuel, após ensaio representativo).
- Ativação das classes B–E com evidência própria (exportação de
  colaboração, inventário de nomes de secrets na conta, LFS se existir,
  bases/dados de clientes), sem custo/conta/dado pessoal sem decisão dele.

Sem A2 executada, custo, conta, publicação, segredo, dado real/pessoal ou
mudança administrativa; só sintético. Produtor não mescla nem revisa o
próprio PR.
