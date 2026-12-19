# VTX-147 — ambiente e volume herdados da imagem (19/12/2026)

## Estado e base

Parcial nomeada (não concluída), produtor Devi nos bastidores,
watchdog das 13:05 de 2026-12-19 (America/Sao_Paulo), regra da vaga
do orquestrador: pacote inteiro sem abrir PR, aguardando a vaga.
Base inicial: main `9b51c3dc1cfca2b9c5bc8cb12a364341754778e3`,
com #836 VTX-203 e #837 VTX-300 abertos; durante a produção o
O PR #836 mesclou e o pacote foi sincronizado em união sobre a main
`1d27274a8a23c988d7602ece1244577c5a2ffcc0`, restando o #837
VTX-300 na fila, compartilhando backlog/diário/INDEX/frequência,
sem disjunção, nenhum PR novo. Área disjunta e fora dos pacotes
prontos aguardando a vaga.
Só dado sintético.

## Lacuna reproduzida

As flags de isolamento só sobrescrevem `HOME`, `PATH`,
`PYTHONNOUSERSITE` e `PYTHONDONTWRITEBYTECODE`. O restante de
`Config.Env` da imagem é herdado pelo contêiner, e
`validar_imagem_local()` nem inspecionava `Config.Env` ou
`Config.Volumes` (sondagem com Docker simulado sobre a main:
imagem aceita sem pedir a configuração). Consequências reais:

- `LD_PRELOAD`/`LD_LIBRARY_PATH`, `PYTHONPATH`/`PYTHONSTARTUP`,
  `NODE_OPTIONS`, `JAVA_TOOL_OPTIONS`, `GIT_SSH_COMMAND` e afins na
  imagem redirecionariam carregamento de código ou interpretador
  dentro do perfil que se declara mínimo, inclusive apontando para
  o workspace gravável do runner de agente;
- nome de segredo na imagem (`*_API_KEY`, `*_TOKEN`, `*_PASSWORD`,
  `AWS_ACCESS_KEY_ID`) entraria no contêiner, contra a regra de
  nenhum segredo no sandbox;
- `Config.Volumes` criaria volume anônimo gravável fora do único
  mount permitido e fora dos limites de tmpfs.

Sobrescrever com valor vazio não resolve: `PYTHONPATH=` vazio põe o
diretório corrente em `sys.path` (conferido localmente). A correção
é recusar a imagem.

## Correção fail-closed, sem sobrebloquear imagem aprovada

Em `scripts/sandbox_codigo.py`, compartilhado pelos runners de
código e de agente: o `image inspect` passa a pedir também
`Config.Env` e `Config.Volumes`, parseados como JSON sequencial
(excedente ou malformado recusa), e `_validar_config_imagem()`
recusa, sem ecoar nome nem valor:

1. `Config.Volumes` não vazio ou de tipo inesperado;
2. entrada de ambiente malformada, nome inválido ou duplicado;
3. nome proibido exato (carregador/interpretador/proxy/confiança:
   `PYTHONPATH`, `NODE_OPTIONS`, `JAVA_TOOL_OPTIONS`,
   `GIT_SSH_COMMAND`, `HTTPS_PROXY`, `OPENSSL_CONF` e afins),
   prefixo `LD_`/`DYLD_`, ou trecho de segredo (`API_KEY`,
   `ACCESS_KEY`, `PRIVATE_KEY`, `CREDENTIAL`, `PASSWORD`, `PASSWD`,
   `SECRET`, `TOKEN`), sem distinguir caixa.

Sem sobrebloqueio: variável comum de imagem aprovada passa
(`PATH`/`HOME` sobrescritos pelas flags, `LANG`, `PYTHON_VERSION`,
`GPG_KEY`, `PYTHON_GET_PIP_SHA256`), `Env`/`Volumes` nulos ou
vazios passam — inclusive a imagem do ensaio real de CI, construída
por `docker import` sem ambiente nem volume declarados.

Regressão nova
`test_ambiente_e_volume_da_imagem_falham_fechado` em
`tests/test_sandbox_execucao.py`: 12 nomes proibidos recusados sem
ecoar valor, volume declarado/de tipo errado, entrada malformada,
nome inválido, duplicado e `Env` não lista recusados, controles
legítimos aceitos. Mocks de `image inspect` dos dois runners
atualizados para a nova forma. Local: `test_sandbox_execucao` +
`test_sandbox_codigo_ia` 14/14, `test_sandbox_agente` 16/16,
`validar_backlog.py`/`validar_index.py` ok, `py_compile` ok;
`ruff` indisponível local declarado (lint no CI); suíte completa
e ensaio Docker real no CI da HEAD exata, na revisão independente.

