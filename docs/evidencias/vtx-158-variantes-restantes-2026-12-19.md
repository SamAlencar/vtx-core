# VTX-158 — variantes restantes do contrato da página-modelo (19/12/2026)

## Estado reverificado

Sobre a main `6f17ca41`, pela API do helper, fila em 3 PRs abertos
(#816 VTX-203, #814 VTX-282, #812 VTX-285, todos com revisores),
abaixo do teto de trabalho em andamento de 4 de Samuel
(2026-12-18 14:49), sem tocar essas áreas nem duplicar a frente
produtora do ChatGPT, ainda sem PR ao produzir:

- Mestre: VTX-158 `aguardando`, fase F13, entregável
  `knowledge/engenharia/paginas-publicas-seo.md`, depende de VTX-026;
  aceite checklist e página-modelo, adiado até 3 clientes pagantes.
- ROADMAP lista a VTX-158 entre 38 pendentes; nenhuma fecha integral
  agora sem decisão ou evidência de Samuel, coleta da VTX-076,
  validação comercial ou concepção aprovada.
- Decisão A2-2026-002 mantém a VTX-158 aguardando, fora da liberação
  da base técnica F13. Nenhuma liberação nova foi executada.

A VTX-158 segue **parcial nomeada (não concluída)**: nenhuma página
real foi publicada e nenhum dado real foi usado.

## Lacuna executável encontrada e entregue

Sondagem só com sintético sobre o contrato mesclado
(`tests/test_vtx158_paginas_publicas_seo.py`) reproduziu variantes do
mesmo mecanismo escapando do validador fail-closed, violando o próprio
documento (§2/§4/§6 — modelo nasce `noindex`, só `exemplo.invalid`,
sem dado real nem promessa):

- promessa partida por homóglifo cirílico, leet, letra espaçada ou
  hífen, e superlativo por sinônimo ou em inglês;
- e-mail ofuscado `[at]`/`[dot]`, telefone com pontos e CEP, RG e
  CREA rotulados em grafia restante;
- IP, domínio espaçado e handle fora do exemplo no texto;
- escape CSS de `url()` e animação SMIL trocando o destino do link.

Correção no mesmo contrato, sem validador novo: normalização dobra
homóglifo cirílico/grego, a varredura de promessa roda também sobre
variantes leet, espaçada e hifenizada, padrões de sinônimo/inglês e
de dado pessoal rotulado/ofuscado foram ampliados, domínio espaçado
e handle fora do exemplo reprovam, escape CSS é decodificado antes da
varredura de recurso e tags SMIL entram nas proibidas. Sem
sobrebloquear prosa legítima ("melhorar o processo", "nota de
exemplo", "risco avaliado"), `@media`, handle de exemplo, versão
`2.2` nem rótulo sem número — controles na regressão nova
`test_regressao_watchdog_0105_variantes_restantes` (11 mutações
recusadas, 4 controles aceitos; modelo íntegro continua passando).
Regra espelhada na §6 do documento; modelo sintético inalterado.
Data do documento 124 atualizada no INDEX, mestre só com a nota da
VTX-158, diário de 2026-12-19 com uma entrada `aguardando`,
frequência do produtor acrescentada em união. ROADMAP regenerado pelo gerador na revisão (base da previsão
19/12/2026; status, título e entregável inalterados). Ruff
indisponível local, declarado; lint e suíte integral no CI da HEAD
exata são o gate.

## Correção do revisor independente (PR #817)

CI vermelho na HEAD do produtor diagnosticado pelos logs: `lint-python`
com 19 erros RUF001 (homóglifos literais na tabela de dobra) e
`qualidade` com o ROADMAP na base 18/12/2026. Correção no mesmo PR:
tabela de homóglifos em escapes `\uXXXX` (sem afrouxar regra) e
ROADMAP regenerado por `scripts/gerar_roadmap.py`. Sondagem limitada
de variantes do mesmo mecanismo, só com sintético, reproduziu escapes
restantes da HEAD despachada e fechou no mesmo contrato fail-closed:
promessa partida por `_`/`/`/`*`, homóglifo armênio, sinônimos em
inglês restantes (`bestseller`, `award-winning`, `five stars`,
`risk-free`, padrão ouro), e-mail `at`/`dot` por extenso, domínio com
`[dot]` ou `dot` por extenso, IP espaçado, telefone com barras e
`<discard>` SMIL — sem sobrebloquear prosa com `at`/`dot` soltos,
versão `2.2` nem fração legítima (regressão nova
`test_revisao_817_watchdog_0105_variantes_restantes`, 7 mutações e 2
controles; suíte do arquivo 15/15 local em árvore simulada,
`py_compile`/YAML/JSONL ok, ruff indisponível local declarado, lint no
CI). Regra espelhada na §6 do documento. Parcial nomeada preservada:
VTX-158 não concluída, `aguardando` e etiqueta mantidos, pendência de
Samuel inalterada.

## Revisão complementar (watchdog 01:50, pós-#816)

Revisor anterior expirou por timeout após empurrar a correção e a
sincronização pós-#814 (HEAD `c12fcdf2`, CI 20 verdes + `unittest` em
execução), sem veredito/merge; reconciliado sem duplicar e
ressincronizado em união sobre a main `766cadb0` pós-#816 (diário com
VTX-203 e VTX-158, mestre só a nota da VTX-158 sobre a da VTX-203,
INDEX com as duas linhas, frequência em união, ROADMAP da main pelo
gerador, arquivos da VTX-203 preservados). Sondagem limitada de
variantes do mesmo mecanismo, só com sintético, reproduziu escapes
restantes da HEAD despachada e fechou no mesmo contrato fail-closed:
palavra partida por espaço e separadores restantes (`+`, `~`, `:`,
`|`, barra invertida, travessão, marcador, parênteses), `ø`/`ł`/`đ`,
leet com símbolo (`€`, `@`, `$`, `!`), sinônimos restantes
(referência do setor, destaque absoluto, nota 10/dez, sem
concorrência, top de linha, único no mercado, primeira escolha,
número um) e inglês (`world-class`, `leading firm`, `unbeatable`,
`cheapest`, `fastest`, `five-star`, `award winner`, `money-back`,
`first choice`, `best-selling`, `highly rated`, `no. 1`, `perfect
rating`), e-mail `{at}`/`{dot}`, telefone com DDD colado e `0800`,
CEP pontuado, RG sem rótulo, CAU com letra antes do número, IPv6,
domínio `dot`/`[dot]` em TLD restante e handle curto ou com `_` — sem
sobrebloquear prosa legítima (excelência no processo, referência
bibliográfica, etapa premium, `leading paragraph`), nota/rótulo de
exemplo nem o modelo íntegro (regressão nova
`test_revisao_817_watchdog_0150_variantes_restantes`, 7 mutações e 2
controles; suíte do arquivo local em árvore simulada, `py_compile`/
YAML/JSONL ok, ruff indisponível local declarado, lint no CI).
Fronteira declarada: `excelência`/`premium` isolados e homóglifo
exótico fora da tabela seguem prosa possível, não promessa mecânica.
Regra espelhada na §6 do documento. Declaração de reuso desta
revisão: mesmo validador, documento §6, evidência e registros de
frequência reaproveitados; nenhuma skill, script ou template novo foi
necessário. Parcial nomeada preservada: VTX-158 não concluída,
`aguardando` e etiqueta mantidos, pendência de Samuel inalterada.

