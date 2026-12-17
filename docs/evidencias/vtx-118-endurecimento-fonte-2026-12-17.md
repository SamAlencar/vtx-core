# Evidência — VTX-118: endurecimento da fonte de conexões

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
(VTX-118); sem duplicar frentes do ChatGPT VTX-172/250/160/162/083,
produtores VTX-091/VTX-097 (PRs #23/#24 do acompanhamento e #686
deste repositório) nem o revisor dedicado. Estado reivindicado:
**parcial nomeada** (não concluída). Sem A2 executada, custo,
publicação, segredo, dado real/pessoal ou mudança administrativa;
só sintético. Produtor não mescla nem revisa o próprio PR.

## Aceite e estado anterior

Backlog mestre: VTX-118, "Interface web: ferramentas e conexões por
projeto", fase F11, entregável `vtx-acompanhamento/web/`, status
`em andamento`, depende de VTX-096/VTX-117/VTX-112; diário de
2026-12-17 com uma entrada `em andamento`; ROADMAP lista a tarefa.
Aba (acompanhamento PR #14), fonte operacional dos manifestos
VTX-115 (PR #18, merge `3c2dcbb1`) e recusa de chave JSON duplicada
no catálogo (PR #22, merge `bcc4db8d`) já mescladas; manifestos
reais vazios (`projects/vtx-core/conexoes.yaml` e
`projects/plataforma-projetos/conexoes.yaml`, `conexoes: []`) e
nenhuma fonte privada versionada.

## Lacunas reproduzidas e correção

Sondagem adversarial só com sintético sobre a main `bcc4db8d` do
acompanhamento e `7ac44e9a` deste repositório reproduziu fail-open
na fonte mesclada: enum/escopo em lista/mapa YAML escapava como
`TypeError`/traceback no gerador; escopo sem ação, longo ou aos
milhares era aceito contra o contrato `recurso:ação` e o teto de 80
caracteres do schema VTX-115; nome de ferramenta com credencial em
formato usual, telefone, quebra de linha ou bidi ia para a saída
privada; `construir_conexoes` aceitava catálogo cru (URL externa,
campo de credencial, id duplicado) e carimbo livre; na aba, ids
fora do padrão, nome sensível, carimbo livre, fonte sem teto e
fixture sintética declarando conexão `ativa` em produção eram
aceitos.

Correção no `SamAlencar/vtx-acompanhamento` PR #25, HEAD inicial do
produtor `2fb86eb8d5e3521d2fa48c4fa5638bf61df437f8` sobre a main
`bcc4db8d`. A revisão independente encontrou variantes sintéticas
que ainda passavam: categoria Unicode `Cf`, grapheme joiner e
seletor de variação, além de `Authorization: Token`, chave privada
em caixa baixa, `secretKey` e `chave_api`. Correção no mesmo módulo,
espelhada no gerador e na aba, com regressões sintéticas; também foi
corrigida a fixture de teste para manter o surrogate JSON escapado.
HEAD final exata `94fa3165f7ff82d22e41e1547b57d3b3cebc67bb`, CI
integral verde na execução `50099834357` (workflow `tests`, job
`preview-and-generator-tests`, todas as etapas success), veredito
aprovado no comentário `7812581664`; merged=true/state closed,
merge commit `d7ae877e04127d72c11c25413043069e23f25cc9`. Cadeia:
acompanhamento antes do núcleo; a main do acompanhamento havia
avançado com #23 e o merge commit incorporou ambas as linhas sem
reversão. A abertura do PR retornou HTTP 500 repetido por alguns
minutos antes de suceder nesta HEAD; branch gêmea removida.

- Gerador: erro nomeado para enum/escopo não textual; escopo
  `recurso:ação` até 100 por conexão e 80 caracteres; texto exibido
  sem controle/bidi e sem padrões sensíveis, sem eco; validação do
  catálogo reusada em `construir_conexoes`; carimbo ISO com fuso;
  leitura limitada ao teto + 1 byte.
- Aba: mesmos tetos/padrões do gerador, ids no padrão, texto limpo,
  `generated_at` ISO com fuso e sintética sem conexão `ativa`.
- Contrato e evidência com declaração de reuso naquele repositório
  (`docs/evidencias/vtx-118-endurecimento-fonte-2026-12-17.md`);
  fixture sintética inalterada.

## Verificação

- Acompanhamento: `tests/test_conexoes_gerador.py` 16/16 locais
  (inclui regressões sintéticas Unicode/credenciais) e
  `tests/conexoes.test.mjs` 12/12 locais; `node --check` na lógica.
  CI integral verde na HEAD final exata acima (run `50099834357`).
- Neste repositório: contrato
  `tests/test_vtx118_fonte_operacional.py` estendido (mestre, diário
  uma entrada, evidências e frequência), mestre/diário reconciliados
  mantendo `em andamento`, frequência do produtor registrada (156
  registros, ids únicos). Ruff indisponível no ambiente do produtor
  (declarado); suíte completa no CI deste PR. ROADMAP sem diff
  esperado (status/contagem inalterados); regeneração somente pelo
  gerador oficial, paridade no gate de qualidade.

## Declaração de reuso

Reuso: fonte operacional e descarte de `segredo_ref` (PR #18),
recusa de chave duplicada (PR #22), schema VTX-115 (teto do escopo),
unittest, `node:test`, padrões de validação do gerador e validador
web já existentes e workflows CI existentes. Nenhuma dependência,
biblioteca, skill ou ferramenta externa nova; nenhum manifesto real
lido ou versionado.

## Limites e pendências nomeadas

VTX-118 segue parcial nomeada, `em andamento`: alimentar a fonte com
os manifestos reais atrás do Access e a publicação
protegida/teste negativo sem login são da VTX-096 (dono Samuel),
após a concepção etapa 2 da plataforma de acompanhamento. Até lá a
prévia pública mostra somente a fixture sintética e o estado
exibido é declarativo, não medição de saúde.

## Sincronização em união desta reconciliação

A main do núcleo avançou de `7ac44e9a` para `78134e593fc1cdac00a7b148e4e29d1db4b307fe` com três commits, incluindo #688/VTX-091. A branch deste PR foi sincronizada por merge commit `c4fce8ee5b37168e0a0cb57e5955f264203586be`, com pais na HEAD produtora e na main atual; os blocos VTX-091 do mestre/diário e seus registros de frequência foram preservados, junto dos registros VTX-118. Nenhuma alteração em `knowledge/ROADMAP.md`; a paridade continua verificada pelo gate do gerador oficial.

A integração final da branch coloca a main atual como primeiro pai e a HEAD produtora como segundo pai, preservando o histórico de ambos; commit de sincronização final `d00c814a0ef49c2d991dafd2d84023c53f9ce25b`. O merge base confirmado é a main `78134e593fc1cdac00a7b148e4e29d1db4b307fe`; diff continua restrito aos cinco arquivos acima.

## Bloqueio atual de merge

Após sincronizar em união, GitHub informa `mergeable=false` / `mergeable_state=dirty` para o PR #687, embora a comparação com a main `78134e593fc1cdac00a7b148e4e29d1db4b307fe` mostre `ahead`, `behind_by=0` e merge base igual à main. A API de merge rejeitou a tentativa com HTTP 405, mensagem `Pull Request has merge conflicts`. Não forcei atualização, não contornei a proteção nem mesclei diretamente na main. O último CI integral verde é na HEAD `2012e5f7fcd905f1751b7172b95e8ea70a2693eb` (21/21 testes + 1/1 supply-chain); a HEAD posterior de registro/sincronização ainda precisa de CI final e o conflito reportado pela API precisa ser esclarecido. VTX-118 continua parcial nomeada.

Após a sincronização anterior, a main avançou novamente pelo PR #686/VTX-097 para `dc860d0373b4673f30ed6fc7aa9d03003f2c0479`. A branch VTX-118 foi sincronizada outra vez em união, com main como primeiro pai e HEAD anterior como segundo pai, pelo commit `a78fa945b181532ed8f5d23b16bee5502da63a24`; os blocos VTX-097 no mestre/diário e os registros de frequência do PR #686 foram preservados. O diff da reconciliação continua restrito aos cinco arquivos VTX-118.

## Atualização do estado de merge

A tentativa anterior retornou HTTP 405 quando a base do PR ainda refletia `78134e593fc1cdac00a7b148e4e29d1db4b307fe`. Após a main avançar pelo #686/VTX-097, a base do PR foi atualizada explicitamente para `dc860d0373b4673f30ed6fc7aa9d03003f2c0479`; a comparação ficou `ahead`, `behind_by=0`, merge base igual à main e o GitHub passou a reportar `mergeable=true`. A evidência de bloqueio anterior permanece como histórico; o conflito foi resolvido pelo refresh da base, sem force-push nem bypass. A execução CI da HEAD sincronizada está em andamento e precisa concluir verde antes do merge.

## Resultado da revisão final e CI

Após atualizar a base do PR para a main `dc860d0373b4673f30ed6fc7aa9d03003f2c0479`, o GitHub reportou `mergeable=true`. Na HEAD `e6e32b84a7987a6a41624396d3d1bb2189723051`, CI integral verde: `testes` run `50103551533` (21/21 jobs, incluindo `ci-required`) e `supply-chain` run `50103551699` (1/1 job). O registro de frequência do revisor foi atualizado para `resultado=aprovado`, `ci=verde`; a próxima HEAD só acrescenta essa reconciliação de frequência e seu teste contratual. VTX-118 permanece parcial nomeada.


## Reconciliação mestre/diário e frequência

A reconciliação foi registrada na única entrada VTX-118 do mestre e do diário de 2026-12-17, mantendo `status: em andamento`; o diário conserva uma única entrada VTX-118 e a entrada concorrente VTX-091. A frequência do revisor foi atualizada uma única vez para `resultado=aprovado`, `ci=verde`, `desfecho_tarefa=parcial`. A HEAD de código `e6e32b84a7987a6a41624396d3d1bb2189723051` passou CI integral (testes run `50103551533`, 21/21; supply-chain run `50103551699`, 1/1). A atualização subsequente do mestre/diário e seus testes contratuais preserva o mesmo escopo e não altera código de produto nem ROADMAP.
