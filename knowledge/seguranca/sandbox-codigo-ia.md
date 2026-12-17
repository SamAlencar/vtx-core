# Sandbox local para código de IA e agentes

> VTX-147 · F13 · Base técnica liberada pela decisão A2-2026-002. Dependências internas VTX-020 e VTX-109 concluídas. Este documento define o padrão; não afirma que o runtime dos editores já esteja forçado a usá-lo.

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
  --pull=never --rm \
  --network=none --read-only \
  --cap-drop=ALL --security-opt=no-new-privileges:true \
  --log-driver=none --ipc=private --cgroupns=private \
  --ulimit nofile=64:64 --ulimit fsize=16777216:16777216 --ulimit core=0:0 \
  --env=HOME=/tmp --env=PATH=/usr/bin:/bin \
  --env=PYTHONNOUSERSITE=1 --env=PYTHONDONTWRITEBYTECODE=1 \
  --pids-limit=64 --memory=256m --cpus=1 \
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
- limites fixos de 30 s, 256 MiB, 1 CPU e 64 processos; descritores (64), tamanho de arquivo (16 MiB) e core dump (0) também têm teto.
- ambiente mínimo explícito (`HOME=/tmp`, `PATH` fechado, sem site-packages do usuário): nada é herdado do ambiente do host e variáveis da imagem não redirecionam `HOME`/`PATH`.
- `--log-driver=none`: a saída do código não confiável não vai para o log do daemon; namespaces de IPC e cgroup privados.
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
- fixa rede desligada, rootfs read-only, usuário não root, capabilities removidas, no-new-privileges, log do daemon desligado, namespaces de IPC/cgroup privados, ambiente mínimo sem herança do host e limites de CPU, memória, processos, descritores, arquivo, core dump e tempo;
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

**Limite atual:** este perfil é prescritivo. A configuração de Cursor/VS Code e a execução real dos agentes ainda não foram forçadas/ensaiadas neste PR. Não afirmar que os agentes já rodam isolados.

## 5. Testes e evidência

O teste de contrato em `tests/test_sandbox_codigo_ia.py` verifica dependências, controles documentais e limites. `tests/test_sandbox_execucao.py` cobre o runner com Docker simulado: digest, scratch de arquivo único, flags restritivas, falha fechada e tentativa de remoção por timeout. Os testes simulados são verificação estática da montagem do comando; **não** executam Docker nem provam isolamento do kernel.

O ensaio real contra Docker Engine roda no CI (`.github/workflows/vtx-147-ensaio-sandbox.yml`, em PR que toca o runner, na `main` e semanal): a imagem é construída localmente no job a partir do Python do runner, sem pull de imagem alguma, e `scripts/ensaiar_sandbox_docker.py` executa sondas sintéticas pelo runner — execução básica como UID 65532, arquivo-canário do host e diretório de outro projeto inacessíveis, socket do Docker ausente, rede desligada, escrita restrita (rootfs/workspace somente leitura, `/tmp` noexec limitado), capabilities removidas com `no-new-privileges`, limites de memória/processos/CPU no cgroup, ambiente sem herança de canários plantados no host, namespace de PID próprio sem dispositivos do host, seccomp em modo filtro com bounding set de capabilities zerado, tetos de descritores/arquivo/core dump, timeout com remoção do contêiner sem resíduo e falha fechada com digest ausente. O resultado de cada run fica no log do job; sonda reprovada reprova o run.

Ainda pendem, nomeados: imagem aprovada para uso operacional no host de Samuel (o ensaio usa imagem construída no job, não uma imagem de produção aprovada); ensaio de um agente real em worktree descartável; e impor o wrapper ao runtime Cursor/VS Code, o que exige integração e decisão operacional próprias (piloto VTX-279). VTX-147 permanece em andamento até esses itens; o ensaio de CI prova o perfil do runner, não que os agentes já rodam isolados.

## 6. Referências

- [Desenvolvimento seguro](desenvolvimento-seguro.md) (VTX-020).
- [Docker](../ferramentas/ci-cd/docker.md) (VTX-109).
- [Isolamento por cliente](isolamento-clientes.md).
- [Orientações de agentes de IA](../processos/orientacoes-agentes-ia.md), item 5.1.
- [Docker Engine security](https://docs.docker.com/engine/security/).
- [Docker run reference](https://docs.docker.com/reference/cli/docker/container/run/).
