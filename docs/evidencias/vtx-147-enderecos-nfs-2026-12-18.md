# VTX-147 — validação estrita de endereços NFS no mountinfo (18/12/2026)

## Estado e base

Follow-up da parcial nomeada VTX-147, após os PRs #776 e #783 incorporados. Base de produção: main informada no despacho, `450583583126eece60c3f45e1210a1e822f755fc`; reconciliação inicial pela API confirmou esse commit e nenhum PR aberto da VTX-147. Branch de trabalho criada sobre essa base. Operação exclusivamente pelo conector GitHub, sem clone.

## Lacuna identificada

A validação de `addr=`, `clientaddr=` e `mountaddr=` no mesmo `opcoes_validas()` aceitava uma expressão regular permissiva: IPv4 com octeto acima de 255, IPv6 malformado e grafia numérica Unicode podiam ser tratados como endereço. A forma DNS pontuada já aceita foi preservada.

## Correção e regressões sintéticas

- A validação de IP passa pela biblioteca padrão `ipaddress`, aceitando apenas IPv4/IPv6 válidos.
- Se não for IP, o valor continua aceito como DNS pontuado somente com rótulos ASCII válidos (1–63 caracteres, sem hífen nas bordas e limite total de 253); nomes numéricos pontuados inválidos não recaem como DNS.
- Não foi criado parser paralelo. As três chaves continuam usando o mesmo contrato e a mesma validação do mountinfo.
- Regressões sintéticas acrescentadas a `tests/test_sandbox_agente.py`: IPv4 fora da faixa, IPv6 inválido, dígitos Unicode e controles DNS válidos, além dos IPs v4/v6 já cobertos.
- Não se afirma execução local: a rota foi GitHub-only. Testes, lint, suíte completa e gate de qualidade permanecem a cargo do CI na HEAD final exata.

## Reconciliação e reuso

- Mestre e diário preservam VTX-147 como `em andamento`; nenhuma pendência foi concluída ou removida.
- Frequência do produtor registrada em união, IDs únicos, sem alterar registros anteriores.
- ROADMAP não editado diretamente; status, título e entregável não mudaram. Paridade deve ser conferida pelo gate oficial de qualidade.
- Declaração de reuso: `scripts/sandbox_agente.py` e `tests/test_sandbox_agente.py` foram reutilizados como implementação e contrato canônicos; guia `knowledge/seguranca/sandbox-codigo-ia.md`, INDEX, mestre, diário, esquema e registro de frequência foram consultados/reaproveitados. Nenhuma skill, dependência, ferramenta externa, fixture real ou segundo validador foi criado.

## Parcial nomeada e limites

VTX-147 continua **em andamento**, não concluída. Permanecem inalteradas, sob responsabilidade de Samuel: imagem aprovada para o host; agente real (não sintético) em worktree descartável com essa imagem; imposição no runtime Cursor/VS Code (piloto VTX-279). Esta rodada usou somente valores sintéticos; não executou A2, agente real, publicação, custo, segredo, dado real/pessoal ou mudança administrativa. Produtor não revisa nem mescla o próprio PR. CI integral e revisão independente devem ocorrer na HEAD final exata.

## Correção do revisor corretor independente (rodada das 09:50)