## Reconciliação de estado

- Mestre `backlog/projeto.yaml`: VTX-147 preservada `em andamento`,
  nota com este pacote, pendências anteriores inalteradas.
- Diário `backlog/2026-12-19.yaml`: uma entrada `em andamento`.
- Guia `knowledge/seguranca/sandbox-codigo-ia.md` (§3/§4/§5) e
  `knowledge/INDEX.md` atualizados; ROADMAP fora do diff (status,
  título e entregável inalterados; paridade no gate de qualidade).
- Frequência: registro do produtor
  (`2026-12-19-vtx-147-produtor-ambiente-imagem-watchdog-1305`) em
  união, 666 ids únicos. Registra arquivos consultados ou
  reutilizados, não usuários nem tráfego.

## Declaração de reuso

Reutilizados: `scripts/sandbox_codigo.py` (validação de imagem e
flags compartilhadas), `tests/test_sandbox_execucao.py` e
`tests/test_sandbox_agente.py` (Docker simulado),
`knowledge/seguranca/sandbox-codigo-ia.md`,
`.github/workflows/vtx-147-ensaio-sandbox.yml` (imagem do ensaio por
`docker import`, sem `Env`/`Volumes`), evidência anterior da
VTX-147 e os validadores `validar_backlog.py`/`validar_index.py`.
Lacuna procurada e não encontrada: contrato anterior cobrindo
ambiente/volume herdados da configuração da imagem — só havia
cobertura de ambiente do host. `ruff` local não encontrado.

## Pendência nomeada inalterada

Dono Samuel: imagem aprovada para o host, ensaio de agente real em
worktree descartável com essa imagem e imposição do wrapper ao
runtime Cursor/VS Code (piloto VTX-279). Sem A2 executada, custo,
publicação, segredo, dado real ou pessoal, ou mudança
administrativa. Produtor não revisa nem mescla o próprio pacote;
ao abrir pela vaga, revisor independente sincroniza em união se a
main avançar e dá veredito na HEAD final exata com CI integral
verde.

## Sincronização da vaga (orquestrador, 13:36)

Fila zerada após o merge do #837; pacote aberto pela vaga do
orquestrador sobre a main `1df7fc502f569194d1a5397bd45c8e9f41d916c6`,
sincronizado em união sem reversão: arquivos do #837 preservados,
diário com as entradas VTX-300 e VTX-147, INDEX/mestre em união e
frequência em união com 670 ids únicos. Pacotes anteriores citados
sem branch pronta (método 1 PR, evento JSON, registros por projeto,
concepção chat/HTML, exclusão do gerador de previsão, kanban/Gantt)
não tinham branch/HEAD pronta no estado nem nas branches recentes;
VTX-250 segue atrás, sem disjunção. Abertura não é revisão nem
veredito: revisor independente será despachado pelo orquestrador.

## Revisão independente (revisor corretor, 2026-12-19)

HEAD despachada `c7935a75c05a9d49698c13bfd496b14309fdde78` sobre a
main `1df7fc502f569194d1a5397bd45c8e9f41d916c6`, único PR aberto,
etiqueta `precisa do Samuel`, sem comentário nem veredito anterior.
CI vermelho corrigido no mesmo PR: `lint-markdown` MD018 na linha
inicial desta evidência que começava com o número do PR mesclado.

Sondagem limitada só com sintético da mesma classe (ambiente herdado
da imagem) reproduziu variantes ainda aceitas e fechadas fail-closed
no mesmo validador, sem ecoar nome nem valor: caminho/base do
interpretador (`PYTHONUSERBASE`, `PYTHONSAFEPATH`, `CLASSPATH`),
configuração e executável do git (`GIT_CONFIG_*`, `GIT_EXEC_PATH`,
`GIT_TEMPLATE_DIR`, `GIT_DIR`/`GIT_WORK_TREE`), confiança
(`SSL_CERT_FILE`/`SSL_CERT_DIR`, `REQUESTS_CA_BUNDLE`,
`CURL_CA_BUNDLE`, `GIT_SSL_CAINFO`, `OPENSSL_MODULES`), índice de
pacote (`PIP_INDEX_URL` e afins, `NPM_CONFIG_REGISTRY`,
`GOPROXY`/`GOFLAGS`), carregador e
opções de build (`GLIBC_TUNABLES`, `GCONV_PATH`, `MAVEN_OPTS`/
`GRADLE_OPTS`/`SBT_OPTS`/`ANT_OPTS`, `DOTNET_STARTUP_HOOKS`/`CORECLR_*`,
`CC`/`CXX`/`LD`, `RUSTC_WRAPPER`), redirecionamento de temporário e
configuração (`TMPDIR`, `XDG_CONFIG_HOME`/`XDG_DATA_HOME`,
`KUBECONFIG`, `DOCKER_CONFIG`, `KRB5_CONFIG`, `CURL_HOME`, `WGETRC`,
`CARGO_HOME`) e sinônimo de segredo sem separador (`APIKEY`,
`SSH_KEY`, `SESSION`, `COOKIE`, `BEARER`, `MNEMONIC`). Controles de
imagem aprovada seguem aceitos (`PATH`, `HOME`, `LANG`,
`PYTHON_VERSION`, `GPG_KEY`, `PYTHON_GET_PIP_SHA256`); regressão
ampliada no mesmo teste. Declaração de reuso do revisor: mesmos
arquivos do produtor (validador, testes do sandbox com Docker
simulado, guia, validadores de backlog/INDEX); lacuna procurada:
contrato anterior para essas variantes — não havia. `ruff`
indisponível local declarado; lint e CI integral/ensaio Docker real
na HEAD final exata. Parcial nomeada preservada, pendência dono
Samuel inalterada: imagem aprovada, agente real e VTX-279.

