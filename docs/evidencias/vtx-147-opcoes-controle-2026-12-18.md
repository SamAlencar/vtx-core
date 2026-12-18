# VTX-147 — valores de opções do mountinfo (18/12/2026)

## Estado e base

Continuação da parcial nomeada VTX-147 após o PR #753 incorporado.
Base: `main` `c73e69ee980ff939655751236f98eaf789fcec2f`. O produtor
(ChatGPT, rota GitHub-only) registrou a lacuna documentalmente; o
revisor corretor independente reproduziu as variantes só com
sintético na HEAD despachada e implementou a correção neste mesmo
PR, no mesmo validador, sem segundo parser. O PR #753 permanece
histórico e não foi alterado.

## Lacuna reproduzida

Em `scripts/sandbox_agente.py`, `_pontos_de_montagem()` /
`opcoes_validas()`:

- A expressão regular aceitava `=[^,]*` como valor sem excluir
  caracteres de controle C0/DEL nem CR: `rw,foo=a<CR>b` em opções
  ou super-opções passava como válido.
- A coerência `rw`/`ro` era verificada por tokens exatos: modo
  contraditório codificado em valor (`rw,ro=x`, `ro,rw=x`) em
  opções ou super-opções escapava, pois `rw`/`ro` são flags sem
  valor e o kernel nunca os emite como chave com valor.

O ponto de montagem continuava detectado (opções não decidem o
ponto), mas campo forjado passava como mountinfo do kernel.

## Correção fail-closed, sem sobrebloquear mountinfo real

No mesmo `opcoes_validas()`, valendo para opções e super-opções:

1. qualquer caractere de controle cru (C0, incluindo CR, e DEL) no
   campo recusa; escapes octais válidos do kernel seguem aceitos;
2. chave `rw`/`ro` depois do flag inicial recusa, com ou sem valor;
   os modos dos dois campos não são comparados entre si, pois
   opções por-montagem e superbloco divergem legitimamente em bind
   remount (opções `ro` com super-opções `rw` e vice-versa);
3. valores legítimos com pontuação seguem aceitos, inclusive
   `errors=remount-ro`, `discard=async`, `data=ordered`,
   `context=system_u:object_r:tmp_t:s0` e os exemplos NFS/CIFS/
   overlay/9p/autofs/tmpfs já cobertos.

Regressões sintéticas em `tests/test_sandbox_agente.py`, no mesmo
teste do separador forjado: `rw,ro=x` e `ro,rw=x` em opções e em
super-opções; CR, C0, DEL, VT e ESC crus em valor de opções e de
super-opções. Positivos: bind remount nos dois sentidos, valores
legítimos com pontuação e o mountinfo real do ambiente. Nenhuma
fixture usa mountinfo, caminho, usuário ou conteúdo real.

## Verificação

- Sondagem local sintética na HEAD despachada: as 8 variantes
  (modo em valor nos dois campos e controle cru/CR/C0/DEL/VT em
  valor) eram aceitas; após a correção, todas recusam, bind
  remount legítimo segue aceito e o mountinfo real do ambiente
  segue aceito.
- Suíte local do arquivo: 16/16 testes verdes em árvore parcial
  (só `scripts/` e `tests/` buscados pela API); `ruff`
  indisponível local, declarado — lint vale pelo CI na HEAD final
  exata.
- ROADMAP não editado manualmente: status não muda; paridade pelo
  gate `qualidade` do CI.

## Reconciliação de estado

- Mestre `backlog/projeto.yaml`: VTX-147 preservada como
  `em andamento`, nota atualizada da lacuna documental para a
  correção do revisor, pendências anteriores inalteradas.
- Diário `backlog/2026-12-18.yaml`: continuações do produtor e do
  revisor na mesma entrada, sem segunda entrada nem mudança de
  status.
- Frequência: registros do produtor
  (`2026-12-18-vtx-147-produtor-opcoes-controle`) e do revisor
  (`2026-12-18-vtx-147-revisor-768`) em
  `registro/frequencia-acesso/2026-12.jsonl`, 308 registros com IDs
  únicos (união com a main dos merges dos PRs #764/#755 e
  registro deste revisor). Registra arquivos consultados ou reutilizados, não
  usuários nem tráfego.
