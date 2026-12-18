# VTX-147 — domínio de valor das chaves livres do mountinfo (18/12/2026)

## Estado e base

Follow-up da parcial nomeada VTX-147 após o PR #776 incorporado
(merge `090ecc296febd9a38da6199e7f02304409b87f72`, main atual
reconfirmada e nenhum PR aberto da tarefa pela API antes de
escrever, sem duplicar). Produtor Devi, rodada watchdog das
08:05 de 2026-12-18 (America/Sao_Paulo), pacote inteiro antes
do PR, só com dado sintético. O follow-up nomeado fora da HEAD
mesclada era o domínio de valor ainda livre de chaves sem
catálogo fechado conferido (`cache_strategy=`, `threads=`,
`type=`, `hash=`).

## Lacuna reproduzida

Em `scripts/sandbox_agente.py`, `_pontos_de_montagem()` /
`opcoes_validas()`, sondagem sintética na main: 20 formas
forjadas passavam como mountinfo do kernel, em opções e em
super-opções — `cache_strategy=x`, `cache_strategy=READAROUND`,
`threads=x`, `threads=PERCPU`, `threads=-1`, `hash=x`,
`hash=SHA256`, `type=x`, `type=X`, `type=EXT4`, a forma de flag
sem valor (`cache_strategy`, `threads`, `hash`, `type`) e as
demais do mesmo mecanismo (`sb=x`, `resize=x`, `tz=x`,
`iocharset=x`, `ratio=x`, `sbsector=x`). O ponto de montagem
continuava detectado (opções não decidem o ponto), mas campo
forjado passava como forma do kernel.

## Correção fail-closed, sem sobrebloquear mountinfo real

No mesmo `opcoes_validas()`, valendo para opções e
super-opções, sem segundo parser:

1. `cache_strategy=` só leva o domínio fechado
   (`readaround`/`readahead`/`none`/`loose`/`strict`/`mmap`/
   `fscache`/`auto`/`always`/`writethrough`/`writeback`/
   `write-through`/`write-back`/`direct`/`buffered`) e
   `hash=` só algoritmo conhecido (`md5`/`sha1`/`sha256` e
   afins, `crc32c`, `xxhash64`, `blake3`, `legacy`/`half_md4`/
   `tea`/`siphash` e variantes unsigned); valor fora do
   domínio ou em caixa alta recusa;
2. `threads=` só leva contagem ou `percpu`; `type=` só nome
   de tipo em caixa baixa com pelo menos dois caracteres
   (`ext4`, `9p`, `autofs`); `tz=` do vfat só `UTC` ou
   deslocamento em minutos com sinal; `iocharset=` só nome
   de charset (`utf8`, `iso8859-1`), nunca uma letra só;
3. `sb=`, `resize=`, `ratio=`, `metadata_ratio=`,
   `sbsector=`, `block_unit=` e `unusable_cap=` entram nas
   chaves de valor numérico (com sufixo de tamanho ou
   percentual, como `resize=50%`);
4. `cache_strategy`, `threads`, `hash`, `type`, `tz` e
   `iocharset` sem valor (forma de flag) recusam, como as
   demais chaves que o kernel só emite com valor.

Sem sobrebloqueio: valor legítimo de cada domínio
(`cache_strategy=readaround` e `threads=percpu` do mountinfo
real do ambiente, `threads=4`, `hash=siphash`, `hash=sha256`,
`type=ext4`, `type=9p`, `tz=UTC`, `iocharset=utf8`,
`resize=50%`) e o mountinfo real do ambiente seguem aceitos.
Regressões sintéticas no mesmo arquivo: 20 linhas forjadas
novas recusadas e 5 linhas legítimas novas aceitas, nos dois
campos; suíte do arquivo 16/16 local em árvore simulada e
`py_compile` ok; `ruff` indisponível local declarado (lint
pelo CI) e suíte completa não rodou local.

## Reconciliação de estado

- Mestre `backlog/projeto.yaml`: VTX-147 preservada como
  `em andamento`, nota com este follow-up, pendências
  anteriores inalteradas.
- Diário `backlog/2026-12-18.yaml`: continuação na mesma
  entrada `em andamento`, sem segunda entrada nem mudança de
  status.
- Frequência: registro do produtor
  (`2026-12-18-vtx-147-produtor-dominio-valor-livre`) em
  `registro/frequencia-acesso/2026-12.jsonl`, em união sobre a
  main do merge do PR #776, 373 registros com IDs únicos.
  Registra arquivos consultados ou reutilizados, não
  usuários nem tráfego.
- Guia `knowledge/seguranca/sandbox-codigo-ia.md` (§4) e
  INDEX atualizados com a regra.
- ROADMAP não editado diretamente; paridade no gate
  qualidade.

## Correção do revisor independente (rodada das 08:05)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada e o CI
vermelho em `lint-python` (RUF021, parênteses em
`type=`): `mountvers=x`, `addr=x`/`clientaddr=x`/
`mountaddr=x`, `afid=x`/`cruid=x`/`creator=x` e a forma de
flag sem valor de chave de nome/caminho/endereço (`addr`,
`lowerdir`, `workdir`, `subvol` e afins)
passavam. Fechado no mesmo `opcoes_validas()` fail-closed:
`mountvers=` só versão numérica como `vers=`,
`addr=`/`clientaddr=`/`mountaddr=` só endereço IP (v4
pontuado ou v6), `afid=`/`cruid=`/`creator=` numéricos e
essas chaves só com valor, sem sobrebloquear valor
legítimo (`mountvers=3`, `addr=192.0.2.1`,
`clientaddr=2001:db8::1`, `afid=1`, `lowerdir=/a:/b`,
`subvol=/a`, `name=sintetico`) nem o mountinfo real do
ambiente. Regressões sintéticas novas (11 forjadas
recusadas, 3 linhas legítimas aceitas, nos dois campos);
teste de mountinfo local em árvore simulada ok,
`py_compile` ok, `ruff` indisponível local declarado
(lint pelo CI). Frequência do revisor em união (396
registros, IDs únicos, sincronizada em união sem reversão
sobre a main pós-#775/#781/#774/#779/#780/#778/#773).

## Declaração de reuso

Skills consultadas e úteis: `github_official_change`
(`~/workspace/custom-skills/github_official_change/SKILL.md`,
pacote inteiro, parcial nomeada, evidência e frequência) e o
conector `custom.github-vtx`
(`~/workspace/custom-connectors/custom.github-vtx/CONNECTOR.md`,
escrita só pela API do helper, sem cartão). Knowledge
reutilizada: guia `knowledge/seguranca/sandbox-codigo-ia.md`
(§4, regra do mountinfo), evidência do PR #776
(`docs/evidencias/vtx-147-sinonimo-valor-eixo-2026-12-18.md`,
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
nomeado fora desta HEAD, sem esconder montagem: valor livre
de chaves de nome/caminho legítimos (`subvol=`, `device=`,
`name=`, `domain=`, `context=` e afins, sem catálogo fechado
possível), forma de flag de chave de valor com flag legítima
conhecida em outro sistema (`dax`, `space_cache`, `compress`,
`barrier`) e coexistência incerta `fsync=volatile` com a
flag `volatile` do overlay, preservada sem sobrebloqueio —
opções não decidem o ponto de montagem. Esta rodada não
executou A2, publicação, custo, pull, uso de segredo, dados
reais/pessoais, agente real ou mudança administrativa.
Produtor não revisa nem mescla o próprio PR; correção,
veredito e merge são do revisor independente.
