# Sandbox local para código de IA e agentes

> VTX-147 · F13 · Base técnica liberada pela decisão A2-2026-002. Dependências internas VTX-020 e VTX-109 concluídas. Este documento define o padrão e os runners que o impõem quando invocados; não afirma que o runtime dos editores já esteja forçado a usá-lo.

## 1. Objetivo e limite de confiança

Código gerado por IA é entrada não confiável. Executá-lo somente em contêiner descartável do Docker Engine local, sem rede, sem segredos do host e sem acesso a outros projetos. Não usar Docker Desktop pago, serviço de sandbox em nuvem ou imagem obtida automaticamente durante a execução.

O contêiner reduz a superfície de acesso, mas **não é uma VM nem uma garantia absoluta contra escape**. O daemon Docker e o kernel do host continuam na base de confiança. Para código hostil de alto risco, não executar até existir revisão AppSec e ensaio de isolamento real.

## 2. Dependências e pré-condições

- Docker Engine local instalado e ativo (VTX-109); usar somente imagem já presente localmente.
- Imagem base aprovada, com versão imutável por digest `@sha256:` (não usar `latest` nem tag mutável).
- Não baixar imagem durante a execução: `--pull=never`.
- Não usar Docker socket dentro do contêiner, `--privileged`, host network, dispositivos, capabilities adicionais ou mounts do host não descritos aqui.
- O usuário do host precisa ter acesso ao daemon. Esse acesso é privilegiado; não conceder ao código executado.

## 3. Código gerado: scratch isolado

1. Criar diretório temporário novo, fora do checkout, contendo **somente** o arquivo de código a executar. Copiar o conteúdo; não usar symlink.
2. Não copiar o repositório inteiro, `.git`, `.env*`, credenciais, diretórios SSH do usuário, caches, sockets ou dados de clientes. Essa enumeração é uma lista de exclusões: nenhum desses caminhos é origem ou destino de mount permitido.
3. Definir `IMAGE_DIGEST` para uma imagem previamente aprovada e local, no formato `repositorio@sha256:<64 hex>`; confirmar o digest antes do uso.
4. Executar com o seguinte perfil Linux (substituir somente os caminhos e o digest verificado):

```bash
timeout --signal=TERM --kill-after=5s 30s docker run \
  --pull=never --rm --no-healthcheck \
  --network=none --read-only \
  --cap-drop=ALL --security-opt=no-new-privileges:true \
  --log-driver=none --ipc=private --cgroupns=private \
  --ulimit nofile=64:64 --ulimit fsize=16777216:16777216 --ulimit core=0:0 \
  --env=HOME=/tmp --env=PATH=/usr/bin:/bin \
  --env=PYTHONNOUSERSITE=1 --env=PYTHONDONTWRITEBYTECODE=1 \
  --pids-limit=64 --memory=256m --memory-swap=256m --shm-size=16m --cpus=1 \
  --user=65532:65532 \
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777 \
  --mount type=bind,src="$SANDBOX_DIR",dst=/workspace,readonly \
  --workdir=/workspace \
  --entrypoint=/usr/bin/python3 \
  "$IMAGE_DIGEST" /workspace/main.py
```

O exemplo é para código Python e pressupõe que a imagem aprovada contenha `/usr/bin/python3`. Para outra linguagem, aprovar previamente outra imagem por digest e trocar somente o entrypoint/comando. Não aceitar comando shell montado a partir de texto gerado; passar argumentos separados. O diretório montado deve conter apenas `main.py`.

- `--network=none`: sem interface de rede externa.
- `--read-only`, mount somente leitura e tmpfs efêmero: sem escrita no host; `/tmp` tem 16 MiB.
- usuário não root, capabilities removidas e `no-new-privileges`.
- limites fixos de 30 s, 256 MiB, 1 CPU e 64 processos; descritores (64), tamanho de arquivo (16 MiB) e core dump (0) também têm teto. Swap desligado (`--memory-swap` igual à memória) e `/dev/shm` limitado ao tamanho do tmpfs.
- ambiente mínimo explícito (`HOME=/tmp`, `PATH` fechado, sem site-packages do usuário): nada é herdado do ambiente do host e variáveis da imagem não redirecionam `HOME`/`PATH`.
- `--log-driver=none`: a saída do código não confiável não vai para o log do daemon; namespaces de IPC e cgroup privados. `--no-healthcheck`: nenhum comando definido na configuração da imagem roda por fora do comando argv do runner.
- `--pull=never` + digest: nenhuma resolução/download de imagem no caminho de execução.