Correção adicional do revisor após o CI da primeira correção: o
ensaio Docker real (`ensaio-docker-real`) falhou também na HEAD
despachada — a imagem importada localmente era recusada como
indisponível, porque o inspect por campos do template
(`Config.Env`/`Config.Volumes`) não tolera configuração ausente na
imagem de `docker import`. O inspect passa a pedir o JSON integral
(`{{json .}}`): `Config`/`Env`/`Volumes` ausentes viram `None`,
tipo inesperado recusa fail-closed e a validação de ambiente/volume
segue a mesma; mocks dos dois runners atualizados, incluindo imagem
local sem `Config` como regressão. Local: 30/30 nos três arquivos de
teste do sandbox, validadores ok, `ruff` indisponível local
declarado; ensaio real na HEAD final exata.

O `unittest` dessa HEAD falhou só nos dois testes de frequência: a
descrição de lacuna do registro do revisor tinha 241 caracteres,
acima do teto de 240 do esquema; encurtada sem apagar o sentido,
frequência em união com 671 ids únicos.

Continuação da revisão independente (revisor corretor, watchdog das
13:50, HEAD despachada `9161e081be4dc39c9f1f40154158ec348acfa20f`,
revisor anterior cancelado após as três correções acima, sem
veredito/merge, reconciliado sem duplicar): sondagem limitada só com
sintético da mesma classe reproduziu variantes ainda aceitas e
fechadas fail-closed no mesmo validador, sem ecoar nome nem valor —
execução via editor/pager/askpass (`GIT_ASKPASS`, `PROMPT_COMMAND`,
`LESSOPEN`, `EDITOR`/`VISUAL`/`PAGER`/`SHELL` e afins), casa e cache
de toolchain (`JAVA_HOME`, `GEM_HOME`, `GOPATH`/`GOROOT`, `CARGO`,
`VIRTUAL_ENV`, `PYTHONPYCACHEPREFIX` e afins), confiança desligada
(`NODE_TLS_REJECT_UNAUTHORIZED`, `GIT_SSL_NO_VERIFY`,
`PYTHONHTTPSVERIFY`), índice alternativo (`UV_INDEX_URL` e afins,
`PIP_CONFIG_FILE`, `NPM_CONFIG_USERCONFIG`), proxy restante
(`FTP_PROXY`/`SOCKS_PROXY`) e segredo em outra grafia
(`PASSPHRASE`/`PASSCODE`/`SIGNING_KEY`/`DATABASE_URL`/
`SSH_AUTH_SOCK`). Controles de imagem aprovada seguem aceitos
(`PATH`, `HOME`, `LANG`, `TZ`, `NODE_ENV`, `PYTHON_VERSION`,
`JAVA_VERSION`, `GPG_KEY`, `PYTHON_GET_PIP_SHA256`); regressão
ampliada no mesmo teste (18 recusadas novas, 3 controles novos).
Local: 30/30 nos três arquivos de teste do sandbox, `py_compile` e
validadores ok, `ruff` indisponível local declarado; CI integral e
ensaio Docker real na HEAD final exata. Declaração de reuso do
revisor: mesmos arquivos do produtor e do revisor anterior
(validador, testes do sandbox com Docker simulado, guia,
validadores de backlog/INDEX); lacuna procurada: contrato anterior
para essas variantes — não havia. Parcial nomeada, `em andamento` e
etiqueta preservados; pendência dono Samuel inalterada: imagem
aprovada, agente real e runtime Cursor/VS Code (VTX-279).
