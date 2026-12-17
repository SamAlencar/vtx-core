# Evidência — VTX-148: endurecimento de runtime do roteamento e do streaming

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta (VTX-148);
sem duplicar produtores VTX-117/VTX-149 desta rodada, frentes do ChatGPT
(VTX-051/160/162/083/161/282/300/285) nem o revisor dedicado. Estado
reivindicado: **concluída mantida** — a tarefa já estava `concluído` no
mestre e fora do ROADMAP; este pacote fecha fail-open de runtime
reproduzido só com sintético, sem reabrir a tarefa nem alegar provedor
real. Sem A2 executada, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa; só sintético. Produtor não mescla nem revisa o
próprio PR.

## Aceite e estado anterior

Backlog mestre: VTX-148, "Orquestração de LLM: roteamento por modelo,
streaming e fallback", fase F13, entregável
`knowledge/engenharia/ia/orquestracao-llm.md`, status `concluído`,
depende de VTX-023; diário de 2026-12-17 sem entrada da tarefa; ROADMAP
não lista a tarefa (só não concluídas). Decisão A2-2026-002 liberou a
base técnica da F13 (VTX-143–154) em 2026-12-14; provedor real, conta,
credencial e envio de dados seguem sujeitos a A2 nova de Samuel, sem
nenhum provedor conectado. Fechamento anterior em
`docs/evidencias/vtx-148-fechamento-2026-12-16.md` (checklist 9/9).

## Lacunas reproduzidas e correção

Sondagem adversarial só com sintético sobre a main
`d0974fd2ce90b7e40529fe7c817632f574c3d15d` reproduziu fail-open nos
módulos mesclados, para chamador sem tipos (JSON/configuração):

- `rotearModelo` aceitava `estruturado: "false"` (string verdadeira em
  JavaScript) e roteava para a classe pequena; flags opcionais fora do
  tipo booleano eram coagidas; modelo ausente retornava
  `modelo: undefined`; orçamento da classe pequena maior que o da grande
  era aceito.
- `iterarTextoSeguro` propagava a mensagem crua da fonte depois da
  primeira emissão e fragmento não textual depois da emissão escapava
  como `TypeError` sem a contagem; resultado de `next()` com
  `done: "false"` encerraria o fluxo como completo; fonte/`signal` fora
  do contrato escapavam com erro cru.
- `transmitirTextoAgente` não validava objetivo/sistema/modelo nem
  `timeoutMs` (`NaN`, `Infinity`, fracionário ou acima de 2.147.483.647
  ms transbordam o temporizador) e não aceitava teto de tokens de saída,
  deixando o streaming sem o orçamento da rota.
- `criarRespostaSseTexto` aceitava heartbeat fracionário ou acima do
  teto do temporizador (rajada de keep-alive) e fonte/`signal`/opções
  fora do contrato com erro cru.

Correção fail-closed nos mesmos módulos, sem ampliar escopo:

- `roteamento.ts`: pedido/modelos/config validados como objetos, flags
  estritamente booleanas sem coerção, modelos presentes, orçamento
  pequeno ≤ grande, cada campo lido uma única vez (getter não troca o
  valor validado) e rota congelada.
- `streaming-seguro.ts`: fonte, iterador (`next`/`return` fixados na
  leitura única), resultado de `next()` (`done` estritamente booleano) e
  `AbortSignal` validados com erro nomeado; falha da fonte ou fragmento
  não textual depois da emissão vira `StreamingInterrompidoError` com a
  contagem, sem ecoar a mensagem original; antes da emissão, falha da
  fonte vira erro genérico.
- `streaming-texto.ts`: pedido validado em runtime com leitura única
  (objetivo/sistema textuais não vazios, modelo presente, `timeoutMs`
  inteiro de 1 a 2.147.483.647 ms, `signal` válido) e novo
  `maxTokensSaida` inteiro positivo repassado como `maxOutputTokens`;
  erro do modelo registrado por flag, mesmo se o erro for `undefined`.
- `streaming-sse.ts`: heartbeat inteiro de 1 a 2.147.483.647 ms,
  opções/`signal`/fonte validados antes de criar a resposta.
- Guia `orquestracao-llm.md` atualizado (§3 e checklist) e contrato
  documental estendido em `tests/test_orquestracao_llm_doc.py`.

## Verificação

- Sonda local Node 24 (type-stripping) sobre os módulos alterados:
  rota válida preservada; flag string, modelo ausente e orçamento
  invertido recusados; erro e fragmento não textual depois da emissão
  como `StreamingInterrompidoError` com contagem 1 e sem a mensagem
  sintética; SSE válido serializado e heartbeat acima do teto recusado;
  cancelamento com contagem preservado.
- Regressões sintéticas novas nos testes Vitest de roteamento,
  streaming seguro, streaming de texto e SSE. Ruff indisponível no
  ambiente do produtor (declarado); suíte completa (Vitest, typecheck,
  lint, build, unittest) no CI deste PR, na HEAD exata, com revisão
  independente antes do merge.
- Mestre/diário 2026-12-17: uma entrada `concluído` (status não muda);
  frequência do produtor registrada; ROADMAP sem diff esperado (status
  e contagem inalterados), regeneração somente pelo gerador oficial.

## Correção do revisor independente

Sondagem adversarial sintética do revisor reproduziu variantes do mesmo
mecanismo ainda abertas na HEAD do produtor: getter de `done`/`value` que
lança depois da emissão ecoava a mensagem crua (sem contagem), signal falso
cujo `addEventListener`/getter de `aborted` lança ecoava a mensagem, e
`removeEventListener` que lança derrubava o encerramento (erro não tratado)
em `iterarTextoSeguro` e travaria o SSE; modelo ausente disfarçado
(`false`/`0`/lista/`String` vazia) ainda selecionava a classe pequena e
getter de campo que lança ecoava a mensagem. Correção nos mesmos módulos,
sem ampliar escopo: `prepararSignal` fixa e protege leitura/chamadas do
signal (remover ouvinte nunca mascara a causa), leitura de
`done`/`value`/iterador/fonte protegida sem eco (depois da emissão,
`StreamingInterrompidoError` com contagem), campos de
pedido/config/opções lidos com proteção e modelo só textual não vazio ou
objeto/função. Regressões sintéticas Vitest novas em roteamento, streaming
seguro e SSE; sonda Node 24 do revisor verde nas variantes. Ruff
indisponível local (declarado); CI integral na HEAD final exata antes do
veredito/merge.

## Declaração de reuso

Reaproveitados, sem duplicar: guia e checklist da VTX-148, harness
existente (`executar.ts` intocado nesta rodada, inclusive
`validarFallback`/`calcularAtrasoRetryMs`), modelo falso de streaming,
contrato documental existente, evidência de fechamento de 2026-12-16 e
o registro de frequência de acesso. Nenhum módulo, provedor ou
dependência nova foi criado.

## Limites preservados

- Nenhum provedor, conta, credencial, rede ou plano pago conectado;
  provedor novo e envio de dados seguem sujeitos a A2 de Samuel.
- Roteamento continua heurística configurável, sem benchmark; limites
  absolutos de orçamento/limiar configurados explicitamente pelo
  chamador não foram inventados — só coerção, ausência e inversão entre
  classes são recusadas.
- Sem rota Next.js/cliente de streaming; VTX-149 (medição/franquia) e
  VTX-150 (privacidade) seguem donas dos seus temas.
