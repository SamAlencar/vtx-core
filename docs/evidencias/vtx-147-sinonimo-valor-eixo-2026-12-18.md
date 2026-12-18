# VTX-147 — sinônimo de valor de eixo e domínio de valor no mountinfo (18/12/2026)

## Estado e base

Follow-up da parcial nomeada VTX-147 após o PR #770 incorporado
(merge `abd9eb0c57ac7ad99d3b48a459e2d995d46fae89`, sem PR
aberto da tarefa reconfirmado pela API antes de escrever).
Produtor Devi, rodada watchdog das 07:20 de 2026-12-18
(America/Sao_Paulo), pacote inteiro antes do PR, só com dado
sintético. O follow-up nomeado fora da HEAD mesclada era o
sinônimo de valor de eixo em chave não enumerada: `cache=` do
CIFS com `directio`, `allow_other` com `allow_root` do FUSE,
`rescue=` com `nologreplay` do btrfs e domínio de valor
`fsync=x`/`case=x`.

## Lacuna reproduzida

Em `scripts/sandbox_agente.py`, `_pontos_de_montagem()` /
`opcoes_validas()`, sondagem sintética na main: 21 formas
forjadas passavam como mountinfo do kernel, em opções e em
super-opções — `cache=strict,directio`, `cache=none,directio`,
`cache=loose,strictcache`, `cache=strict,forcedirectio`,
`directio,strictcache`, `forcedirectio,strictcache`,
`allow_other,allow_root`, `rescue=nologreplay,nologreplay`,
`fsync=x`, `case=x`, `cache=x`, `rescue=x` e caixa alta no
valor (`cache=NONE`, `fsync=VOLATILE`, `case=LOWER`,
`rescue=NOLOGREPLAY`). O ponto de montagem continuava
detectado (opções não decidem o ponto), mas campo forjado
passava como forma do kernel.

## Correção fail-closed, sem sobrebloquear mountinfo real

No mesmo `opcoes_validas()`, valendo para opções e
super-opções, sem segundo parser:

1. eixo `cache=` do CIFS/9p emite no máximo uma forma por
   campo: `cache=` nunca coexiste com `directio`,
   `forcedirectio` nem `strictcache` (são o mesmo estado,
   `cache=none`/`cache=strict`), e `directio`/`forcedirectio`
   nunca coexistem com `strictcache`; `directio` com
   `forcedirectio` segue permitido, por serem formas
   distintas que podem coexistir;
2. `allow_other` e `allow_root` do FUSE são o mesmo eixo de
   acesso e nunca coexistem no mesmo campo;
3. `rescue=nologreplay` é o sinônimo em valor da flag
   `nologreplay` do btrfs: os dois no mesmo campo recusam,
   mas outro `rescue=` com a flag
   (`rescue=usebackuproot,nologreplay`) coexiste
   legitimamente e segue aceito;
4. domínio de valor fechado: `cache=` só
   `none`/`strict`/`loose`/`mmap`/`fscache`, `fsync=` só
   `volatile` (overlay), `case=` só `lower`/`upper`/`asis`
   (vfat) e `rescue=` só `usebackuproot`/`nologreplay`/
   `ignorebadroots`/`ignoredatacsums`/`ignoreqgroups`;
   valor fora do domínio ou em caixa alta recusa, e a flag
   sem valor (`fsync`, `case`, `nologreplay`) segue aceita.

Sem sobrebloqueio: um lado só de cada eixo (`cache=none`,
`directio,forcedirectio`, `strictcache`, `allow_other`,
`allow_root`), valor legítimo de cada domínio
(`cache=mmap` do 9p, `fsync=volatile` do overlay,
`case=lower`, `rescue=nologreplay`,
`rescue=usebackuproot,nologreplay`) e o mountinfo real do
ambiente (com `fsync=volatile`) seguem aceitos. Regressões
sintéticas no mesmo arquivo: 20 linhas forjadas novas
recusadas e 8 linhas legítimas novas aceitas, nos dois
campos; suíte do arquivo 16/16 local em árvore simulada e
`py_compile` ok; `ruff` indisponível local declarado (lint
pelo CI) e suíte completa não rodou local.

## Correção do revisor independente (rodada das 07:20)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu na HEAD despachada escapes nos dois
campos e fechou no mesmo `opcoes_validas()` fail-closed:
domínio de valor das demais chaves enumeradas do kernel
(`data=x`/`data=ORDERED`, `errors=x`, `compress=x`,
`proto=TCP`, `sec=x`, `dax=x`, `space_cache=V2`, `uuid=ON`,
`barrier=2`, `trans=x`, `redirect_dir=x`, `vers=x` e afins,
com `compress=`/`compress-force=` levando algoritmo com
nível opcional e `vers=`/`nfsvers=` versão numérica ou
`default`), sinônimo valor/flag (`cache=` com
`loose`/`fscache`/`fsc` e `rescue=` com a flag de mesmo nome,
ex.: `rescue=usebackuproot,usebackuproot`) e chave que o
kernel só emite com valor em forma de flag (`cache`,
`rescue`, `data`, `proto` sem valor). Sem sobrebloqueio:
valor legítimo dos domínios novos
(`data=journal`, `errors=panic`, `compress-force=zstd:3`,
`proto=udp`, `sec=krb5p`, `uuid=off`,
`redirect_dir=nofollow`, domínios do F2FS), flag legítima de
chave de valor (`fsync`, `compress`, `discard`, `dax`) e o
mountinfo real do ambiente (77 pontos, com
`errors=continue`, `dax=always`, `space_cache=v2`,
`uuid=on`, `metacopy=on`, `redirect_dir=on`, `xino=on`,
`compress-force=zstd:3`) seguem aceitos. Regressões
sintéticas novas: 20 linhas forjadas recusadas e 6 legítimas
aceitas, nos dois campos; suíte do arquivo 16/16 local em
árvore simulada, `py_compile` ok, `ruff` indisponível local
declarado (lint pelo CI), suíte completa não rodou local.
Registro de frequência do revisor em união (361 registros,
IDs únicos).