Após timeout, confirmar que o contêiner foi removido (`docker ps --no-trunc`) e limpar o diretório temporário. Não preservar saída ou artefato sem revisão.

### Runner de referência

O wrapper executável `scripts/sandbox_codigo.py` implementa o perfil acima para um arquivo Python:

```bash
VTX_SANDBOX_IMAGE='repositorio@sha256:<64 hex>' \
  python scripts/sandbox_codigo.py --codigo /caminho/main.py
```

O runner:
- exige digest imutável e confirma que o digest exato já consta no inventário local do Docker — RepoDigest de imagem de registry ou ID (hash da configuração) de imagem construída localmente, que não tem RepoDigests; a execução usa o ID confirmado, com `--pull=never`, sem baixar nem resolver tag mutável;
- aceita somente arquivo regular, não symlink, com até 1 MiB; cria scratch novo fora do checkout e copia apenas `main.py`;
- usa workspace legível pelo UID 65532, mas mount somente leitura; não monta o arquivo de origem nem qualquer diretório do projeto;
- fixa rede desligada, rootfs read-only, usuário não root, capabilities removidas, no-new-privileges, log do daemon desligado, healthcheck da imagem desligado, namespaces de IPC/cgroup privados, ambiente mínimo sem herança do host e limites de CPU, memória, processos, descritores, arquivo, core dump e tempo;
- não captura nem repassa stdout/stderr do código não confiável; retorna somente o exit code;
- usa `--rm` e tenta remoção explícita pelo CID em saída/timeout. Se o daemon não responder, a confirmação manual continua necessária.

Exemplo de chamada não significa que exista imagem aprovada no host. O digest deve ser previamente escolhido e verificado pelo operador; o runner falha fechado se a imagem não estiver local.

## 4. Execução dos próprios agentes de desenvolvimento

O perfil de agente é distinto do scratch de código: preparar um **worktree descartável da tarefa**, contendo somente o repositório e os arquivos necessários à tarefa. Montar apenas esse diretório como workspace; não montar o diretório pai, outros repositórios ou home do usuário.

- Não incluir `.env*`, `.git` com credenciais auxiliares, `~/.ssh`, tokens, credenciais do GitHub, caches pessoais ou dados de outros projetos.
- Não montar `/var/run/docker.sock`, dispositivos, home do host, diretórios de clientes ou volumes persistentes.
- Rede desligada por padrão. Dependências devem estar pré-carregadas na imagem aprovada; qualquer exceção exige revisão de segurança e autorização específica.
- Contêiner descartável com usuário não root, rootfs somente leitura, workspace da tarefa como único mount gravável, tmpfs limitado, CPU/memória/processos/tempo limitados, capabilities removidas e `no-new-privileges`.
- O contêiner não recebe credenciais Git nem faz push/merge. A integração e operações Git autorizadas continuam no host, sob os gates de PR e revisão independente.

### Runner de agente

O wrapper executável `scripts/sandbox_agente.py` impõe este perfil quando invocado pelo operador:

```bash
VTX_SANDBOX_IMAGE='repositorio@sha256:<64 hex>' \
  python scripts/sandbox_agente.py --worktree /caminho/copia-descartavel \
    -- /usr/bin/python3 /workspace/agente.py
```

