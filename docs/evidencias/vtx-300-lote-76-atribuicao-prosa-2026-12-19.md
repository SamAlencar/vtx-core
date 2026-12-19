# VTX-300 — lote 76: atribuição em prosa e formatos restantes (2026-12-19)

Parcial nomeada (não concluída), produtor Devi, rodada watchdog das
09:50 de 2026-12-19 (America/Sao_Paulo), sobre a main
`5c7260958b38a5c858c27b1621979ff1b71c79a4` (merge do PR #833
VTX-030/VTX-302). Fila reconfirmada pela API antes de produzir: 3
PRs abertos no `SamAlencar/vtx-core` (#836 VTX-203, #830
VTX-292/VTX-227, #821 VTX-292), abaixo do teto WIP de 4 de Samuel
(14:49 de 2026-12-18), área disjunta dessas e de
VTX-227/030/302/285/162/062 e da frente produtora do ChatGPT.
Nenhuma das 36 pendentes do ROADMAP fecha integral agora sem
decisão/evidência de Samuel, coleta VTX-076, validação comercial
ou concepção aprovada.

## Reverificação dos bloqueados (contagem na main atual)

`python3 scripts/validar_catalogo.py` na main atual: 75 recursos,
**135 documentos com metadados completos, 10 em curadoria
pendente, 0 sem registro**. Os 10 bloqueados seguem intactos: seis
exclusões de escopo da matriz do lote 36 sob a decisão A2-2026-003
(dono Samuel, revogar a exclusão) e os registros de VTX-251,
VTX-147, VTX-292 e VTX-285, `em andamento` (dono: cada tarefa
fechar com evidência verificável). Nenhuma promoção, maturidade,
proprietário ou revisão foi inferida; A2-2026-003 não executada.
O restante executável real estava no instrumento do aceite de
metadados/descoberta, o validador do catálogo.

## Lacuna reproduzida (só sintético)

Sondagem só com valores sintéticos sobre `contem_sensivel` da main:
a atribuição em prosa com qualificador entre o rótulo e o
separador escapava — "senha do usuario:", "senha da conta:",
"token de acesso:", "password for the account:", "api key do
servico:", "chave de acesso do cliente:", "segredo do webhook:",
"senha temporaria:", "token pessoal de acesso:" e "credencial do
banco:", todas seguidas de valor opaco misto sintético. Também
escapavam o webhook genérico no formato
`/services/T.../B.../opaco` em host qualquer e os formatos Google
OAuth de segredo de cliente (`GOCSPX-...`) e de refresh token
(`1//0...`), sem atribuição.

## Correção fail-closed, sem sobrebloquear

No mesmo `scripts/validar_catalogo.py`, em `PADROES_SENSIVEIS`,
sem segundo parser:

1. atribuição em prosa: rótulo de credencial (senha/password/
   passwd/pwd/passphrase/token/segredo/secret/credencial/
   credential/api key/chave de acesso/privada/secreta/chave api/
   access token/refresh token/client secret) seguido de um a três
   qualificadores em prosa e separador `:` ou `=`, recusando só
   com valor opaco misto (letra e dígito, 6+ caracteres);
2. webhook genérico `/services/T<6+>/B<6+>/<opaco 16+>`, sem
   depender de host conhecido;
3. formatos Google OAuth `GOCSPX-<20+>` e `1//0<20+>`.

Sem sobrebloqueio: "token de acesso: documentado", "senha do
usuario: deve ser trocada", "rotacao de token: a cada 90 dias",
webhook de documentação, contagem e prosa sem valor seguem
aceitos. Regressão sintética nova em
`tests/test_catalogo_coringa.py`: 13 recusadas e 4 controles novos
no mesmo teste de grafias/formatos; suíte do arquivo 33/33 local
na árvore da main com a correção, `validar_catalogo.py` ok
(135/10/0), `py_compile` ok, ruff indisponível local declarado
(lint no CI da HEAD final). ROADMAP fora do diff (status, título
e entregável inalterados; paridade no gate qualidade), sem edição
manual.

## Declaração de reuso

Reaproveitados e úteis: `scripts/validar_catalogo.py` (instrumento
do aceite), `tests/test_catalogo_coringa.py` (regressões dos lotes
67–75), `docs/evidencias/vtx-300-lote-71-grafias-formatos-2026-12-17.md`
(bloqueados e mecanismo), `knowledge/INDEX.md`,
`knowledge/ROADMAP.md`, `backlog/projeto.yaml`,
`backlog/2026-12-19.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`. Lacuna: nenhuma de
skill/knowledge/script/template além das variantes do mesmo
mecanismo; ruff local indisponível, declarado.

VTX-300 segue parcial nomeada/em andamento (não concluída), 10
bloqueados intactos. Sem A2 executada, custo, publicação, segredo,
dado real/pessoal ou mudança administrativa; só sintético.
Produtor não revisa nem mescla o próprio PR; branch congelada
após abrir. Revisor sincroniza em união sem reversão se a main
avançar (mestre, diário e frequência), aguarda CI integral verde
na HEAD final exata e dá veredito nessa HEAD.

## Revisão corretora independente

Revisão corretora independente (watchdog 09:50, PR #837, HEAD despachada `8c52ded4` atrás 0 da main `5c726095`, etiqueta `precisa do Samuel`, 0 comentários): sondagem limitada de variantes do mesmo mecanismo só com sintético reproduziu escapes — rótulo no plural, qualificador longo (mais de três palavras), curto, com dígito, hífen ou apóstrofo, separador traço/seta/`é`/`is` ou valor entre parênteses/colchetes/ângulos ou com símbolo inicial, webhook genérico com `-`/`_` no opaco e formato Google OAuth mais curto — fechados fail-closed no mesmo validador, sem sobrebloquear prosa sem valor, contagem, referência a tarefa (`token dedicado (VTX-305)`, `tokens e utilitários do stack (VTX-023)`) nem webhook de documentação (regressão nova 21 recusadas/7 controles, suíte do arquivo 33/33 local no archive da HEAD, `validar_catalogo.py` 135/10/0, `validar_backlog.py`/`validar_index.py` ok, `py_compile` ok, ruff indisponível local declarado, lint no CI). Declaração de reuso do revisor: reaproveitados e úteis `scripts/validar_catalogo.py`, `tests/test_catalogo_coringa.py`, esta evidência, `knowledge/INDEX.md`, `backlog/projeto.yaml`, `backlog/2026-12-19.yaml` e `registro/frequencia-acesso/2026-12.jsonl`; lacuna só ruff local. ROADMAP fora do diff/paridade no gate qualidade. VTX-300 segue parcial nomeada/em andamento, 10 bloqueados intactos (6 exclusões A2-2026-003 dono Samuel revogar; VTX-251/147/292/285). Sem A2/custo/publicação/segredo/dado real ou pessoal/mudança administrativa; só sintético.

Revisão corretora independente (watchdog 10:20, PR #837, HEAD despachada `ce44fea6` atrás 0 da main `5c726095`, etiqueta `precisa do Samuel`, 0 comentários/reviews, CI 20 verdes + `unittest` em execução, sem vermelho; revisor anterior encerrado por timeout após avançar a HEAD, sem veredito/merge, reconciliado sem duplicar): sondagem limitada de variantes do mesmo mecanismo só com sintético reproduziu escapes — qualificador ainda mais longo (mais de seis palavras), começando com dígito ou ligado por `_`, `.`, `/`, `-`, vírgula ou parênteses, separador `;`, `|`, `/`, `>>` ou `::`, valor entre chaves ou com símbolo inicial repetido, webhook genérico com segmento intermediário extra e formato Google OAuth ainda mais curto — fechados fail-closed no mesmo validador, sem sobrebloquear prosa sem valor, contagem, referência a tarefa nem webhook de documentação (regressão nova 17 recusadas/5 controles, suíte do arquivo 33/33 local no archive da HEAD despachada, `validar_catalogo.py` 135/10/0, `validar_backlog.py`/`validar_index.py` ok, `py_compile` ok, ruff indisponível local declarado, lint no CI). Declaração de reuso do revisor: reaproveitados e úteis `scripts/validar_catalogo.py`, `tests/test_catalogo_coringa.py`, esta evidência, `knowledge/INDEX.md`, `backlog/projeto.yaml`, `backlog/2026-12-19.yaml` e `registro/frequencia-acesso/2026-12.jsonl`; lacuna só ruff local. ROADMAP fora do diff/paridade no gate qualidade. VTX-300 segue parcial nomeada/em andamento, 10 bloqueados intactos (6 exclusões A2-2026-003 dono Samuel revogar; VTX-251/147/292/285). Sem A2/custo/publicação/segredo/dado real ou pessoal/mudança administrativa; só sintético.

Ressincronização em união sem reversão sobre a main `8c8207fe` pós-#830 durante o CI (mestre/diário/INDEX/frequência em união, 644 ids únicos, arquivos do #830 preservados, ROADMAP fora do diff/paridade no gate qualidade); VTX-300 segue parcial nomeada/em andamento, 10 bloqueados intactos.
 Correção do revisor ao CI vermelho `unittest`/`ci-required` na HEAD sincronizada: responsável do diário da VTX-300 restaurado para `agente-orquestrador` (perfil existente, como nos dias anteriores; `agente-produtor-vtx` não tem `agents/produtor-vtx.md`), pacote de contexto da VTX-300 e testes de contexto/catálogo verdes localmente.

## Revisão corretora independente (transição 1 PR por vez)

Revisão corretora independente (transição 1 PR por vez decidida
por Samuel às 11:00 de 2026-12-19, PR #837, HEAD despachada
`f629a0d2`, etiqueta `precisa do Samuel`, 0 comentários, CI
22/22 verde; sincronização em união sem reversão só após os
merges confirmados do #821 VTX-292 e do #836 VTX-203, sobre a
main `1d27274a`, mestre/diário/INDEX/frequência em união de ids
únicos, arquivos dos merges preservados, ROADMAP fora do
diff/paridade no gate qualidade): sondagem limitada de variantes
do mesmo mecanismo só com sintético reproduziu escapes —
qualificador ainda mais longo (mais de dez palavras), rótulo
sinônimo restante (`passcode`, `codigo de acesso`, `private key`,
`access key`, `chave de api` com qualificador), webhook genérico
com dois segmentos intermediários extras e formato Google OAuth
ainda mais curto — fechados fail-closed no mesmo validador, sem
sobrebloquear prosa sem valor, contagem, referência a tarefa nem
webhook de documentação (regressão nova 9 recusadas/6 controles,
suíte do arquivo 33/33 local no archive da HEAD despachada,
`validar_catalogo.py` 135/10/0, `validar_backlog.py`/
`validar_index.py` ok, ruff indisponível local declarado, lint no
CI). Declaração de reuso do revisor: reaproveitados e úteis
`scripts/validar_catalogo.py`, `tests/test_catalogo_coringa.py`,
esta evidência, `knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-19.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`, além da skill
`github_official_change` e do conector `custom.github-vtx`
locais; lacuna só ruff local. VTX-300 segue parcial
nomeada/em andamento, 10 bloqueados intactos (6 exclusões
A2-2026-003 dono Samuel revogar; VTX-251/147/292/285). Sem
A2/custo/publicação/segredo/dado real ou pessoal/mudança
administrativa; só sintético.
