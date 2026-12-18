# VTX-147 — pares específicos de opções do mountinfo (18/12/2026)

## Estado e base

Follow-up da parcial nomeada VTX-147 após o PR #768 incorporado
(merge `78fc93c01f72d161b3c360f7e704241ddb957d06`, sem PR
aberto da tarefa; pacote sincronizado em união sobre a main
`1855947f47317d4145220477b2f956ea22c420f8` do merge do
PR #762, que avançou durante a produção tocando só mestre,
diário e frequência compartilhados).
Produtor Devi, rodada watchdog das 05:20 de 2026-12-18
(America/Sao_Paulo), pacote inteiro antes do PR, só com dado
sintético. As variantes registradas antes — opção contraditória
com valor (`rw,ro=x`, `ro,rw=x`) e valor com controle cru/CR —
foram reconfirmadas recusadas nos dois campos na main atual,
sem regressão; o follow-up nomeado restante era o par
contraditório de sistema de arquivos específico.

## Lacuna reproduzida

Em `scripts/sandbox_agente.py`, `_pontos_de_montagem()` /
`opcoes_validas()`, sondagem sintética na main: par contraditório
de sistema de arquivos específico no mesmo campo ainda passava
como mountinfo do kernel, em opções e em super-opções —
`discard,nodiscard`, `discard=async,nodiscard`,
`nodiscard,discard=sync`, `barrier,nobarrier`,
`barrier=1,nobarrier`, `barrier=0,nobarrier`, `hard,soft` e
`soft,hard`. O mesmo mecanismo aceitava flag específica com
valor (`hard=x`, `soft=x`, `nodiscard=x`, `nobarrier=x`) e em
caixa alta (`DISCARD,NODISCARD`, `Discard,Nodiscard`,
`HARD,SOFT`). O ponto de montagem continuava detectado (opções
não decidem o ponto), mas campo forjado passava como forma do
kernel.

## Correção fail-closed, sem sobrebloquear mountinfo real

No mesmo `opcoes_validas()`, valendo para opções e
super-opções, sem segundo parser:

1. pares contraditórios de sistema de arquivos específico
   recusam no mesmo campo, inclusive o lado com valor do mesmo
   estado (`discard=async` com `nodiscard`, `barrier=1` com
   `nobarrier`, `compress=zstd`/`compress-force=zstd` com
   `nocompress`, `space_cache=v2` com `nospace_cache`,
   `uuid=on` com `nouuid`, `dax=always` com `nodax`), além dos
   pares de ext4/xfs/btrfs/f2fs/NFS/CIFS/FUSE/Ceph/vfat/ntfs3/
   iso9660/JFS/ReiserFS/overlay/tmpfs/9p/autofs/cgroup já
   enumerados no código (`ssd/nossd`, `quota/noquota` e cada
   tipo de quota com `noquota`, `inode32/inode64`,
   `delalloc/nodelalloc`, `bg/fg`, `tcp/udp`, `lock/nolock`,
   `ac/noac`, `fsc/nofsc`, `serverino/noserverino`,
   `sync/nosync`, `gc_merge/nogc_merge`,
   `inline_data/noinline_data`, `async_read/sync_read`,
   `dcache/nodcache`, `flush/noflush`, `case/nocase`,
   `rock/norock`, `tail/notail`, `direct/indirect`,
   `fsync/nofsync`, `swap/noswap`, `loose/fscache`,
   `volatile/novolatile`, `xattr/noxattr` e afins);
2. eixo de sinônimos do mesmo estado emite no máximo uma forma
   por campo: `user_xattr/nouser_xattr/userxattr/nouserxattr`,
   `grpid/nogrpid/bsdgroups/sysvgroups`, `mand/nomand/forcemand`,
   `acl/noacl/posixacl/noposixacl`, `usrquota/uquota`,
   `grpquota/gquota`, `prjquota/pquota`, além dos eixos atime e
   de propagação já existentes;