O runner:
- valida a cópia descartável antes de chamar o Docker e falha fechado: diretório real (não symlink, não a raiz, a home nem diretório de credencial/VCS ou subdiretório dele, como `.config/gh` ou `.ssh/sub`), sem `.git` (diretório ou gitfile), `.hg`, `.svn`, `.ssh`, `.gnupg`, `.aws`, `.azure`, `.kube`, `.docker`, `.terraform.d`, `.password-store` nem `.config/gh`, `.config/gcloud`, `.config/hub`, `.config/docker`, `.config/containers`, `.config/git`, `.config/pip`, `.config/composer` ou `.local/share/keyrings` (forma XDG do mesmo segredo recusado na forma clássica), nem `.jj`, `.sl`, `.bzr`, `.subversion`, `.oci`, `.openstack` ou `private-keys-v1.d` — diretórios comparados sem distinguir caixa, para `.GIT/config` ou `.AWS/credentials` não passarem, e diretório com nome de arquivo proibido (ex.: `credentials/`) também recusa —, sem `.env*` (inclusive `.env.example`), arquivo `*.env`/`*.env.*` com qualquer prefixo (ex.: `prod.env`) nem `.envrc`, sem hardlink (expõe o inode de fora da cópia) e com caminho sem vírgula (separador de opções do `--mount`), `.netrc`, `.git-credentials`, `.npmrc`, `.pypirc`, `.pgpass`, `.my.cnf`, `.boto`, `.s3cfg`, `.vault-token`, `.terraformrc`, `credentials` e variantes (`credentials.json`/`.toml`/`.yaml`/`.yml`/`.tfrc.json`, `.credentials`), `.gitconfig`, `kubeconfig`/`*.kubeconfig`, `.curlrc`, `.wgetrc`, `.authinfo`, `.yarnrc.yml`, `pip.conf`, `.condarc`, `auth.json`, `clouds.yaml`, `secring.gpg`, `secrets.yaml`/`.yml`/`.json`, chaves `id_*` (exceto `.pub`) nem arquivos `.pem`/`.key`/`.p12`/`.pfx`/`.ppk`/`.kdbx`/`.keystore`/`.jks`/`.tfstate`/`.tfvars`, inclusive cópia de backup/rotação do mesmo nome (`cert.pem.bak`/`.backup`/`.copy`/`.1`, `.netrc~`), nome conhecido com extensão extra (`credentials.json.txt`, `prod.tfvars.json`) e diretório de credencial em forma de backup (`.config/docker.bak`, `.config/gh.bak`); raiz da cópia dentro de diretório com nome proibido (`credentials/sub`, `prod.env/sub`) também recusa; variante com separador `-`/`_` do mesmo nome proibido (`.env-backup`, `.env_old`, `.ssh-old/config`, `.config/gh-old/hosts.yml`, `cert.pem-old`, `credentials-old`, `secrets-old.yaml`, `id-rsa`), nome partido por invisível, com ponto fullwidth, homóglifo cirílico/grego ou acento pré-composto, variante com separador de pontuação (`+`, `=`, `:`, `#`, `@`, `;`, `,` etc.), qualificador final/versão/ano (`credentials-final`, `secrets-2026.yaml`), prefixo de variante (inclusive com ponto, `my.secrets.yaml`), sufixo numérico colado, chave `id-rsa2`/`id.rsa`, `envrc`/`prod.envrc` e ponto de montagem (inclusive bind mount do mesmo sistema de arquivos) ou outro sistema de arquivos dentro da cópia — ou a própria raiz da cópia como ponto de montagem, bind mount de diretório do host ou outro sistema de arquivos montado nela atrás de nome inocente — também recusam, sem ecoar o nome recusado; nome de ponto de montagem com byte não UTF-8 casa com a raiz (surrogateescape) e mountinfo presente mas ilegível, vazio/mascarado ou sem a montagem de `/` recusa em vez de virar "sem montagem", e mountinfo forjado/mascarado também recusa (ausente no Linux, symlink ou arquivo especial no lugar, linha malformada, ponto de montagem ou raiz relativos/não canônicos, escape octal fora dos quatro do kernel, separador forjado — espaço, NBSP ou tabulação crus no nome truncando o caminho, campo omitido/deslocado, opções sem `rw`/`ro` inicial, id não ASCII ou com zero à esquerda, sufixo de apagado sem caminho, byte NUL, mountinfo truncado sem quebra final, super-opções forjadas, `rw,ro` contraditórios, campo opcional repetido ou `:0`, escape fora dos quatro do kernel na fonte/opções, tabulação crua, tipo de sistema de arquivos forjado, opções duplicadas ou com valor vazio, id desmedido, id de montagem 0, major:minor 0:0, campo opcional em combinação ou ordem que o kernel não emite (unbindable com shared/master, propagate_from sem master, ordem fora de shared/master/propagate_from/unbindable) e chave de opção começando com dígito/pontuação ou terminando em pontuação, modo contraditório codificado em valor (`rw,ro=x`/`ro,rw=x` em opções ou super-opções; divergência entre os campos segue legítima em bind remount), flag genérica sem valor com valor (`nosuid=x`, `sync=x`, `relatime=x`), caixa alta (`RW`, `Ro=x`) ou par contraditório no mesmo campo (`suid,nosuid`, `sync,async`, `relatime,noatime`, `diratime,nodiratime`), par contraditório de sistema de arquivos específico no mesmo campo (`discard,nodiscard`, `discard=async,nodiscard`, `barrier=1,nobarrier`, `hard,soft`, `ssd,nossd`, `compress=zstd,nocompress`, `quota,noquota`), flag específica com valor (`hard=x`, `nodiscard=x`) ou em caixa alta (`DISCARD`, `Hard`), eixo de sinônimos do mesmo estado (`user_xattr/nouserxattr`, `grpid/sysvgroups`, `acl/posixacl`, `usrquota/uquota`) e sinônimo NFS de chave distinta (`proto=tcp` com `udp`, `proto=rdma` com `rdma`, `mountproto=` com flag de transporte, `vers=` com `nfsvers=`, `actimeo=` com tempo individual), lado de par com valor (`load=x`, `quota=x`, `swap=x`), pares `largeio/nolargeio`, `ikeep/noikeep`, `sign/nosign`, `orphan_file/noorphan_file`, `localio/nolocalio`, `rwpidforward/norwpidforward`, `data_flush/nodata_flush`, `mfsymlinks/sfu` e sinônimo do mesmo estado (`disable_roll_forward` com `norecovery`, `noquota` com `uqnoenforce`, `quota` com tipo de quota), sinônimo de valor de eixo (`cache=` do CIFS com `directio`/`forcedirectio`/`strictcache`/`loose`/`fscache`/`fsc`, `allow_other` com `allow_root`, `rescue=` com a flag de mesmo nome), valor fora do domínio fechado das chaves enumeradas (`fsync=x`, `case=x`, `cache=x`, `rescue=x`, `data=x`, `errors=x`, `compress=x`, `proto=TCP`, caixa alta no valor; `compress=zstd:3` e `vers=4.2` legítimos) e chave só com valor em forma de flag (`cache`, `data`, `proto`, `xprtsec`, `mode` sem valor), domínio das chaves enumeradas restantes (`xprtsec=x`, `minorversion=9`, `recover_session=x`, `write_from_replica=x`), valor numérico/octal forjado (`uid=x`, `port=x`, `mode=999`, `umask=888`; `size=50%` e `mode=1777` legítimos) e sinônimo `trans=tcp` com a flag `tcp`, domínio das chaves de valor livre (`cache_strategy=x`, `threads=x`, `hash=x`, `type=x`, caixa alta no valor, forma de flag sem valor; `cache_strategy=readaround`, `threads=percpu`, `hash=siphash`, `type=9p`, `tz=UTC` legítimos), domínio restante do mesmo mecanismo (`mountvers=x`, `addr=x`, `afid=x`, forma de flag de `lowerdir`/`workdir`/`subvol`; `mountvers=3`, `addr=192.0.2.1`, `lowerdir=/a:/b` legítimos) — sem bloquear valor legítimo (`discard=async`, `barrier=1`, `compress=zstd`, `space_cache=v2`, `uuid=on`, `data=ordered`, `errors=remount-ro`, `dotsOK` do vfat) nem coexistência real (`ssd,ssd_spread`, `usrquota,grpquota,prjquota`, `compress_extension` com `nocompress_extension`) — e controle cru/CR/DEL em valor de opção/super-opção —, com linha e campo separados só como o kernel emite, para nome legítimo com NBSP/U+2028/form feed casar com o ponto de montagem real sem sobrebloqueio); diretório ilegível durante a varredura recusa em vez de ser pulado em silêncio; sem symlink nem arquivo especial; somente arquivos regulares, até 10.000 arquivos/diretórios, 512 MiB no total e 64 MiB por arquivo. A validação é por nome/caminho conhecido — não prova que um arquivo com outro nome não contenha segredo;
- exige o comando como argv com executável absoluto dentro da imagem e recusa shell como comando (`sh`, `bash` e afins, sem distinguir caixa e inclusive variante de nome como `bash5`/`sh.exe`/`rbash`/`mksh`/`pwsh`, e argumento com caractere de controle): invoca-se a ferramenta direta, sem comando montado a partir de texto gerado;
- monta somente a cópia validada como único mount gravável em `/workspace`, com o mesmo isolamento do runner de código (rede desligada, rootfs somente leitura, UID 65532, capabilities removidas, `no-new-privileges`, ambiente mínimo sem herança, log do daemon desligado, healthcheck da imagem desligado, namespaces privados, swap desligado) e limites de agente: 1 GiB de memória, 2 CPUs, 128 processos, tmpfs e `/dev/shm` de 64 MiB, 256 descritores, arquivo de até 64 MiB e timeout de até 900 s (padrão 300 s). A cópia precisa ser gravável pelo UID 65532 (propriedade/permissões ajustadas só na cópia descartável);
- não repassa stdout/stderr do agente: o resultado é o exit code e os arquivos alterados na cópia, que o operador confere como diff no host antes de qualquer integração. Sem `.git` nem credenciais, o contêiner não faz push/merge.
A validação de `addr=`, `clientaddr=` e `mountaddr=` também é estrita: IPv4/IPv6 passam pela biblioteca padrão `ipaddress`; nomes DNS só passam como nomes pontuados com rótulos ASCII válidos. IPv4 fora da faixa, IPv6 malformado e dígitos Unicode não são aceitos como endereços. O contrato preserva endereços IP válidos e DNS pontuado (último rótulo não numérico), sem tentar impor catálogo fechado aos valores legítimos de nome/caminho (`subvol=`, `device=`, `name=`, `domain=`, `context=`). O mesmo domínio fechado vale para versão de protocolo (`vers=`/`nfsvers=`/`mountvers=`/`minproto=`/`maxproto=`), nível de compressão por algoritmo (`zlib` 1–9, `zstd` −15..15, `lzo`/`no` sem nível), percentual até 100%, porta até 65535, `journal_ioprio=` 0–7 e `time_offset=` com sinal (−720..840); chave enumerada ou de nome só com valor (forma de flag de `checkpoint`/`mpol`/`huge`/`fsname`/`domain`/`usrjquota`/`compress_extension` e afins recusa) e mesmo estado em duas chaves (`compress_extension=` igual a `nocompress_extension=`, `local_lock=` com a flag `lock`) também recusam, sem bloquear `vers=4.2`, `vers=3.1.1`, `compress=zstd:15`, `size=100%`, `time_offset=-180` nem `iocharset=utf8` com a flag `utf8`. Na revisão da rodada das 11:35 o mesmo contrato passou a recusar também `compress=` com `compress-force=` no mesmo campo, mínimo acima do máximo (`minproto`/`maxproto`, tempos de cache NFS, `min_batch_time`/`max_batch_time`), valor da flag desligada (`nodiscard` com `discard_unit=`, `nocheck_int` com `check_int_print_mask=`), faixa restante (uid/gid até 4294967295, `tz=` −720..840 ou `UTC`, `nconnect=` 1–16, `threads=` a partir de 1 ou `percpu`, `logbufs=` 2–8, tamanho/bloco/`subvolid=` zero, `ratio=`/`metadata_ratio=`/`unusable_cap=` acima de 100), sufixo numérico fora da chave de tamanho (`uid=1000k`, `port=1k`), último rótulo DNS não alfabético (`addr=192.0.2.1k`) e caminho/nome forjado (`subvol=relativo`, `device=x`, `usrjquota=/etc/x`, `compress_extension=../x`), sem bloquear um lado só do eixo, faixa legítima, `size=1024k`, `logbsize=32k`, `subvol=/a/b` nem `usrjquota=aquota.user`. Na revisão da rodada das 12:05 o mesmo contrato passou a recusar também chave numérica/octal/enumerada restante com valor livre (`pipe_ino=x`, `nr_blocks=x`, `snapshot=x`, `map=x`, `fatal_errors=x`, `max_background=x`, `reserve_root=x`, `journal_dev=x`, `allow_utime=999`, `session=x`), flag restante com valor (`noforceuid=x`, `auto_unmount=x`, `noalign=x`, `dotsOK=x`), mesmo eixo em duas grafias (`strictsync` com `nostrictsync`, `forceuid` com `noforceuid`, `bsddf` com `minixdf`), `DOTSOK` fora da grafia mista canônica e porta zero, sem bloquear `pipe_ino=12345`, `nr_blocks=50%`, `noforceuid,noforcegid`, `map=normal`, `fatal_errors=panic`, `dotsOK` nem `port=2049`; a recusa de linha malformada cita só linha, tipo e chaves saneadas, sem caminho nem valor, para isolar variante legítima de runner sem afrouxar a regra. Consulte a evidência sintética `docs/evidencias/vtx-147-enderecos-nfs-2026-12-18.md`.