Na HEAD despachada `71b9656b48c2985c8335c030ac3b264c799dfe3d`,
o CI tinha `lint-markdown` vermelho (MD012, linhas em branco
consecutivas no guia §4) e `lint-python` vermelho (RUF001,
dígitos fullwidth literais na regressão do produtor, trocados
por escapes `\uff11`/`\uff12`/`\uff17` sem mudar o caso) e
os demais checks na fila/em
andamento, sem comentários nem reviews. Sondagem limitada só
com sintético reproduziu escapes do mesmo mecanismo ainda
aceitos nessa HEAD e o legítimo `time_offset=-180` recusado:
versão de protocolo só numérica (`vers=999`, `vers=4.9`,
`nfsvers=9`, `mountvers=9`, `minproto=9`, `maxproto=1`),
nível de compressão sem domínio por algoritmo
(`compress=zstd:999`, `zlib:0`, `lzo:3`,
`compress-force=no:3`), endereço com último rótulo numérico
(`addr=exemplo.123`; `addr=999.999.999.999`, `addr=:::`,
`clientaddr=-exemplo.com` e `mountaddr=12345::1` já
recusavam pelo produtor), percentual acima do total
(`size=999%`, `nr_inodes=101%`, `resize=999%`), porta acima
de 16 bits (`port=99999`, `mountport=65536`),
`journal_ioprio=8`, `time_offset=9999`, forma de flag sem
valor de chave enumerada/de nome (`checkpoint`,
`mpol`, `huge`, `fsname`, `subtype`, `aname`, `uname`,
`domain`, `username`, `snapdirname`, `mds_namespace`,
`crush_location`, `usrjquota`, `grpjquota`,
`compress_extension`, `nocompress_extension`) e mesmo
estado em duas chaves (`compress_extension=so` com
`nocompress_extension=so`, `local_lock=none` com a flag
`lock`). Tudo fechado no mesmo `opcoes_validas()`
fail-closed, nos dois campos, sem segundo parser: domínio
NFS/CIFS de `vers=`, NFS de `nfsvers=`, `mountvers=` 1–3,
`minproto=`/`maxproto=` 2–5, `journal_ioprio=` 0–7, nível
`zlib` 1–9 / `zstd` −15..15 / `lzo` e `no` sem nível,
percentual até 100%, porta até 65535, `time_offset=`
−720..840 com sinal e as chaves acima só com valor (forma
ambígua `name`/`device`/`context`/`check` segue fora e
`memory` sem valor também, pois é a flag do controlador
memory do cgroup v1 no mountinfo real de runner — o
`unittest` de uma HEAD intermediária reprovou só nisso e
a forma foi relaxada sem afrouxar o domínio
`memory=normal/low`).
Sem sobrebloqueio: `vers=4.2`, `vers=3.1.1`, `vers=default`,
`compress=zstd:15`, `compress=zstd:-15`, `compress=lzo`,
`addr=servidor.exemplo`, `size=100%`, `port=2049`,
`time_offset=-180`, `iocharset=utf8` com a flag `utf8`,
`checkpoint=disable`, `domain=sintetico` e
`compress_extension=so` com `nocompress_extension=apk`
seguem aceitos, assim como o mountinfo real do ambiente
de revisão (só leitura, sem copiar conteúdo). Regressões
sintéticas novas no mesmo teste (39 linhas forjadas e 9
linhas legítimas, nos dois campos, somadas às do produtor);
suíte do arquivo 16/16 local em árvore simulada e
`py_compile` ok; `ruff` indisponível local declarado (lint
pelo CI) e suíte completa a cargo do CI integral na HEAD
final exata. Guia §4 corrigido (MD012) e atualizado com a
regra; mestre só a nota da VTX-147, diário uma entrada
`em andamento`, frequência do revisor em união com IDs
únicos, ROADMAP fora do diff/paridade no gate qualidade.
Declaração de reuso do revisor: skill
`github_official_change` e conector `custom.github-vtx`
consultados e úteis; `scripts/sandbox_agente.py`,
`tests/test_sandbox_agente.py`, guia §4, INDEX, evidência
do produtor, mestre, diário e registro de frequência
reaproveitados; nenhum template se aplicava, nenhuma
dependência, ferramenta, fixture real ou segundo validador
criado; lacuna procurada e não encontrada: catálogo
canônico de opções de montagem por sistema de arquivos na
knowledge e `ruff` local. Parcial nomeada inalterada, dono
Samuel: imagem aprovada, agente real e runtime VTX-279.
Sem A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa; só sintético.

## Correção do revisor corretor independente (rodada das 11:35)