## Revisão complementar (watchdog 02:20, pós-#812)

Revisores anteriores expiraram/cancelaram após empurrar correções até a
HEAD `0dd50965` (sincronização em união sobre a main `6d765a5b`
pós-#812, atrás 0, etiqueta `precisa do Samuel`, 0 comentários, CI 20
verdes + `unittest` em execução), sem veredito/merge; reconciliado sem
duplicar, sem tocar #818/#819. Sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes restantes da HEAD
despachada e fechou no mesmo contrato fail-closed: sinônimos restantes
(líderes, menor preço/preço mais baixo, topo/primeiro do ranking, 100%
de satisfação, risco zero, preço por extenso, cinco estrelas em
símbolo) e inglês restante (`industry leader`, `top choice`,
`best-in-class`), separadores `=`/`;`/`,` partindo promessa, registro
de conselho rotulado (OAB/CRM e afins), contato rotulado curto
(WhatsApp, `4003`), IP hexadecimal e domínio espaçado em TLD setorial
(`.advocacia`/`.arquitetura` e afins) — sem sobrebloquear prosa
legítima (preço/ranking/reais de exemplo) nem rótulo sem número
(regressão nova `test_revisao_817_watchdog_0220_variantes_restantes`,
4 mutações e 2 controles; regressões anteriores e modelo íntegro
verdes local em árvore simulada, `py_compile`/YAML/JSONL ok, ruff
indisponível local declarado, lint no CI). Regra espelhada na §6 do
documento. Declaração de reuso desta revisão: mesmo validador,
documento §6, evidência e registros de frequência reaproveitados;
nenhuma skill, script ou template novo foi necessário. Parcial nomeada
preservada: VTX-158 não concluída, `aguardando` e etiqueta mantidos,
pendência de Samuel inalterada.

## Restante nomeado (parcial)

- Samuel: liberar a VTX-158 da A2-2026-002 (gatilho de 3 clientes
  pagantes ou antecipação registrada) e aprovar dono, conteúdo,
  domínio, hospedagem e analytics da primeira página real; publicação
  é A2 dele.
- Cliente/projetista dono da página: fornecer e aprovar dados, imagens
  e projetos exibidos, autorizar depoimento e responder pela
  publicidade perante o conselho da profissão (CONFEA/CREA ou CAU).
- Página real no ar, Search Console na conta do dono, Core Web Vitals
  de campo e validação comercial só existem após a publicação; nada
  disso é reivindicado neste endurecimento.

## Declaração de reuso

- `knowledge/engenharia/paginas-publicas-seo.md` e
  `knowledge/engenharia/paginas-publicas-seo.exemplo.html` — checklist,
  modelo sintético e fronteiras da preparação mesclada.
- `tests/test_vtx158_paginas_publicas_seo.py` — contrato fail-closed
  mesclado em 2026-12-17, estendido no mesmo arquivo.
- `docs/evidencias/vtx-158-endurecimento-contrato-2026-12-17.md` —
  evidência e restante nomeado do endurecimento anterior.
- `backlog/projeto.yaml` e `knowledge/ROADMAP.md` — estado, aceite e
  bloqueio reverificados na main.
- `registro/frequencia-acesso/README.md` — registro de frequência do
  produtor em `registro/frequencia-acesso/2026-12.jsonl`.

## Limites

Endurecimento de contrato sobre modelo sintético: não comprova
indexação, posição em buscador, desempenho de campo nem geração de
contato, e não autoriza publicação, uso de dado real ou promessa
comercial. Sem A2 executada, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa; só sintético.
Produtor não mescla nem revisa o próprio PR; revisão independente
confere CI e veredito na HEAD final exata.