**Limite atual:** o mecanismo é executável e ensaiado no CI com agente sintético (seção 5), mas a imposição no runtime Cursor/VS Code e a execução de um agente real ainda não foram forçadas/ensaiadas — isso é o piloto VTX-279, na máquina de Samuel, e exige a imagem aprovada para o host. Não afirmar que os agentes já rodam isolados por padrão.

## 5. Testes e evidência

O teste de contrato em `tests/test_sandbox_codigo_ia.py` verifica dependências, controles documentais e limites. `tests/test_sandbox_execucao.py` cobre o runner de código com Docker simulado: digest, scratch de arquivo único, flags restritivas, falha fechada e tentativa de remoção por timeout. `tests/test_sandbox_agente.py` cobre o runner de agente com Docker simulado: único mount gravável, flags e limites de agente, recusas de segredo/`.git`/symlink/home/comando inseguro antes do Docker e remoção por timeout. Os testes simulados são verificação estática da montagem do comando; **não** executam Docker nem provam isolamento do kernel.

O ensaio real contra Docker Engine roda no CI (`.github/workflows/vtx-147-ensaio-sandbox.yml`, em PR que toca o runner, na `main` e semanal): a imagem é construída localmente no job a partir do Python do runner, sem pull de imagem alguma, e `scripts/ensaiar_sandbox_docker.py` executa sondas sintéticas pelo runner — execução básica como UID 65532, arquivo-canário do host e diretório de outro projeto inacessíveis, socket do Docker ausente, rede desligada, escrita restrita (rootfs/workspace somente leitura, `/tmp` noexec limitado), capabilities removidas com `no-new-privileges`, limites de memória/processos/CPU no cgroup, ambiente sem herança de canários plantados no host, namespace de PID próprio sem dispositivos do host, seccomp em modo filtro com bounding set de capabilities zerado, tetos de descritores/arquivo/core dump, timeout com remoção do contêiner sem resíduo e falha fechada com digest ausente. O mesmo job ensaia o perfil de agente com agente sintético em worktree descartável: escreve somente no workspace (resultado conferido no host), canário do host e socket inacessíveis, sem `.git`, rede desligada, ambiente sem herança, escrita fora do workspace recusada, `/dev/shm` sem execução e recusas fail-closed de cópia com `.env`, `.git` ou symlink antes do Docker. O resultado de cada run fica no log do job; sonda reprovada reprova o run.

