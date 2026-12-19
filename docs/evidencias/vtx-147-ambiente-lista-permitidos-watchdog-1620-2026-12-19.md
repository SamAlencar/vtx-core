# VTX-147 — ambiente da imagem por lista de permitidos (19/12/2026)

## Estado e base

Parcial nomeada (não concluída, `em andamento` preservado), produtor
Devi nos bastidores, watchdog das 16:20 de 2026-12-19
(America/Sao_Paulo), regra da vaga do orquestrador de Samuel:
produção em paralelo sem abrir PR; o orquestrador abre pela vaga.
Base: main `194ab589c62c20548c4ed48485c70a3761d5b500`, vaga ocupada
pelo PR 844 (método de integração/registros, outra frente, intocado)
e pacotes prontos atrás da vaga VTX-076, VTX-154, VTX-252, VTX-287,
VTX-030 e VTX-152, nenhum duplicado; área do sandbox disjunta de
todos e da plataforma de acompanhamento. Só dado sintético.

## Lacuna reproduzida

O pacote das 13:05 e as revisões do mesmo dia recusavam
`Config.Env` herdado por lista de proibidos (nome exato, prefixo e
trecho de segredo). Lista de proibidos é incompleta por construção:
sondagem só com sintético sobre a main aceitou nomes desconhecidos
que também redirecionam carregamento de código ou interpretador
dentro do contêiner — `LUA_INIT`/`LUA_PATH`, `BUN_OPTIONS`,
`PYTHONWARNINGS`, `COMPlus_Profiler`, `R_PROFILE_USER`,
`JULIA_LOAD_PATH`, `ERL_AFLAGS`, `GHC_PACKAGE_PATH`, `OCAMLPATH`,
`DOTNET_ADDITIONAL_DEPS` — e qualquer nome arbitrário
(`FOO_BAR`, `MINHA_VARIAVEL`) era herdado em silêncio, contra o
perfil de ambiente mínimo. Cada rodada anterior só acrescentava
variantes à lista; a classe não fecha por enumeração.

## Correção fail-closed, sem sobrebloquear imagem comum

Em `scripts/sandbox_codigo.py`, compartilhado pelos runners de
código e de agente, `_validar_config_imagem()` passa a conferir por
lista de permitidos, sem ecoar nome nem valor:

1. nome exato conhecido que não redireciona nada: sobrescrito pelas
   flags (`HOME`, `PATH`), localidade (`LANG`, `LANGUAGE`, `TZ`,
   `LC_*`), modo de runtime sem efeito de carga (`NODE_ENV`,
   `DEBIAN_FRONTEND`, `ASPNETCORE_ENVIRONMENT` e portas,
   `DOTNET_RUNNING_IN_CONTAINER`,
   `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT`, `container`, `TERM`,
   `USER`, `HOSTNAME`, `PWD`) ou metadado de imagem (`GPG_KEY`,
   `GPG_KEYS`, `PYTHON_GET_PIP_URL`, `*_VERSION`/`*_SHA256`);
2. metadado com trecho de segredo no nome recusa mesmo assim
   (`TOKEN_VERSION`, `SECRET_SHA256`);
3. nome desconhecido, em caixa fora da conhecida (`lang`),
   duplicado, malformado, com controle no valor (quebra de linha
   disfarçando segunda variável) ou acima dos tetos de 64 entradas
   e 4.096 caracteres por entrada recusa;
4. `Config.Volumes` declarado segue recusado, como antes.

Sem sobrebloqueio: controles de imagem comum aprovada passam
(`PATH`, `HOME`, `LANG`/`LC_ALL`, `TZ`, `NODE_ENV`,
`PYTHON_VERSION`, `PYTHON_PIP_VERSION`, `PYTHON_GET_PIP_SHA256`,
`PYTHON_GET_PIP_URL`, `NODE_VERSION`, `YARN_VERSION`,
`JAVA_VERSION`, `GPG_KEY`/`GPG_KEYS`, `DEBIAN_FRONTEND`,
`container`), `Env`/`Volumes` nulos ou vazios passam — inclusive a
imagem do ensaio real de CI, construída por `docker import` sem
ambiente nem volume declarados. Imagem aprovada com nome fora da
lista (por exemplo `JAVA_HOME` ou `PHP_INI_DIR`, já recusados ou
herdados em silêncio antes) exige ampliar a lista em revisão,
nunca herança silenciosa; essa é a troca deliberada da lista de
proibidos pela de permitidos.

Regressão ampliada no mesmo
`test_ambiente_e_volume_da_imagem_falham_fechado` de
`tests/test_sandbox_execucao.py`: 17 nomes novos recusados sem ecoar
valor, controle no valor, tetos de entradas/tamanho recusados e
controles legítimos ampliados aceitos, mantidas todas as recusas
anteriores. Local na árvore da main: os três arquivos do sandbox
30/30 (`test_sandbox_execucao`, `test_sandbox_codigo_ia`,
`test_sandbox_agente`), `py_compile` ok; `ruff` indisponível local
declarado (lint no CI); suíte completa e ensaio Docker real no CI
da HEAD exata, na revisão independente.

## Reconciliação de estado

- Mestre `backlog/projeto.yaml`: VTX-147 preservada `em andamento`,
  nota com este pacote, pendências anteriores inalteradas.
- Diário `backlog/2026-12-19.yaml`: uma entrada `em andamento`,
  nota deste pacote acrescentada à entrada existente.
- Guia `knowledge/seguranca/sandbox-codigo-ia.md` e
  `knowledge/INDEX.md` atualizados; ROADMAP fora do diff (status,
  título e entregável inalterados; paridade no gate de qualidade).
- Frequência: registro do produtor
  (`2026-12-19-vtx-147-produtor-ambiente-lista-permitidos-watchdog-1620`)
  em união, ids únicos. Registra arquivos consultados ou
  reutilizados, não usuários nem tráfego.

## Declaração de reuso

Reutilizados: `scripts/sandbox_codigo.py` (validação de imagem e
flags compartilhadas pelos dois runners),
`tests/test_sandbox_execucao.py`, `tests/test_sandbox_codigo_ia.py`
e `tests/test_sandbox_agente.py` (Docker simulado),
`knowledge/seguranca/sandbox-codigo-ia.md`, a evidência anterior da
VTX-147 sobre ambiente da imagem e os validadores
`validar_backlog.py`/`validar_index.py`. Lacuna procurada e não
encontrada: contrato anterior por lista de permitidos — só havia a
lista de proibidos, incompleta por construção. `ruff` local não
encontrado.

## Pendência nomeada inalterada

Dono Samuel: imagem aprovada para o host, ensaio de agente real em
worktree descartável com essa imagem e imposição do wrapper ao
runtime Cursor/VS Code (piloto VTX-279). Sem A2 executada, custo,
publicação, segredo, dado real ou pessoal, ou mudança
administrativa. Produtor não revisa nem mescla o próprio pacote;
ao abrir pela vaga, revisor independente sincroniza em união se a
main avançar e dá veredito na HEAD final exata com CI integral
verde.
