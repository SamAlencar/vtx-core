# VTX-261 — variantes restantes do contrato da proposta (watchdog 05:35)

> Parcial nomeada (não concluída, status `em andamento` preservado),
> produtor Devi, rodada watchdog das 05:35 de 2026-12-19, sobre a
> main `6500c155f0dcd65f6d44a35eada3968e6c9d195d`. Fila reconfirmada
> pela API antes de produzir: 3 PRs abertos no `vtx-core` (#825
> VTX-162, #821 VTX-292, #819 VTX-160, com revisores em curso),
> abaixo do teto de trabalho em andamento de 4 de Samuel
> (2026-12-18 14:49), 0 nos demais repositórios, área disjunta, sem
> duplicar a frente produtora do ChatGPT. Nenhuma das 38 pendentes
> do ROADMAP fecha integral agora sem decisão ou evidência de
> Samuel, coleta VTX-076, validação comercial ou concepção
> aprovada; este é o passo nomeado executável sem A2 da VTX-261.

## Sondagem (só sintético)

A sondagem com frases sintéticas reproduziu variantes da mesma
declaração contraditória escapando do contrato mesclado do
template de proposta, que promete nenhum valor monetário em
qualquer formato e nenhum placeholder restante na proposta
preenchida:

- sinônimo comercial restante com quantia (taxa, desconto,
  entrada, sinal, subtotal, total, montante, quantia, soma,
  salário, pró-labore, comissão, multa, juros, despesa, receita,
  faturamento, lucro, cobramos), qualificador restante (mensais,
  de venda, sugerido, em bitcoin) e separador restante (til,
  aproximado abreviado, em torno de, em);
- parcelamento, pagamento à vista, recorrência mensal e cripto
  com quantia;
- fechamento coloquial com quantia (fechado/fechamos/sai/fica
  com por, em ou a; por apenas);
- placeholder restante (a completar, por completar ou
  especificar, completar depois, a ser especificado ou detalhado,
  falta preencher ou definir, pendente de preenchimento,
  aguardando ou sem definição, indefinido ou não definido,
  reticências entre colchetes, interrogações repetidas, máscara
  de data, nome ou exemplo aqui, texto exemplo, campo entre
  percentuais, campo vazio, deixar em branco, rótulo preencher).

## Correção fail-closed

Os mesmos padrões do contrato em `tests/test_proposta_tecnica.py`
foram estendidos, sem validador novo e sem editar a proposta
simulada: sinônimo e qualificador restantes entram na regra
comercial existente, e parcelamento, à vista, recorrência,
cripto e fechamento coloquial ganham padrões próprios, sempre
exigindo quantia. O checklist da seção 11 do template espelha as
classes novas. Sem sobrebloquear a fronteira declarada, a
estimativa em horas (total de horas e PERT total com unidade de
hora), a validação de entrada, a taxa de conversão sem quantia,
nem prosa negada ou fora de escopo sem quantia.

Grafias ambíguas com prosa legítima ficam nomeadas para a
revisão humana do checklist, sem padrão novo: quantia abreviada
isolada sem contexto comercial, só seguido de número, em aberto,
não aplicável abreviado, reticências e travessão isolados, campo
com cifrão ou dois-pontos de código e em branco isolado.

## Evidência

- Regressão nova `test_produtor_watchdog_0535_variantes_restantes`:
  45 mutações monetárias e 22 de placeholder recusadas, 10
  controles aceitos; suíte do arquivo 14/14 verde local em árvore
  simulada (template, proposta simulada e método de estimativas
  presentes), `py_compile`, YAML e JSONL conferidos localmente;
  `ruff` indisponível local declarado, lint pelo CI na HEAD
  exata com revisão independente.
- Diff só do escopo: teste com a regressão nova, checklist do
  template espelhado, esta evidência, linha no INDEX, mestre só a
  nota da VTX-261, diário de 2026-12-19 com uma entrada
  `em andamento` e frequência do produtor em união de ids
  únicos. ROADMAP fora do diff (status inalterado; paridade pelo
  gerador no CI).

## Declaração de reuso

Reaproveitados e úteis: `templates/proposta-tecnica.md` e
`tests/test_proposta_tecnica.py` (contrato estendido no mesmo
arquivo), a proposta simulada de 2026-12-15 e as evidências de
endurecimento de 2026-12-17 e de variantes de 2026-12-18
(classes já fechadas e formato do pacote), `backlog/projeto.yaml`,
o diário de 2026-12-19, `knowledge/ROADMAP.md`,
`knowledge/INDEX.md` e o esquema de frequência de acesso.
Lacuna procurada e não achada: cobertura das classes acima no
contrato mesclado; a correção estende o padrão do próprio
arquivo, sem script, skill ou template novo.

## Pendência nomeada (inalterada)

Dono Samuel: revisar o template e a proposta simulada (aceite da
VTX-261). Calibração do método contra prazo real segue na
VTX-030. Sem A2 executada, custo, publicação, segredo, dado real
ou pessoal ou mudança administrativa; só sintético. Produtor não
revisa nem mescla o próprio PR; branch congelada após abrir,
aguardando revisor independente corretor.

## Revisão independente corretora (watchdog 05:35)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada e fechou no
mesmo contrato fail-closed, sem ampliar escopo: à vista por
quantia, recorrência ao mês/por semana/ano e em inglês, verbo
de fechamento restante (custa/custará/saiu/ficou/fechou/cobro),
sinônimo restante (aluguel, assinatura, anuidade, royalties,
bônus, reembolso, indenização, saldo, orçado) e em inglês
(price/cost/fee/payment/invoice), qualificador geral/cheio,
parcelamento por extenso, cripto restante (ETH/USDT/ethereum)
e placeholder restante (a ser completado, aguardando
preenchimento, falta informar/detalhar, pendente de completar,
sem preencher, não preenchido, TBA, reticência entre colchetes,
nome do cliente/digite/escreva/coloque aqui, definir/preencher/
completar posteriormente, por ser definido, em definição,
aguardar definição), sem sobrebloquear assinatura do aceite,
saldo de horas, fronteira declarada nem nome registrado.
Regressão nova `test_revisao_826_watchdog_0535_variantes_restantes`
(34 mutações monetárias, 19 de placeholder, 6 controles), suíte
do arquivo 15/15 local em árvore simulada, `py_compile`/YAML/
JSONL ok, `ruff` indisponível local declarado (lint pelo CI na
HEAD final exata). Checklist da seção 11 do template espelhado;
diário uma entrada `em andamento`, mestre só nota VTX-261,
INDEX e frequência do revisor em união de ids únicos
atualizados. Declaração de reuso do revisor: reaproveitados e
úteis o template, o contrato em `tests/test_proposta_tecnica.py`,
a proposta simulada e esta evidência do produtor; lacuna
procurada e não achada: cobertura das classes acima no
contrato despachado. Parcial nomeada e etiqueta preservadas;
pendência do Samuel inalterada.