Ainda pendem, nomeados: imagem aprovada para uso operacional no host de Samuel (o ensaio usa imagem construída no job, não uma imagem de produção aprovada); ensaio de um agente real (não sintético) em worktree descartável com essa imagem; e impor o wrapper ao runtime Cursor/VS Code, o que exige integração e decisão operacional próprias (piloto VTX-279). VTX-147 permanece em andamento até esses itens; o ensaio de CI prova os perfis dos runners, não que os agentes já rodam isolados por padrão.

## 6. Referências

- [Desenvolvimento seguro](desenvolvimento-seguro.md) (VTX-020).
- [Docker](../ferramentas/ci-cd/docker.md) (VTX-109).
- [Isolamento por cliente](isolamento-clientes.md).
- [Orientações de agentes de IA](../processos/orientacoes-agentes-ia.md), item 5.1.
- [Docker Engine security](https://docs.docker.com/engine/security/).
- [Docker run reference](https://docs.docker.com/reference/cli/docker/container/run/). Na revisão da rodada das 12:35 o mesmo contrato passou a recusar também componente `..` em caminho/nome (`upperdir=../x`, `lowerdir=/a/../b`, `snapdirname=../x`, `domain=../x`, `fsname=../x`, `name=../x`, `context=../x`), `namlen=` fora de 1–255, `rsize=`/`wsize=` acima de 16 MiB, zero em `timeo=`/`active_logs=`/`fragment=`/`sbsector=`/`block_unit=`/`max_connect=`, valor numérico acima de int64 e eixo NFSv4 com `minorversion=` ou protocolo de montagem (`vers=3,minorversion=1`, `vers=4,mountproto=tcp`), sem bloquear `lowerdir=/a:/b`, `vers=4.2,minorversion=2`, `vers=4.2,proto=udp`, `vers=3,proto=udp,mountproto=udp`, `name=systemd` nem `fsname=portal`.
