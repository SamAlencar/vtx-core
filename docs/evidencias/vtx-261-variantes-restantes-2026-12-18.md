# VTX-261 — variantes restantes do contrato da proposta recusadas

> Parcial nomeada (não concluída), em 2026-12-18, rodada watchdog das
> 23:50, sobre a main `0a5e266f`. Só dado sintético: nenhuma proposta
> real, preço, dado pessoal ou de cliente entra aqui. A VTX-261 segue
> `em andamento`: o aceite pede o template usado numa proposta real ou
> simulada **e revisado pelo Samuel** — a simulada está mesclada
> (PR #612) e a revisão do Samuel continua pendente, com dono nomeado.
> Este pacote não substitui essa revisão nem a calibração contra prazo
> real da VTX-030.

## Reverificação

- Fila e main reconfirmadas pela API antes de produzir: 2 PRs abertos
  (#814 VTX-282 e #812 VTX-285, ambos com revisores), abaixo do teto de
  trabalho em andamento de 4 de Samuel (2026-12-18 14:49); área da
  VTX-261 disjunta das duas.
- Nenhuma das 38 pendentes do ROADMAP fecha integral agora sem decisão
  ou evidência de Samuel, coleta da VTX-076, validação comercial ou
  concepção aprovada; a VTX-261 tem passo nomeado executável sem A2,
  executado abaixo. Status, título e entregável não mudam, logo sem
  diff de ROADMAP (paridade do gerador no gate de qualidade do CI).

## Lacunas reproduzidas só com sintético

Sondagem sobre o contrato mesclado em 2026-12-17: as variantes abaixo
passavam verdes, embora violem o checklist da seção 11 do template
(sem valor monetário em qualquer formato e sem placeholder restante):

1. Sinônimo comercial com separador ou qualificador fora da lista:
   `preço = 10000`, `valor - 5000`, `custo 5000` (sem separador),
   `preço fechado: 5000`, `valor mensal: 500`,
   `valor estimado total: 5000`, `custo/hora: 100`,
   `preço por hora de 100`, `honorários: 5000`,
   `honorários de dez mil`, `mensalidade de 500` e `parcela de 500`.
2. Moeda restante: código (`100 GBP`, `GBP 100`), moeda por extenso
   fora da lista (`100 francos`, `dez libras`) e símbolo (`¥ 1000`).
3. Placeholder em outra grafia: `[preencher]`, `{preencher}`,
   `a preencher`, `a combinar`, `a ser definido` e `TBC`.
4. Linha de estimativa indentada com dois espaços (`|5|Extra|...`)
   escondida da soma e da correspondência escopo × estimativa × marcos, porque a leitura
   da linha exigia a barra na primeira coluna.

## Correção

No mesmo contrato (`tests/test_proposta_tecnica.py`) e espelhado no
checklist do template, sem sobrebloquear a fronteira declarada
("preço e negociação ficam fora", "sem valor monetário em qualquer
formato" e "custo de mudança de escopo" sem quantia seguem limpos):

- Sinônimo comercial (preço, valor, investimento, custo, honorários,
  mensalidade, parcela) com qualificador livre da lista, `/hora` ou
  `por hora`, e separador qualquer ou nenhum, seguido de quantia em
  dígito ou por extenso, é recusado; a palavra isolada sem quantia
  não dispara.
- Símbolo, código de moeda (USD, EUR, BRL, GBP, CHF, JPY, CAD, AUD,
  CNY, ARS, MXN) e moeda por extenso (incluindo libras, francos, pesos
  e ienes) com quantia são recusados.
- Placeholder `[preencher]`, `{campo}`, `a preencher`, `a combinar`,
  `a ser definido` e `TBC` são recusados na proposta preenchida.
- Linha de tabela indentada e linha de marco sem espaço após a barra
  continuam conferidas, não escondidas.
- Regressão nova
  `test_watchdog_2350_variantes_restantes_recusadas` cobre as variantes
  acima e os casos legítimos sem quantia. A proposta simulada mesclada
  passa no contrato endurecido sem alteração.

## Verificação

- `tests/test_proposta_tecnica.py`: 11/11 local em árvore simulada
  (arquivos da main com o pacote aplicado); sondagem sintética
  anterior reproduziu os escapes e, após a correção, todas as
  variantes são recusadas sem bloquear a prosa legítima.
- `py_compile` ok; ruff indisponível localmente (declarado), lint no
  CI; suíte completa não rodada localmente (declarado). CI integral na
  HEAD exata do PR é o gate.
- Sem A2 executada, custo, publicação, segredo, dado real ou pessoal
  ou mudança administrativa; só sintético.

## Correção do revisor independente

Revisão independente (watchdog 23:50) sobre a HEAD despachada, com a
main inalterada em `0a5e266f` e os PRs #814/#812 intocados:

- CI vermelho diagnosticado pelos logs dos jobs: `lint-python`
  (RUF001, travessão literal na regex) e `lint-markdown` (MD038,
  espaço dentro de code span nesta evidência). Corrigidos sem afrouxar
  regra: travessão como escape na regex e code span reescrito.
- Sondagem limitada de variantes do mesmo mecanismo, só com sintético,
  reproduziu escapes restantes: sinônimo comercial em caixa alta ou
  inicial, plural e sem acento (`PREÇO: 5000`, `Valor: 5000`,
  `preços: 5000`, `preco: 5000`), sinônimo restante (`orçamento`,
  `cobrança`, `pagamento` com quantia), qualificador restante
  (acordado, contratado, inicial, à vista, de tabela), separador
  travessão ou barra, código de moeda minúsculo, moeda por extenso no
  singular e símbolo depois da quantia (`1000€`); placeholder `tbc`
  minúsculo, `a ser definida`, `por definir`/`por preencher`,
  `(preencher)`, `[nome do cliente]`, `___`, `inserir aqui`,
  `à combinar` e `definir depois`; linha de estimativa com espaços
  largos ou em citação escondida da soma.
- Fechado no mesmo contrato fail-closed, com regressão nova
  `test_revisao_815_variantes_restantes_recusadas` (27 monetárias, 10
  placeholders, 2 linhas escondidas), sem sobrebloquear a fronteira
  declarada sem quantia nem a estimativa em horas (`orçamento de 40
  horas de execução` segue limpo). Checklist do template espelhado com
  os sinônimos restantes.
- Verificação do revisor: suíte do arquivo 12/12 local em árvore
  simulada, `py_compile` ok, ruff indisponível localmente (declarado),
  lint e CI integral na HEAD final exata do PR como gate.

## Correção do revisor independente (watchdog 00:35)

Revisão independente sobre a HEAD `69b06cce` (revisor anterior cancelado
após empurrá-la, sem veredito/merge; reconciliado sem duplicar), main
inalterada em `0a5e266f`, etiqueta `precisa do Samuel` mantida:

- Sondagem limitada de variantes do mesmo mecanismo, só com sintético,
  reproduziu escapes restantes: sinônimo comercial restante
  (`tarifa`, `fatura`, `remuneração` com ou sem acento e `a pagar` com
  quantia), qualificador restante (promocional, especial, adicional),
  separador restante (`;`, parêntese, seta e cópula `é`/`será de`),
  código de moeda restante (`PLN` e afins, inclusive minúsculo) e
  moeda por extenso restante (`rupias`, `yuans`); placeholder
  `a especificar`/`a detalhar`/`a informar`, `a ser preenchido`,
  `a ser combinado`, `preencher depois`, `pendente de definição` e
  `tbd`/`xxx` minúsculos; linha de estimativa em citação aninhada
  (`> >`, `>>`) ou item de lista (`- |`) escondida da soma.
- Fechado no mesmo contrato fail-closed, com regressão nova
  `test_revisao_815_watchdog_0035_variantes_restantes` (19 monetárias,
  9 placeholders, 3 linhas escondidas), sem sobrebloquear a fronteira
  declarada sem quantia nem a estimativa em horas. Checklist do
  template espelhado com os sinônimos restantes.
- Verificação do revisor: suíte do arquivo 13/13 local em árvore
  simulada, `py_compile` ok, ruff indisponível localmente (declarado),
  lint e CI integral na HEAD final exata do PR como gate, veredito
  nessa HEAD antes do merge como parcial nomeada.

## Declaração de reuso

- Reaproveitados sem duplicar: `templates/proposta-tecnica.md`,
  `docs/evidencias/vtx-261-proposta-simulada-2026-12-15.md` e o
  contrato existente em `tests/test_proposta_tecnica.py`, endurecido
  no mesmo arquivo; nenhum validador novo criado.
- Consultados: `backlog/projeto.yaml`, `backlog/2026-12-18.yaml`,
  `knowledge/ROADMAP.md`, `knowledge/INDEX.md`,
  `docs/evidencias/vtx-261-endurecimento-contrato-2026-12-17.md`,
  `registro/frequencia-acesso/esquema.json` e `AGENTS.md`.
- Lacuna: o contrato anterior era incompleto nas grafias acima; não
  foi achado validador genérico de proposta reutilizável, e o padrão
  de padrões do próprio arquivo foi estendido sem duplicar.
- Revisores: reaproveitaram o mesmo contrato, o template e esta evidência;
  consultou os logs dos jobs de lint do CI e o registro de frequência;
  nenhuma skill externa, nenhum script ou validador novo.

## Pendência nomeada

Samuel revisar o template e a proposta simulada (aceite da VTX-261) —
aprovado ou com ajustes pedidos, o registro entra na seção 12 e o
status reconcilia no mestre/diário com ROADMAP pelo gerador.
Calibração do método contra prazo real segue na VTX-030, fora deste
pacote.
