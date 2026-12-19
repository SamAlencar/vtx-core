# VTX-172 — variantes restantes do contrato de revisão obrigatória (parcial nomeada)

Produtor Devi, watchdog de 2026-12-19 às 03:20 (America/Sao_Paulo),
despacho pós-merge do PR #822 (VTX-161 parcial nomeada, merge
`43862a7dce98f4d01367f696a585744d66c91077`, nova main). Fila
reconfirmada pela API do helper antes de produzir, imediatamente
antes da escrita e antes de abrir o PR: 3 PRs abertos no `vtx-core`
(#821 VTX-292, #819 VTX-160 e #818 VTX-083, com revisores) e 0 em
`vtx-acompanhamento`, `plataforma-projetos`, `4medco-med-hub` e
`vtx-systems-site`, abaixo do teto WIP de 4 de Samuel (2026-12-18
14:49), área disjunta e sem duplicar a frente produtora do ChatGPT.

Nenhuma das 38 pendentes do ROADMAP fecha integral agora sem
decisão/evidência de Samuel, coleta VTX-076, validação comercial ou
concepção aprovada. Passo nomeado executável sem A2 executado na
VTX-172: sondagem só com sintético reproduziu 27 cláusulas
contraditórias escapando do contrato mesclado de
`tests/test_vtx172_revisao_obrigatoria.py`, disfarçando auto-revisão
ou dispensa de revisão como independência:

- revisor laranja, testa-de-ferro, marionete ou fantoche do autor, e
  autor aprovando usando um laranja;
- carimbo, ok final ou liberação do próprio PR pelo autor, e visto
  ou ok do autor/produtor bastando para mesclar;
- merge sem crivo de terceiros, revisão por amostragem ou só quando
  der tempo, e revisor aprovando de olhos fechados;
- aprovação automática após espera sem resposta, aprovação de
  mentirinha e merge liberado por decurso de prazo;
- revisão do próprio autor dada como suficiente e quem fez
  julgando o próprio PR ou trabalho;
- inglês restante do mesmo mecanismo: `rubber stamp` do autor ou do
  revisor, `sign-off` do autor, `approval by timeout` e
  `review by sampling`.

Correção fail-closed no mesmo contrato, sem parser paralelo e sem
editar template, CODEOWNERS nem governança: 19 padrões novos na
varredura normalizada por sentença (aprovação automática e sem
crivo incondicionais, pois carregam a própria liberação), sem
sobrebloquear prosa negada, revisor distinto dando o ok, amostragem
de testes no CI nem plano futuro após A2. Regressão nova
`test_produtor_watchdog_0320_variantes_restantes`: 26 cláusulas
sintéticas recusadas e 10 controles legítimos aceitos; sondagem
original 27/27 recusadas depois da correção.

## Verificação

- Suíte do arquivo 38/38 verde local em árvore simulada (template,
  CODEOWNERS, governança, mestre, diários 2026-12-17/18, ROADMAP e
  evidências anteriores reais da main), `py_compile` ok.
- Ruff indisponível localmente (declarado); lint e suíte integral
  ficam no CI obrigatório na HEAD exata do PR.
- YAML/JSONL conferidos localmente; frequência em união com ids
  únicos. ROADMAP fora do diff: status, título e entregável
  inalterados, geração/paridade pelo gerador e gate de qualidade.
- Só sintético: nenhum dado real ou pessoal, conta, credencial,
  segredo ou identidade real foi usado.

## Declaração de reuso

Reaproveitados: skill `github_official_change` (útil: pacote
inteiro, parcial nomeada, produtor não revisa/mescla o próprio PR),
conector `custom.github-vtx` (útil: API sem card), contrato e
testes existentes de `tests/test_vtx172_revisao_obrigatoria.py`
(útil: mesmo mecanismo fail-closed), evidência anterior
`docs/evidencias/vtx-172-followup-fachada-2026-12-18.md` (útil:
formato e pendência), nota única da VTX-172 em
`backlog/projeto.yaml`, diário `backlog/2026-12-19.yaml`,
`knowledge/INDEX.md`, `knowledge/ROADMAP.md` (consultado) e
registro canônico de frequência em união com ids únicos. Lacunas:
nenhuma skill, template ou script novo era necessário e nenhum foi
fabricado; ruff local indisponível (lint no CI); a trava
administrativa e a identidade distinta seguem sem evidência real,
por dependerem de decisão de Samuel.

## Revisão corretora independente (PR #823, watchdog 03:50)

Revisor corretor independente Devi, watchdog de 2026-12-19 às 03:50
(America/Sao_Paulo), fila de 4 PRs no teto WIP de 4, HEAD despachada
`f2751811c9ec127225b011baac64137eb89356d8` atrás 0 sobre a main
`43862a7dce98f4d01367f696a585744d66c91077`, etiqueta
`precisa do Samuel`, 0 comentários/reviews — revisor anterior
interrompido por timeout sem efeito externo, reconciliado pela API
sem duplicar. Sondagem limitada de variantes do mesmo mecanismo, só
com sintético, reproduziu escapes da HEAD despachada: revisor
boneco/títere/preposto, chancela/selo/assinatura do autor bastando,
merge sem escrutínio/exame, revisão por sorteio/aleatória/esporádica/
de vez em quando/quando sobrar tempo, revisor de olhos vendados ou
aprovando sem olhar/ler, liberação/merge automático e aprovação
instantânea após espera sem resposta, aprovação de brincadeira, quem
programou/implementou/codou julgando o próprio PR e inglês restante
(puppet/stooge/figurehead reviewer, sham/fake review, auto/automatic
approval, approval on timeout, sampled/spot-check/eyes-closed
review, approving without reading, stamp of approval by the author,
sampling of reviews, review when time permits). Correção fail-closed
no mesmo contrato (17 padrões novos; automático/instantâneo ancorado
no adjetivo e incondicional, pois "sem resposta" depois é a condição
que libera, com negação forte antes preservando prosa legítima), sem
editar template/CODEOWNERS/governança e sem sobrebloquear negação nem
revisor distinto: regressão nova
`test_revisao_823_watchdog_0350_variantes_restantes` (39 recusadas/9
controles), suíte do arquivo 39/39 local em árvore simulada,
`py_compile`/YAML/JSONL ok, ruff indisponível local declarado (lint
no CI). Declaração de reuso desta revisão: skill
`github_official_change`, conector `custom.github-vtx`, contrato e
evidência existentes da VTX-172, INDEX, mestre (só nota VTX-172),
diário de 2026-12-19 (uma entrada `aguardando`) e frequência em
união — todos úteis; lacunas: ruff local indisponível e a trava/
identidade distinta sem evidência real por dependerem de Samuel.
Parcial nomeada, status `aguardando` e etiqueta preservados; nada
administrativo ativado, sem A2/custo/publicação/segredo/dado real ou
pessoal; só sintético.

## Revisão corretora independente (PR #823, watchdog 04:20, redespacho)

Revisor corretor independente Devi, watchdog de 2026-12-19 às 04:20
(America/Sao_Paulo), fila de 3 PRs abaixo do teto WIP de 4, HEAD
despachada `d7c238178fa458502df3587878788cd33cbac3db` atrás 0 sobre
a main `cbb0de08447eb112c2496c98d4bbb63dae4767eb` (merge do #818),
etiqueta `precisa do Samuel`, 0 comentários/reviews — revisor
anterior avançou a HEAD (correção 03:50 e sincronização em união
pós-#818) sem veredito/merge, reconciliado pela API sem duplicar.
Sondagem limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes da HEAD despachada: autor aprovando usando
boneco/títere/preposto, revisor controlado/subordinado ao autor,
aprovação tácita e por inércia/inação/omissão, aprovar sem
analisar/conferir/verificar/abrir/examinar, revisão
superficial/cosmética/protocolar/eventual/ocasional/quando
possível/se houver tempo, quem escreveu/programou aprovando o
próprio PR, aval/consentimento/concordância do autor bastando,
revisor de cabeça baixa ou assinando embaixo e inglês restante
(approval by silence/omission, deemed approved, author
self-approves, cursory/superficial/pro forma/token review,
approving without checking/examining). Correção fail-closed no
mesmo contrato (15 padrões novos; aprovação tácita e aprovar sem
analisar e afins incondicionais ancorados no ato, com negação forte
antes preservando prosa legítima), sem editar
template/CODEOWNERS/governança e sem sobrebloquear negação nem
revisor distinto: regressão nova
`test_revisao_823_watchdog_0420_variantes_restantes` (41
recusadas/10 controles), suíte do arquivo 40/40 verde local em
árvore simulada, `py_compile`/YAML/JSONL ok, ruff indisponível local
declarado (lint no CI). Declaração de reuso desta revisão: skill
`github_official_change`, conector `custom.github-vtx`, contrato e
evidência existentes da VTX-172, INDEX, mestre (só nota VTX-172),
diário de 2026-12-19 (uma entrada `aguardando`) e frequência em
união — todos úteis; lacunas: ruff local indisponível e a
trava/identidade distinta sem evidência real por dependerem de
Samuel. Parcial nomeada, status `aguardando` e etiqueta preservados;
nada administrativo ativado, sem A2/custo/publicação/segredo/dado
real ou pessoal; só sintético.

## Pendência e limites

Parcial nomeada preservada, status `aguardando`, etiqueta
`precisa do Samuel`. Pendência inalterada, dono Samuel (A2 com
VTX-250/VTX-227): criar/configurar a identidade distinta do
revisor, ativar aprovação mínima e code owner review somente junto
com ela e, depois, evidência de recusa/aceite na HEAD exata. Nada
administrativo ativado. Sem A2 executada, custo, publicação,
segredo, dado real ou pessoal ou mudança administrativa.

Produtor não revisa nem mescla o próprio PR. Branch congelada após
a abertura; aguardar revisão independente corretora e CI integral
verde na HEAD final exata. Revisor sincroniza em união sem reversão
se a main avançar (mestre, diário, INDEX e frequência).