3. flag específica sem valor com valor (`hard=x`,
   `nodiscard=x`, `ssd=x`) ou em caixa alta (`DISCARD`,
   `Hard`) recusa; chave com valor legítimo em algum sistema
   (`discard=async`, `barrier=1`, `compress=zstd`,
   `space_cache=v2`, `uuid=on`, `dax=always`, `data=ordered`,
   `errors=remount-ro`, `context=...`) não é bloqueada por
   levar valor, só pelo par ou pela caixa (`DATA=ordered`,
   `Errors=remount-ro`, `VERS=4.2` recusam; a grafia mista
   legítima `dotsOK` do vfat fica fora de propósito);
4. sinônimo NFS de chave distinta recusa: `vers=` ao lado de
   `nfsvers=` e flag `tcp`/`udp` ao lado de `proto=`
   (`proto=tcp,udp` contraditório, `proto=tcp,tcp` duplicado).

Sem sobrebloqueio, seguem aceitos: um lado só de cada par
(`discard`, `nodiscard`, `discard=async`, `barrier`,
`nobarrier`, `barrier=1`, `hard`, `soft`), coexistências reais
(`ssd,ssd_spread,space_cache=v2,compress=zstd:3,discard=async`,
`usrquota,grpquota,prjquota`, `attr2,inode64,noquota`,
NFS `vers=4.2,hard,proto=tcp,local_lock=none`, CIFS
`vers=3.0,soft,cache=strict`, f2fs `compress_extension` com
`nocompress_extension`, overlay
`uuid=on,metacopy=on,index=on,xino=auto,redirect_dir=on`,
vfat `dotsOK,utf8,shortname=mixed`, tmpfs
`size,nr_inodes,mode,inode64`, proc `hidepid,subset`, devpts
`gid,mode,ptmxmode`, cgroup2 `nsdelegate,memory_recursiveprot`,
bind remount com divergência entre campos) e o mountinfo real
do ambiente. Nenhuma fixture usa mountinfo, caminho, usuário ou
conteúdo real; servidor e dispositivo das regressões são
sintéticos.

## Verificação