- Guia `knowledge/seguranca/sandbox-codigo-ia.md` (§4) e INDEX
  atualizados com a regra.
- ROADMAP não editado diretamente.

## Declaração de reuso

Reutilizados, sem duplicar: `scripts/sandbox_agente.py` como fonte
canônica corrigida; `tests/test_sandbox_agente.py` como suíte
canônica das regressões sintéticas; parser de mountinfo e helper
`opcoes_validas()`; guia `knowledge/seguranca/sandbox-codigo-ia.md`;
evidência do PR #753; mestre, diário, INDEX e instrumento existente
de frequência. Nenhuma dependência, ferramenta, fixture real ou
segundo validador foi criado. Não foi copiado código externo.

## Revisão independente (rodada das 04:05)

Sincronização em união sem reversão sobre a main dos
merges dos PRs #764 e #755:
mestre só com a linha da VTX-147 sobre a main nova, diário com a
entrada da VTX-250 da main preservada, frequência em união e
arquivos da main (evidência, documento e teste da VTX-250) sem
reversão. ROADMAP fora do diff; status não muda.

Variantes do mesmo mecanismo sondadas só com sintético na HEAD
despachada e fechadas neste PR no mesmo `opcoes_validas()`:
flag genérica sem valor codificada com valor (`nosuid=x`,
`noexec=x`, `sync=x`, `relatime=x`, `seclabel=x`, `nodev=x` em
super-opções), variante em caixa alta (`RW`, `Ro=x`, `NOSUID`) e
par contraditório no mesmo campo (`suid,nosuid`, `exec,noexec`,
`dev,nodev`, `sync,async`, `relatime,noatime`,
`relatime,strictatime`, `mand,nomand`, `lazytime,nolazytime`,
`acl,noacl`, `private,shared`) recusam em opções e
super-opções. Sem sobrebloqueio: eixo atime único com
`nodiratime` ao lado, `sync,dirsync`, `acl,user_xattr`,
`discard=async`, valores legítimos já cobertos e o mountinfo
real do ambiente seguem aceitos. Controle C1/NBSP em valor não
foi bloqueado: valor-caminho legítimo (`lowerdir`, `subvol`)
pode conter esses caracteres, como o nome do ponto de montagem.
Suíte local do arquivo 16/16 em árvore simulada; `ruff`
indisponível local, declarado — lint vale pelo CI na HEAD final
exata.

## Revisão independente (rodada das 04:35)

Varredura limitada de variantes do mesmo mecanismo
(opções/super-opções) sobre a HEAD despachada, só com
sintético: o par contraditório `diratime,nodiratime` no
mesmo campo ainda passava, em opções e em super-opções —
é o eixo de atime de diretórios, análogo ao eixo
`atime/noatime/relatime/strictatime` já fechado. Fechado
neste PR no mesmo `opcoes_validas()`, com regressões
sintéticas nos dois campos. Sem sobrebloqueio:
`relatime,diratime`, `noatime,nodiratime`, eixo atime
único com `nodiratime` e o mountinfo real do ambiente
seguem aceitos. Variantes fora desta HEAD (pares de
sistema de arquivos específico, ex.: `discard/nodiscard`,
`barrier/nobarrier`, `hard/soft`) viram follow-up nomeado,
sem esconder montagem: opções não decidem o ponto.
Frequência do revisor desta rodada registrada
(`2026-12-18-vtx-147-revisor-768-diratime`), 312 registros
com IDs únicos (união com a main pós-#767). Declaração de reuso acima inalterada:
mesmo validador, mesma suíte, guia, mestre/diário e
instrumento de frequência; nenhum segundo parser.

## Parcial nomeada e limites de Samuel

VTX-147 continua **em andamento** (parcial nomeada, não concluída).
Permanecem inalteradas, sob responsabilidade de Samuel: imagem
aprovada para o host; agente real (não sintético) em worktree
descartável com essa imagem; imposição no runtime Cursor/VS Code,
vinculada à VTX-279. Esta rodada não executou A2, publicação,
custo, pull, uso de segredo, dados reais/pessoais, agente real ou
mudança administrativa. Produtor não revisa nem mescla o próprio
PR; correção, veredito e merge são do revisor independente.
