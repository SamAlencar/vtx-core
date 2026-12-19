# VTX-302 — tetos estruturais do auditor (watchdog 18:05, 2026-12-19)

Parcial nomeada (não concluída, `em andamento` preservado). Produtor
Devi nos bastidores, regra da vaga do orquestrador de Samuel
(produção em paralelo sem abrir PR), sobre a `main`
`2056bc35c5cadc83004d2969852bb19ead609455`, fila reconfirmada pela
API antes de produzir: único PR aberto #847 VTX-154 em revisão
corretora, intocado; pacotes prontos atrás da vaga VTX-252, VTX-287
concluída, VTX-030, VTX-152, VTX-147, VTX-051, VTX-310, VTX-251 e
VTX-309, nenhum duplicado; plataforma de acompanhamento intocada.
Só dado sintético; sem A2, custo, publicação, segredo, dado real ou
pessoal nem mudança administrativa.

## Sondagem (só sintético, reproduziu antes da correção)

O auditor de superfícies públicas
(`scripts/auditar_superficies_publicas.py`) é somente-leitura, mas a
superfície do próprio auditor estava aberta:

- **Custo quadrático em corrida longa**: `contar_padroes` sobre
  200 mil caracteres sem espaços não terminava em 60 s (antes:
  2 mil caracteres já custavam ~1 s; nome de entrada de 5 mil
  caracteres, 6,6 s). Causas: chave de atribuição, local de e-mail,
  nome de função `getenv`/fallback/ternário e esquema de URL sem
  teto nem fronteira, tentados em cada posição da corrida. Um
  artefato com entrada minificada/base64 de até 5 MB travaria a
  cobertura contínua em vez de virar lacuna.
- **Nome ecoado sem saneamento**: nome de entrada/branch/workflow
  com ANSI, quebra de linha, bidi (U+202E), invisível (U+200B),
  uso privado ou 5 mil caracteres saía verbatim no relatório,
  forjando linha de achado e poluindo o terminal.
- **Redirect não validado**: `get_bytes` seguia qualquer
  `Location`, inclusive `file://` (o `urlopen` lê arquivo local) e
  host interno, a partir de resposta forjada.
- **Download e JSON sem teto**: `resposta.read()` sem limite em
  artefato/log e na API; zip/tar sem teto de entradas nem de bytes
  escaneados (cada entrada até 5 MB, sem fim).
- **CLI sem validação**: `--repo` com `../`/controle montava outro
  caminho da API com o token e ecoava texto livre; `--amostra-*`
  sem teto baixava artefatos/logs sem limite.

## Correção fail-closed no mesmo auditor

- Chave de atribuição com teto de 128 por segmento e até 16
  segmentos, e-mail com local/rótulo nos tetos RFC, nome de função
  e esquema de URL com teto — todos com lookbehind de fronteira
  (`--api-key` segue alcançado). Digest/MAC/ternário/XML com trecho
  intermediário limitado. Depois: corrida de 200 mil caracteres em
  ~0,25 s (`x`), ~0,8 s (`a-a-a-`), ~1,2 s (`a.a.a.`), e segredo
  após corrida de 50 mil caracteres continua contado.
- `_nome_seguro` devolve marcador sem ecoar nome com
  controle/invisível/não atribuído/uso privado/separador de
  linha-parágrafo ou acima de 200 caracteres, contando padrões do
  nome antes; nome acentuado comum segue exibido.
- Redirect só HTTPS, sem credencial na URL, porta 443 ou ausente,
  host `api.github.com`/`github.com`/`*.githubusercontent.com`/
  `*.blob.core.windows.net`, um salto só e sem token; fora disso,
  lacuna nomeada no chamador.
- Tetos: download 64 MB, JSON 10 MB, 5.000 entradas e 64 MB
  escaneados por zip/tar, amostra de artefatos/logs até 20,
  `--repo` só `OWNER/REPO` válido. Excedente vira lacuna nomeada,
  nunca truncamento mudo nem ausência alegada.

## Evidência

- Regressões novas em `tests/test_auditar_superficies_publicas.py`
  (classe `TestTetosEstruturais`, 6 testes): corrida longa sem
  travar com segredo após ela contado, controles positivos e
  negativos de detecção preservados, nome com controle/invisível/
  longo não ecoado com acentuado exibido, redirect recusado
  (`file://`, HTTP, host interno, credencial, sufixo forjado,
  porta estranha) e aceito (armazenamento GitHub/Azure), zip acima
  do teto de entradas como lacuna, CLI recusando `--repo` inválido
  e amostra acima do teto.
- Local: `tests.test_auditar_superficies_publicas` 13/13 e
  `tests.test_vtx302_auditor_superficies` 52/52; equivalência de
  contagens com o auditor anterior conferida em 19 casos sintéticos
  positivos/negativos (iguais); `py_compile` ok; ruff indisponível
  local declarado; CI integral na revisão independente da HEAD
  exata.
- ROADMAP regenerado pelo gerador e idêntico ao da `main` (39
  pendentes, status inalterado), fora do diff.

## Declaração de reuso

- Reaproveitado: o próprio auditor e suas duas suítes existentes
  (mesmo contrato de lacuna nomeada e nome seguro), o padrão de
  teto/fail-closed dos pacotes watchdog do dia e o registro de
  frequência em união de ids.
- Consultado: evidências VTX-302 de 2026-12-18, diário e mestre da
  VTX-302 (escopo corrigido por Samuel em 2026-12-19: repositórios
  fora dos projetos da VTX fora da tarefa), `knowledge/ROADMAP.md`.
- Lacuna: nenhum validador pronto de redirect/teto existia no
  repositório para este cliente; a guarda nasceu no próprio
  auditor, com teste.

## Pendência nomeada inalterada (dono: Samuel, A2)

Proteção de branch B-09, token de leitura para alertas no
agendamento (403 segue lacuna, nunca zero) e escopo de inspeção de
logs/artefatos. Produtor não abre PR nem revisa/mescla o próprio
pacote; o orquestrador abre pela vaga quando liberar, sincronizando
em união se a `main` avançar.