- Sondagem local sintética na main: os pares e variantes acima
  eram aceitos nos dois campos; após a correção, 49 formas
  forjadas representativas recusam nos dois campos, 37 formas
  legítimas representativas seguem aceitas nos dois campos e o
  mountinfo real do ambiente segue aceito. `rw,ro=x`,
  `ro,rw=x` e controle cru/CR em valor reconfirmados recusados
  (já fechados no PR #768).
- Suíte local do arquivo: 16/16 testes verdes em árvore
  simulada (só `scripts/` e `tests/` buscados pela API);
  `ruff` indisponível local, declarado — lint vale pelo CI na
  HEAD final exata. Suíte completa do repositório não rodou
  local (árvore parcial); vale o CI integral na HEAD exata.
- ROADMAP não editado manualmente: status não muda; paridade
  pelo gate `qualidade` do CI.

## Revisão independente (rodada das 05:20)

Revisor corretor independente sobre a HEAD despachada
`dfb68289eeb97f2c76d92bee9e05e8dc26a43ce9` (0 comentários,
0 reviews; nenhum achado do revisor dedicado do ChatGPT para
reconciliar). CI dessa HEAD vermelho só em `lint-markdown`
(MD018: linha da evidência começando com o número do PR) e
`ci-required`; corrigido nesta revisão. A main avançou para
`fe294d3cd425bef1d7147e614de50677c8e1f910` (merge do
PR #769, depois `9df34f40851fa248125a49afbc233c5bc16e7cd3`
do merge do PR #754) durante a revisão: sincronização em
união sem reversão sobre a main final (mestre só a linha
VTX-147, diário uma entrada `em andamento`, frequência em
união com IDs únicos, arquivos dos PRs #769/#754
preservados).

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu ainda aceitos e fechou no mesmo
`opcoes_validas()`: lado de par que só estava no par com
valor (`load=x`, `quota=x`, `swap=x` e afins), pares
específicos restantes (`largeio/nolargeio` e `ikeep/noikeep`
do XFS, `sign/nosign` do CIFS, `wsync/nowsync`,
`filestreams/nofilestreams`), sinônimo do mesmo estado
(`disable_roll_forward` com `norecovery` do F2FS, `noquota`
com `uqnoenforce`/`gqnoenforce`/`pqnoenforce` do XFS), flag
específica com valor fora da lista (`sign=x`, `allow_root=x`,
`forcedirectio=x`, `mapposix=x`, `nologreplay=x` e afins),
sinônimo NFS `proto=rdma` com `rdma` e `mountproto=` com
flag `tcp`/`udp`/`rdma`, `actimeo=` ao lado de tempo
individual (`acregmin` e afins) e caixa alta em
`MINORVERSION=`/`MOUNTADDR=`. Sem sobrebloqueio: um lado só
de cada par novo, `usrquota` com `uqnoenforce`, NFS
`proto=rdma,minorversion=1,mountaddr=...` e `actimeo=`
sozinho ou tempos individuais, FUSE `allow_root`, btrfs
`nologreplay` com `subvol`/`subvolid` e o mountinfo real do
ambiente seguem aceitos — a sondagem no mountinfo real
pegou `fsync=volatile` do overlay como valor legítimo, então
`fsync` entrou como chave com valor (par `fsync/nofsync`
preservado), não como flag sem valor. Regressões sintéticas
no mesmo arquivo; suíte 16/16 local em árvore simulada,
`py_compile` ok, `ruff` indisponível local declarado (lint
pelo CI), suíte completa não rodou local. Declaração de
reuso do revisor: mesma skill, conector, guia, evidência,
script e suíte do produtor acima, sem template aplicável e
sem segundo validador.

## Revisão independente (rodada das 06:50)

Revisor corretor independente sobre a HEAD despachada
`a1893324908bbfcfcd8f3e867834118be1c1bac3` (CI integral
23/23 verde nessa HEAD, 1 comentário e 0 reviews): o parecer
favorável do revisor dedicado 2 do ChatGPT (comentário 7836376645,
parcial nomeada, bloqueio só de divergência da main) foi reconciliado sem duplicar veredito; revisores
anteriores interrompidos não tiveram efeito no PR. A main
avançou para `8fab22f791b80d0878bc7c99c958bf14fe83fbf3`
(merge do PR #771, após o #757) e a branch estava atrás, com
mergeabilidade suja: sincronização em união sem reversão
sobre essa main (mestre só a linha VTX-147, diário uma
entrada `em andamento`, frequência em união com IDs únicos,
arquivos dos PRs #757/#761/#771 preservados, ROADMAP fora do
diff/paridade no gate `qualidade`, modos 100644).

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu ainda aceitos nos dois campos e fechou
no mesmo `opcoes_validas()`: pares específicos restantes
(`orphan_file/noorphan_file` do ext4, `localio/nolocalio` do
NFS, `rwpidforward/norwpidforward` e `mfsymlinks/sfu` do
CIFS — esquema de symlink é estado único —,
`data_flush/nodata_flush` do F2FS), sinônimo `quota` ao lado
do tipo de quota (`usrquota`/`grpquota`/`prjquota` e formas
`uquota`/`gquota`/`pquota`; o kernel emite o tipo, nunca
`quota` junto dele), flag nova com valor ou caixa alta
(`orphan_file=x`, `localio=x`, `LOCALIO`, `Orphan_File`) e
chave FUSE com valor em caixa alta (`FSNAME=`, `SUBTYPE=`).
Sem sobrebloqueio: um lado só de cada par novo
(`orphan_file` com `usrquota,grpquota`, NFS `localio`, CIFS
`norwpidforward,mfsymlinks`, F2FS `nodata_flush`), FUSE
`fsname=`/`subtype=` em caixa baixa e o mountinfo real do
ambiente seguem aceitos. Regressões sintéticas no mesmo
arquivo; suíte do arquivo local em árvore simulada e
`py_compile` declarados no veredito, `ruff` indisponível
local declarado (lint pelo CI), suíte completa não rodou
local. Declaração de reuso do revisor: mesma skill,
conector, guia, evidência, script e suíte acima, sem
template aplicável e sem segundo validador; lacuna
procurada e não encontrada: catálogo canônico de opções por
sistema de arquivos na knowledge.

## Reconciliação de estado

- Mestre `backlog/projeto.yaml`: VTX-147 preservada como
  `em andamento`, nota com este follow-up, pendências
  anteriores inalteradas.
- Diário `backlog/2026-12-18.yaml`: continuação na mesma
  entrada `em andamento`, sem segunda entrada nem mudança de
  status.
- Frequência: registros do produtor
  (`2026-12-18-vtx-147-produtor-pares-especificos`), do
  revisor da rodada das 05:20
  (`2026-12-18-vtx-147-revisor-770-rodada-0520`) e do revisor
  da rodada das 06:50
  (`2026-12-18-vtx-147-revisor-770-rodada-0650`) em
  `registro/frequencia-acesso/2026-12.jsonl`, em união sobre a
  main pós-PR #771, 352 registros com IDs únicos. Registra arquivos consultados ou reutilizados,
  não usuários nem tráfego.
- Guia `knowledge/seguranca/sandbox-codigo-ia.md` (§4) e INDEX
  atualizados com a regra.
- ROADMAP não editado diretamente.

## Declaração de reuso

Skills consultadas e úteis: `github_official_change`
(`~/workspace/custom-skills/github_official_change/SKILL.md`,
pacote inteiro, parcial nomeada, evidência e frequência) e o
conector `custom.github-vtx`
(`~/workspace/custom-connectors/custom.github-vtx/CONNECTOR.md`,
escrita só pela API do helper, sem cartão). Knowledge
reutilizada: guia `knowledge/seguranca/sandbox-codigo-ia.md`
(§4, regra do mountinfo), evidência do PR #768
(`docs/evidencias/vtx-147-opcoes-controle-2026-12-18.md`,
follow-up nomeado e limites) e INDEX. Scripts reutilizados:
`scripts/sandbox_agente.py` como fonte canônica corrigida
(mesmo `opcoes_validas()`, sem segundo parser),
`scripts/sandbox_codigo.py` como dependência da suíte e o
helper do conector para ler/escrever pela API. Testes
reutilizados: `tests/test_sandbox_agente.py` como suíte
canônica das regressões sintéticas. Templates: nenhum template
do repositório se aplicava a esta correção; nenhum foi criado.
Lacunas procuradas e não encontradas: catálogo canônico de
opções de montagem por sistema de arquivos na knowledge (a
lista foi construída no próprio validador, agrupada e
comentada, sem copiar código externo) e `ruff` local
indisponível (declarado; lint pelo CI). Nenhuma dependência,
ferramenta, fixture real ou segundo validador foi criado.

## Parcial nomeada e limites de Samuel

VTX-147 continua **em andamento** (parcial nomeada, não
concluída). Permanecem inalteradas, sob responsabilidade de
Samuel: imagem aprovada para o host; agente real (não
sintético) em worktree descartável com essa imagem; imposição
no runtime Cursor/VS Code, vinculada à VTX-279. Follow-up
nomeado fora desta HEAD, sem esconder montagem: sinônimo de
valor de eixo ainda leniente quando sozinho ou em chave não
enumerada (ex.: `cache=` do CIFS
ao lado de `directio`, chave específica fora da lista
enumerada, `allow_other` com `allow_root` do FUSE,
`rescue=` com `nologreplay` do btrfs, domínio de valor de
chave com valor como `fsync=x`/`case=x`) — opções não
decidem o ponto de montagem. Esta
rodada não executou A2, publicação, custo, pull, uso de
segredo, dados reais/pessoais, agente real ou mudança
administrativa. Produtor não revisa nem mescla o próprio PR;
correção, veredito e merge são do revisor independente.
