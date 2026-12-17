# VTX-261 — endurecimento fail-closed do contrato do template de proposta

> Parcial nomeada (não concluída), em 2026-12-17, sobre a main `fc6818bb`.
> Só dado sintético: nenhuma proposta real, preço, dado pessoal ou de cliente
> entra aqui. A VTX-261 segue `em andamento`: o aceite pede o template usado
> numa proposta real ou simulada **e revisado pelo Samuel** — a simulada está
> mesclada (PR #612) e a revisão do Samuel continua pendente, com dono
> nomeado. Este pacote não substitui essa revisão nem a calibração contra
> prazo real da VTX-030.

## Reverificação

- Mestre: VTX-261 `em andamento`, entregável `templates/proposta-tecnica.md`,
  depende de VTX-030 (`aguardando`, calibração com aceite do Samuel).
- Template completo e proposta simulada completa mesclados no PR #612
  (merged=true reverificado pela API, merge `be431a0d`), com PERT total
  65,0 h sobre as somas 42/62/100 e contrato em
  `tests/test_proposta_tecnica.py`.
- ROADMAP lista a VTX-261 entre as pendentes; status, título e entregável
  não mudam neste pacote, logo sem diff de ROADMAP (paridade do gerador no
  gate de qualidade do CI).

## Lacunas reproduzidas só com sintético

Sondagem adversarial sobre a simulada mesclada: cada mutação abaixo passava
no contrato anterior (7/7 verde), embora viole o checklist da seção 11 do
próprio template:

1. Valor monetário por extenso e com outro símbolo de moeda na proposta
   preenchida — a guarda só procurava o símbolo do real seguido de dígito.
2. Placeholder em outra grafia (`[A CONFIRMAR]`, `TODO`, `<preencher>`) —
   a guarda só procurava o campo `{{ }}` do template.
3. Entregável fora de qualquer marco — a correspondência
   escopo × estimativa × marcos não era conferida.
4. Seções 9 a 12 removidas da simulada — só cinco seções eram exigidas.
5. Nome do entregável divergente entre escopo e estimativa.
6. Critério de aceite vazio na tabela de escopo.
7. Hora com separador de milhar (`1.000`) lida em silêncio como 1,0, e
   hora zero aceita — o parser aceitava qualquer `float`.

## Correção

No mesmo contrato (`tests/test_proposta_tecnica.py`, 9 testes) e espelhado
no checklist do template:

- Valor monetário recusado em qualquer formato: símbolo com número, número
  com moeda por extenso, quantia por extenso e
  preço/valor/investimento/custo com número. A palavra isolada da fronteira
  declarada ("preço e negociação ficam fora") não dispara.
- Placeholder recusado em qualquer grafia comum na proposta preenchida.
- As 12 seções da simulada exigidas, na ordem.
- Escopo, estimativa e marcos correspondem: ids sequenciais únicos, número
  e nome idênticos nas duas tabelas, "o que inclui" e critério de aceite
  preenchidos, cada entregável em exatamente um marco com demonstração.
- Hora só em formato pt-BR (dígitos com vírgula decimal opcional) e sempre
  positiva; sinal, milhar, notação científica e `inf`/`nan` recusados.
- Faixa comunicada conferida exata (provável–pessimista, sem truncar
  decimais) e faixa de horas do Samuel presente, positiva e ordenada.
- Base da estimativa aceita os dois métodos do template (três pontos ou
  classe de referência), sem afrouxar o restante.

A proposta simulada mesclada passa no contrato endurecido sem alteração:
nenhum número, nome ou seção dela mudou.

## Correção do revisor independente

Sondagem adversarial só com sintético sobre a primeira versão dos padrões
reproduziu variantes que ainda passavam: preço/custo/valor com qualificador
(`preço total: 10000`, `custo total de 5000`, `valor final: 3000`), código de
moeda (`USD 1000`, `1000 USD`), quantia composta por extenso (`cinco mil e
quinhentos reais`), símbolo com extenso (`R$ mil`), `investimento: dez mil`,
`reais 1000` e `10k reais`; placeholder em caixa baixa ou outra grafia
(`[a confirmar]`, `[PENDENTE]`, `FIXME`, `[[preencher]]`, `a definir`); e
linha de tabela sem espaços (`|5|...`) escondendo o entregável da
correspondência, com célula extra na estimativa sem conferência de largura.
Correção no mesmo contrato: padrões monetários e de placeholder ampliados
sem disparar nos textos vigentes, linha de tabela com espaços opcionais,
largura exata de 7 células na estimativa e teste de regressão das variantes
(10 testes). A main avançou durante a revisão (PRs #674/#675 mesclados):
sincronização em união sem reversão de diário, mestre e frequência.

## Verificação

- `tests/test_proposta_tecnica.py`: 9/9 local do produtor e 10/10 local do
  revisor sobre os arquivos da main com o pacote aplicado; as mutações
  sintéticas acima (incluindo entregável em dois marcos e hora zero)
  recusadas.
- Ruff indisponível localmente e suíte completa não rodada localmente
  (declarado); CI integral na HEAD exata do PR é o gate.
- Sem A2 executada, custo, publicação, segredo, dado real ou pessoal ou
  mudança administrativa.

## Declaração de reuso

- Template e simulada reaproveitados sem duplicar:
  `templates/proposta-tecnica.md` e
  `docs/evidencias/vtx-261-proposta-simulada-2026-12-15.md`; o contrato
  existente foi endurecido no mesmo arquivo, nenhum validador novo criado.
- Documentos consultados: `backlog/projeto.yaml`, `backlog/2026-12-17.yaml`,
  `knowledge/ROADMAP.md`, `knowledge/INDEX.md`,
  `docs/planos/2026-12-16-vtx-261.md` e
  `registro/frequencia-acesso/README.md`.
- Nenhuma skill externa consultada; nenhum script novo.

## Pendência nomeada

Samuel revisar o template e a proposta simulada (aceite da VTX-261) —
aprovado ou com ajustes pedidos, o registro entra na seção 12 e o status
reconcilia no mestre/diário com ROADMAP pelo gerador. Calibração do método
contra prazo real segue na VTX-030, fora deste pacote.