Na HEAD despachada `172951b2b8ab2acba6c65d628d906765ae06e831`
sobre a main `52143742a758e62215da86b4c5b40d55e3471b6c`
(pós-#790, atrás 0), o CI integral já estava verde e não
havia comentários, reviews nem veredito a duplicar; etiqueta
`precisa do Samuel` já aplicada. Sondagem limitada só com
sintético reproduziu escapes do mesmo mecanismo ainda aceitos
nessa HEAD: eixo `compress=` com `compress-force=` no mesmo
campo, mínimo acima do máximo (`minproto=5,maxproto=2`,
`acregmin=60,acregmax=3`, `acdirmin=60,acdirmax=3`,
`min_batch_time=100,max_batch_time=10`), valor da flag
desligada (`nodiscard` com `discard_unit=block`,
`nocheck_int` com `check_int_print_mask=1`), faixa restante
(`uid=4294967296`, `gid=999999999999`, `tz=9999`/`-9999`,
`nconnect=0`/`17`, `threads=0`, `logbufs=99`/`1`,
`ratio=999`, `metadata_ratio=999`, `unusable_cap=999`,
tamanho/bloco zero em `rsize=`/`wsize=`/`subvolid=`/
`thread_pool=`/`echo_interval=`/`codepage=0`), sufixo
numérico fora da chave de tamanho (`uid=1000k`, `uid=1000%`,
`codepage=437k`, `nr_inodes=50k` e `port=1k`/`port=2049%`,
que ainda quebravam o `int()` da faixa de porta em vez de
recusar fail-closed), último rótulo DNS não alfabético
(`addr=192.0.2.1k`, `addr=a.b`) e caminho/nome forjado
(`subvol=relativo`, `subvol=/../fora`, `device=x`, `logdev=x`,
`usrjquota=/etc/sintetico`, `compress_extension=../x`/`.so`).
Tudo fechado no mesmo `opcoes_validas()` fail-closed, nos
dois campos, sem segundo parser: par `compress`/
`compress-force`, mínimo até o máximo nos quatro eixos,
`discard_unit=`/`check_int_print_mask=` só sem a flag
desligada, uid/gid até 4294967295, `tz=` −720..840 ou `UTC`,
`nconnect=` 1–16, `threads=` a partir de 1 ou `percpu`,
`logbufs=` 2–8, tamanho/bloco/subvolid a partir de 1,
`ratio=`/`metadata_ratio=`/`unusable_cap=` até 100 com ou
sem `%`, sufixo de tamanho só em `size=`/`logbsize=`/
`allocsize=`/`pagesize=`/`min_size=`/`max_inline=` e
percentual só nas chaves de fração, último rótulo DNS
alfabético com 2+ letras ou punycode, caminho absoluto sem
`..` em `subvol=`/`device=`/`logdev=`/`rtdev=`, arquivo de
quota sem barra e extensão de compressão como nome simples.
Sem sobrebloqueio: um lado só do eixo, `minproto=2,maxproto=5`,
tempos de cache em ordem, `discard` com `discard_unit=segment`,
`uid=1000`, `tz=-180`/`tz=UTC`, `nconnect=4`,
`threads=percpu`, `logbufs=8` com `logbsize=32k`,
`size=1024k`, `nr_inodes=1024`/`50%`, `subvol=/a/b`,
`device=/dev/sintetico`, `usrjquota=aquota.user` e
`compress_extension=so` com `nocompress_extension=apk`
seguem aceitos, assim como o mountinfo real do ambiente de
revisão (só leitura, sem copiar conteúdo). Regressões
sintéticas novas no mesmo teste (40 linhas forjadas e 6
linhas legítimas, nos dois campos); suíte do arquivo 16/16
local em árvore simulada e `py_compile` ok; `ruff`
indisponível local declarado (lint pelo CI) e suíte
completa a cargo do CI integral na HEAD final exata. Guia
§4 atualizado com a regra; mestre só a nota da VTX-147,
diário uma entrada `em andamento`, frequência do revisor em
união com IDs únicos, ROADMAP fora do diff/paridade no gate
qualidade. Declaração de reuso do revisor: skill
`github_official_change` e conector `custom.github-vtx`
consultados e úteis; `scripts/sandbox_agente.py`,
`scripts/sandbox_codigo.py`, `tests/test_sandbox_agente.py`,
guia §4, INDEX, evidência do produtor/revisor anterior,
mestre, diário e registro de frequência reaproveitados;
nenhum template se aplicava, nenhuma dependência, ferramenta,
fixture real ou segundo validador criado; lacuna procurada
e não encontrada: catálogo canônico de opções de montagem
por sistema de arquivos na knowledge e `ruff` local.
Parcial nomeada inalterada, dono Samuel: imagem aprovada,
agente real e runtime VTX-279. Sem A2/custo/publicação/
segredo/dado real ou pessoal/mudança administrativa; só
sintético.

## Revisão independente rodada das 12:05 (PR #793, CI vermelho)

HEAD despachada `06597a45` com CI 21 verdes e 2 vermelhos
(`unittest`/`ci-required`): o log do job isolou a causa nos
testes do sandbox VTX-147 — `_pontos_de_montagem()` recusou o
mountinfo real daquele runner ("ponto de montagem ou outro
sistema de arquivos na cópia", 2 falhas + 7 erros), a mesma
intermitência já registrada na `main` em PRs que não tocam o
sandbox. Sem afrouxar regra: a recusa fail-closed segue, e o
diagnóstico da linha malformada agora cita só número da
linha, tipo e nomes de chave saneados (sem caminho nem
valor), para isolar a variante legítima do runner numa
próxima ocorrência sem vazar o mountinfo no log. Sondagem
limitada de variantes do mesmo mecanismo só com sintético
reproduziu escapes restantes e fechou no mesmo
`opcoes_validas()`: chave numérica/octal/enumerada com valor
livre (`pipe_ino=x`, `nr_blocks=x`/`101%`, `snapshot=x`,
`map=x`, `fatal_errors=x`, `max_background=x`,
`congestion_threshold=x`, `time_gran=x`, `reserve_root=x`,
`resuid=x`, `journal_dev=x`, `max_dir_size_kb=x`,
`allow_utime=999`, `session=x`/`lastblock=x`), flag restante
com valor (`noforceuid=x`, `noforcegid=x`, `auto_unmount=x`,
`noalign=x`, `undelete=x`, `dotsOK=x`), mesmo eixo em duas
grafias (`strictsync` com `nostrictsync`, `forceuid` com
`noforceuid`, `bsddf` com `minixdf`), `DOTSOK` fora da grafia
mista canônica e porta zero (`port=0`/`mountport=0`). Sem
sobrebloqueio: `pipe_ino=12345`, `nr_blocks=1024`/`50%`,
`noforceuid,noforcegid`, `strictsync`, `snapshot=123456`,
`map=normal`, `fatal_errors=panic`, `auto_unmount`,
`max_background=12`, `reserve_root=16384`, `journal_dev=8`,
`bsddf`, `noalign`, `allow_utime=022`, `dotsOK`,
`session=0`, `port=2049`, endereço IP/DNS legítimo e o
mountinfo real do ambiente de revisão seguem aceitos.
Regressões sintéticas novas no mesmo teste (27 linhas
forjadas e 7 linhas legítimas, nos dois campos, mais a
asserção do diagnóstico sem caminho); suíte do arquivo
16/16 local em árvore simulada e `py_compile` ok; `ruff`
indisponível local declarado (lint pelo CI) e suíte
completa a cargo do CI integral na HEAD final exata.
Sincronização em união sem reversão sobre a `main` pós-#795
(arquivos do merge preservados, mestre só a nota da
VTX-147, diário uma entrada `em andamento`, frequência em
união com IDs únicos, ROADMAP fora do diff/paridade no gate
qualidade). Declaração de reuso do revisor: skill
`github_official_change` e conector `custom.github-vtx`
consultados e úteis; `scripts/sandbox_agente.py`,
`scripts/sandbox_codigo.py`, `tests/test_sandbox_agente.py`,
guia §4, INDEX, evidência do produtor/revisores anteriores,
mestre, diário e registro de frequência reaproveitados;
nenhum template se aplicava, nenhuma dependência,
ferramenta, fixture real ou segundo validador criado;
lacuna procurada e não encontrada: catálogo canônico de
opções de montagem por sistema de arquivos na knowledge,
mountinfo do runner que falhou (só o log do job, sem
conteúdo) e `ruff` local. Parcial nomeada inalterada, dono
Samuel: imagem aprovada, agente real e runtime VTX-279. Sem
A2/custo/publicação/segredo/dado real ou
pessoal/mudança administrativa; só sintético.

## Revisão independente rodada das 12:35 (PR #793)

HEAD despachada `0a42a2bd427fb077c9be2cd29701679cbe8a4771`, CI integral
verde, etiqueta `precisa do Samuel`, 0 comentários/reviews, atrás da
`main` pós-#799 (`fe59f4d6`). Sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes e fechou no mesmo
`opcoes_validas()` fail-closed: componente `..` em caminho/nome de
overlay, Ceph, CIFS, 9p, FUSE e cgroup (`upperdir=../x`,
`lowerdir=/a/../b`, `snapdirname=../x`, `domain=../x`, `fsname=../x`,
`name=../x`, `context=../x`), `namlen=` fora de 1–255, `rsize=`/`wsize=`
acima de 16 MiB, zero em `timeo=`/`active_logs=`/`fragment=`/
`sbsector=`/`block_unit=`/`max_connect=`, valor numérico acima de
int64 e eixo NFSv4 com `minorversion=` ou protocolo de montagem
(`vers=3,minorversion=1`, `nfsvers=3,minorversion=1`,
`vers=4,mountproto=tcp`, `vers=4,mountport=123`). Sem sobrebloqueio:
`lowerdir=/a:/b,upperdir=/c,workdir=/d`, `vers=4.2,minorversion=2`,
`vers=4.2,proto=udp` (forma legítima já coberta), `vers=3,proto=udp`
com `mountproto=udp,mountport=123`, `namlen=255`, `rsize=1048576`,
`timeo=600`, `name=systemd`, `fsname=portal,subtype=portal` e o
mountinfo real seguem aceitos. Regressões sintéticas novas no mesmo
teste (23 linhas forjadas e 5 linhas legítimas, nos dois campos);
teste do mountinfo verde local em árvore simulada e `py_compile` ok;
`ruff` indisponível local declarado (lint pelo CI) e suíte completa a
cargo do CI integral na HEAD final exata. Sincronização em união sem
reversão sobre a `main` pós-#799 (arquivos do merge preservados,
mestre só a nota da VTX-147, diário uma entrada `em andamento`,
frequência em união com 436 registros e IDs únicos, ROADMAP fora do
diff/paridade no gate qualidade). Declaração de reuso do revisor:
skill `github_official_change` e conector `custom.github-vtx`
consultados e úteis; `scripts/sandbox_agente.py`,
`tests/test_sandbox_agente.py`, guia §4, INDEX, evidência anterior,
mestre, diário e registro de frequência reaproveitados; nenhum
template se aplicava, nenhuma dependência, ferramenta, fixture real
ou segundo validador criado; lacuna procurada e não encontrada:
catálogo canônico de opções de montagem por sistema de arquivos na
knowledge e `ruff` local. Parcial nomeada inalterada, dono Samuel:
imagem aprovada, agente real e runtime VTX-279. Sem
A2/custo/publicação/segredo/dado real ou pessoal/mudança
administrativa; só sintético. Ressincronização em união sem reversão também sobre a `main` pós-#802 (`26c864ac`), que avançou durante o CI da HEAD anterior (23/23 verde), preservando os arquivos e registros do merge.

## Revisão independente rodada das 14:20 (PR #793, redespacho)

HEAD despachada `a5c3464d39784b4c282f8c8857ca96e64ccaa92a`
sobre a `main` `26c864ac4e06f547fd979dd8e13a3c9a73f64303`
(atrás 0), etiqueta `precisa do Samuel`, 0 comentários e 0
reviews — nenhum veredito a reconciliar ou duplicar. CI
nessa HEAD: 20 verdes incluindo `unittest`, `lint-python` e
`lint-markdown`, e só `qualidade`/`ci-required` vermelhos
pelo gitleaks de histórico completo que varre todas as
refs (mesmo quadro dos demais PRs abertos, fora deste
diff; nenhum valor reproduzido, sem afrouxar regra nem
tocar `.gitleaksignore` ou outros PRs). Sondagem limitada
de variantes do mesmo mecanismo, só com sintético (68
casos), reproduziu escapes e fechou no mesmo
`opcoes_validas()` fail-closed: zero à esquerda em valor
decimal (`uid=01000`, `port=02049`, `size=050%`,
`threads=04`, `tz=0180`; octal `mode=0755`/`umask=0022`
segue aceito), `minorversion=` fora do NFSv4 inclusive
zero (`vers=3,minorversion=0`), `resuid=`/`resgid=` fora
de 32 bits, overlay com `upperdir=` sem `workdir=` ou
vice-versa, upper/work igual a um lower ou entre si e
lower repetido, mesmo arquivo em `usrjquota=`/
`grpjquota=`, mesmo dispositivo em `device=`/`logdev=`/
`rtdev=`, `swidth=` não múltiplo de `sunit=`,
`congestion_threshold=` acima de `max_background=`,
`active_logs=` fora de 2/4/6/8/16, `fragment=` acima de
100, `codepage=` acima de 65535, máscara octal acima de
0777 (`umask=1777`, `fmask=7777`; `mode=1777` segue
aceito), componente vazio ou `.` em caminho/nome
(`subvol=/a//b`, `subvol=/a/./b`, `subvol=/a/`,
`lowerdir=/a//b`, `fsname=./x`, `name=.`),
`iocharset=` com separador na borda, flag desligada com
a chave do mesmo estado (`nocheck_int` com
`check_int_data`, `nocheck_int_data` com
`check_int_print_mask=`) e assinatura CIFS divergente do
`sec=` (`sign` com `sec=none`, `nosign` com
`sec=krb5p`). Sem sobrebloqueio: octal com zero à
esquerda, `vers=4.2,minorversion=2`, `vers=3` com
protocolo de montagem, overlay completo ou só com lower,
arquivo/dispositivo distinto, `sunit=8,swidth=16`,
`active_logs=8`, `fragment=50`, `subvol=/`,
`name=systemd`, `fsname=portal`, `codepage=65001`,
`iocharset=iso8859-1`, `check_int` com `check_int_data`,
`sign` com `sec=krb5p` e o mountinfo real seguem aceitos.
O `ensaio-docker-real` da primeira HEAD desta rodada
isolou variante legítima de runner ainda recusada —
linha squashfs com `threads=single`, forma canônica do
squashfs ao lado do `percpu` já aceito — aceita sem
afrouxar o domínio de contagem; o `lint-python` da mesma
HEAD apontou RUF021 em duas expressões novas, corrigido
com parênteses. Regressões sintéticas novas no mesmo
teste (34 linhas forjadas e 11 legítimas, nos dois
campos); teste do
mountinfo verde local em árvore simulada e `py_compile`
ok; `ruff` indisponível local declarado (lint pelo CI) e
suíte completa a cargo do CI integral na HEAD final
exata. Guia §4 atualizado com a regra; mestre só a nota
da VTX-147, diário uma entrada `em andamento`, frequência
do revisor em união com IDs únicos, ROADMAP fora do
diff/paridade no gate qualidade. Declaração de reuso do
revisor: skill `github_official_change` e conector
`custom.github-vtx` consultados e úteis;
`scripts/sandbox_agente.py`, `tests/test_sandbox_agente.py`,
guia §4, INDEX, evidência anterior, mestre, diário e
registro de frequência reaproveitados; nenhum template se
aplicava, nenhuma dependência, ferramenta, fixture real
ou segundo validador criado; lacuna procurada e não
encontrada: catálogo canônico de opções de montagem por
sistema de arquivos na knowledge e `ruff` local. Parcial
nomeada inalterada, dono Samuel: imagem aprovada, agente
real e runtime VTX-279. Sem A2/custo/publicação/segredo/
dado real ou pessoal/mudança administrativa; só
sintético.

Ressincronização em união sem reversão sobre a `main`
pós-#805 (`0eee229e`), que trouxe o conserto do gitleaks
cross-branch: `.gitleaksignore` da main adotado como está
(dois fingerprints exatos mantidos, nenhum obsoleto da
branch sem achado), evidência da VTX-187 e linha do INDEX
preservadas em união com a desta tarefa e frequência em
união com 438 registros e IDs únicos. Parcial nomeada
preservada; veredito e merge só com CI integral verde na
HEAD final exata.
