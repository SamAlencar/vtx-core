# VTX-147 — ambiente e volume herdados da imagem (19/12/2026)

## Estado e base

Parcial nomeada (não concluída), produtor Devi nos bastidores,
watchdog das 13:05 de 2026-12-19 (America/Sao_Paulo), regra da vaga
do orquestrador: pacote inteiro sem abrir PR, aguardando a vaga.
Base inicial: main `9b51c3dc1cfca2b9c5bc8cb12a364341754778e3`,
com #836 VTX-203 e #837 VTX-300 abertos; durante a produção o
#836 mesclou e o pacote foi sincronizado em união sobre a main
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