## Correção do revisor independente (rodada das 08:05)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu na HEAD despachada escapes nos dois
campos e fechou no mesmo `opcoes_validas()` fail-closed:
domínio fechado das chaves enumeradas restantes
(`xprtsec=x`/`xprtsec=TLS`, `minorversion=9`,
`recover_session=x`, `write_from_replica=x`), valor
numérico ou octal forjado (`uid=x`, `gid=x`, `port=x`,
`rsize=x`, `commit=x`, `mode=999`, `umask=888`), sinônimo
`trans=tcp` com a flag `tcp` e chave só com valor em forma
de flag (`xprtsec`, `mode` sem valor). Sem sobrebloqueio:
valor legítimo dos domínios novos (`xprtsec=tls`,
`minorversion=2`, `recover_session=clean`,
`write_from_replica=balance`), numérico com sufixo ou
percentual (`size=1024k`, `size=50%`, `nr_inodes=50%`,
`logbsize=32k`), octal (`mode=1777`, `umask=022`,
`ptmxmode=000`) e o mountinfo real do ambiente (com
`threads=percpu` e `cache_strategy=readaround`, fora dos
domínios por não terem catálogo fechado conferido) seguem
aceitos. Regressões sintéticas novas: 14 linhas forjadas
recusadas e 4 legítimas aceitas, nos dois campos; suíte do
arquivo 16/16 local em árvore simulada, `py_compile` ok,
`ruff` indisponível local declarado (lint pelo CI), suíte
completa não rodou local. Sincronização em união sem
reversão sobre a main `552aa35e` pós-#756 (INDEX, mestre e
frequência preservando o #756; frequência em união com
372 registros, IDs únicos, incluindo o registro deste
revisor). ROADMAP fora do diff/paridade no gate qualidade.

## Reconciliação de estado

- Mestre `backlog/projeto.yaml`: VTX-147 preservada como
  `em andamento`, nota com este follow-up, pendências
  anteriores inalteradas.
- Diário `backlog/2026-12-18.yaml`: continuação na mesma
  entrada `em andamento`, sem segunda entrada nem mudança de
  status.
- Frequência: registro do produtor
  (`2026-12-18-vtx-147-produtor-sinonimo-valor-eixo`) em
  `registro/frequencia-acesso/2026-12.jsonl`, em união sobre a
  main do merge do PR #770, 353 registros com IDs únicos.
  Registra arquivos consultados ou reutilizados, não
  usuários nem tráfego.
- Guia `knowledge/seguranca/sandbox-codigo-ia.md` (§4) e
  INDEX atualizados com a regra.
- ROADMAP não editado diretamente; paridade no gate
  qualidade.

## Declaração de reuso

Skills consultadas e úteis: `github_official_change`
(`~/workspace/custom-skills/github_official_change/SKILL.md`,
pacote inteiro, parcial nomeada, evidência e frequência) e o
conector `custom.github-vtx`
(`~/workspace/custom-connectors/custom.github-vtx/CONNECTOR.md`,
escrita só pela API do helper, sem cartão). Knowledge
reutilizada: guia `knowledge/seguranca/sandbox-codigo-ia.md`
(§4, regra do mountinfo), evidência do PR #770
(`docs/evidencias/vtx-147-pares-especificos-2026-12-18.md`,
follow-up nomeado e limites) e INDEX. Scripts reutilizados:
`scripts/sandbox_agente.py` como fonte canônica corrigida
(mesmo `opcoes_validas()`, sem segundo parser),
`scripts/sandbox_codigo.py` como dependência da suíte e o
helper do conector para ler/escrever pela API. Testes
reutilizados: `tests/test_sandbox_agente.py` como suíte
canônica das regressões sintéticas. Templates: nenhum
template do repositório se aplicava a esta correção; nenhum
foi criado. Lacunas procuradas e não encontradas: catálogo
canônico de opções de montagem por sistema de arquivos na
knowledge (domínios construídos no próprio validador,
agrupados e comentados, sem copiar código externo) e `ruff`
local indisponível (declarado; lint pelo CI). Nenhuma
dependência, ferramenta, fixture real ou segundo validador
foi criado.

## Parcial nomeada e limites de Samuel

VTX-147 continua **em andamento** (parcial nomeada, não
concluída). Permanecem inalteradas, sob responsabilidade de
Samuel: imagem aprovada para o host; agente real (não
sintético) em worktree descartável com essa imagem; imposição
no runtime Cursor/VS Code, vinculada à VTX-279. Follow-up
nomeado fora desta HEAD, sem esconder montagem: domínio de
valor ainda livre de chaves sem catálogo fechado conferido
(ex.: `cache_strategy=`, `threads=`, `type=`, `hash=`),
forma de flag de chave de valor com flag legítima conhecida
em outro sistema (`dax`, `space_cache`, `compress`,
`barrier`) e coexistência incerta `fsync=volatile` com a
flag `volatile` do overlay, preservada sem sobrebloqueio —
opções não decidem o ponto de montagem. Esta rodada não executou A2, publicação,
custo, pull, uso de segredo, dados reais/pessoais, agente
real ou mudança administrativa. Produtor não revisa nem
mescla o próprio PR; correção, veredito e merge são do
revisor independente.
