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

Correção no `SamAlencar/vtx-acompanhamento` PR #25, HEAD do
produtor `2fb86eb8d5e3521d2fa48c4fa5638bf61df437f8` sobre a main
`bcc4db8d`, CI 2/2 verde nessa HEAD exata
(`preview-and-generator-tests` e Cloudflare Pages), aguardando
revisão independente (cadeia: acompanhamento antes do núcleo; a
abertura do PR retornou HTTP 500 repetido da API do GitHub por
alguns minutos nesta rodada antes de suceder nesta HEAD, e a branch
gêmea de tentativa foi removida):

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

- Acompanhamento: `tests/test_conexoes_gerador.py` 15/15 locais (4
  novos) e `tests/conexoes.test.mjs` 11/11 locais (3 novos),
  `node --check` na lógica; CI 2/2 verde na HEAD exata acima.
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
unittest, `node:test` e workflows CI existentes. Nenhuma
dependência, biblioteca, skill ou ferramenta externa nova; nenhum
manifesto real lido ou versionado.

## Limites e pendências nomeadas

VTX-118 segue parcial nomeada, `em andamento`: alimentar a fonte com
os manifestos reais atrás do Access e a publicação
protegida/teste negativo sem login são da VTX-096 (dono Samuel),
após a concepção etapa 2 da plataforma de acompanhamento. Até lá a
prévia pública mostra somente a fixture sintética e o estado
exibido é declarativo, não medição de saúde.
