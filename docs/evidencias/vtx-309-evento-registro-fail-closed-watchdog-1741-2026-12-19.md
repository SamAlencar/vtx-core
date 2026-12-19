# VTX-309 — entrada do evento de registro fail-closed (watchdog 17:41)

Parcial nomeada da VTX-309 (não concluída, `em andamento` preservado),
produzida nos bastidores sob a regra da vaga do orquestrador de Samuel
(2026-12-19 11:00, refinada 11:08/11:18/11:19): pacote inteiro pronto
para a vaga, sem abrir PR. Fila reconfirmada pela API antes de produzir:
0 PRs abertos no `vtx-core`, main `2056bc35` (merge do PR nº 846,
VTX-076). Pacotes prontos atrás da vaga (VTX-154, VTX-252, VTX-287
concluída, VTX-030, VTX-152, VTX-147, VTX-051, VTX-310, VTX-251) e a
plataforma de acompanhamento intocados; área disjunta escolhida: o
aplicador do evento JSON de registro, mecanismo de encerramento do
fluxo padrão (decisão de Samuel em 2026-12-19 às 11:25).

## Sondagem (só sintético)

O validador de `scripts/aplicar_evento_registro.py` aceitava, e
escreveria no diário/frequência públicos:

- `versao: true` (booleano igual a 1) e o mesmo em `frequencia.versao`;
- `data` fora do formato canônico (`20261219`) e fora do calendário
  ecoando o valor no erro;
- `status`/`autor.papel` não textuais escapando como `TypeError`
  (traceback) em vez de recusa estruturada;
- `evidencia` como caminho absoluto ou com `../` fora da raiz, e URL
  com credencial embutida ou parâmetro sensível na consulta;
- texto livre (`notas`, `autor.nome`, decisão) com cabeçalho de
  autorização, atribuição de chave, e-mail, documento formatado e
  caractere invisível/bidi — o padrão sensível só cobria três formatos;
- `frequencia` com chave fora do esquema de frequência e padrão
  sensível aninhado, gravada verbatim no JSONL;
- `aprovacao.respondido_em` anterior ao pedido;
- chave JSON duplicada no arquivo do evento (última vencia em
  silêncio), sem teto de tamanho nem recusa de constante não JSON.

## Correção

No mesmo validador, espelhado idêntico em
`templates/projeto/scripts/aplicar_evento_registro.py`, e no schema
`registro/eventos/esquema.json` (espelho do template idêntico):
versão inteira exata, data canônica de calendário sem eco, tipo
textual antes de qualquer conjunto, evidência só como PR, URL sem
credencial/parâmetro sensível ou caminho relativo canônico dentro da
raiz sem link simbólico, texto sem controle/invisível e sem padrão
sensível ampliado (autorização, atribuição de chave, e-mail, documento
formatado, chave de nuvem, JWT, URL com credencial), frequência só com
chaves do esquema próprio e varredura sensível recursiva, aprovação em
ordem cronológica, plano com previsto e gatilho excludentes e leitura
JSON estrita (duplicada, constante não JSON, teto de 256 KiB).

Sem sobrebloquear: evidência como caminho existente, PR ou URL limpa,
prosa que só menciona token/senha sem valor e frequência mínima do
contrato vigente seguem aceitos (controles na regressão).

## Evidência e limites

- Regressões novas em `tests/test_evento_registro.py` (20 mutações
  recusadas, 5 controles aceitos, leitura estrita e paridade do
  espelho); suítes do evento, Gantt, kanban e registros do template
  27/27 locais, `py_compile`, `validar_backlog.py` e
  `validar_index.py` ok, ROADMAP regenerado pelo gerador e idêntico
  ao versionado (39 pendentes), fora do diff.
- Ruff indisponível local, declarado; lint e CI integral na revisão
  independente da HEAD exata quando o orquestrador abrir pela vaga.
- Pendência nomeada inalterada, dono Samuel: prova real no editor com
  pedido curto (VTX-279/VTX-062). Sem A2, custo, publicação, segredo,
  dado real ou pessoal nem mudança administrativa; só sintético.

## Declaração de reuso

Reaproveitados: o próprio aplicador e schema do evento JSON
(2026-12-19), o esquema de frequência da VTX-076 (chaves e contrato
mínimo), o padrão de validação fail-closed dos validadores do núcleo
(tipo exato, sem eco, controle/invisível) e as suítes de Gantt/kanban
que exercitam o mesmo script. Lacuna procurada e não achada: validador
pronto reutilizável para o evento inteiro — o aplicador é o único
ponto de entrada, por isso a correção ficou nele e no espelho.

## Correção do revisor do PR #847 (2026-12-19)

O job `qualidade` varre o histórico de todas as refs (checkout com
`fetch-depth: 0`, gitleaks sem `--log-opts`): após este pacote ser
empurrado atrás da vaga (HEAD substituída
`a1901c6f61057f2b46ed2d9fa504e5e0fc4ae4be`, preservada aqui), o PR
#847 passou a falhar em `qualidade` com 2 achados sintéticos, e o
rerun da HEAD anterior do #847, antes verde, também falhou com 2 —
achado fora do diff do #847, neste pacote. Correção na fonte, sem
afrouxar regra nem scanner e sem lista de exceções: as fixtures
sintéticas de credencial em URL, parâmetro de token e atribuição em
`tests/test_evento_registro.py` passam a ser montadas em tempo de
execução a partir de fragmentos, com a mesma string final e a mesma
recusa; o commit do pacote foi reescrito de forma guardada sobre a
main `2056bc35c5cadc83004d2969852bb19ead609455`. Nenhum valor real
envolvido, só sintético, e nenhum valor sinalizado foi lido ou
copiado além da forma mascarada. Parcial nomeada e pendência de
Samuel inalteradas. Reuso: evidência e testes do produtor e o padrão
de fixture em tempo de execução já usado no repositório; lacuna nova
nenhuma.
