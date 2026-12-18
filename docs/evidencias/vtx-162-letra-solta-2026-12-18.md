# VTX-162 — letra solta entre grupos: follow-up do PR #769 (18/12/2026)

## Base e escopo

- Repositório: `SamAlencar/vtx-core`, main
  `5b9dd48a0e9ee3dec20007f214d07475d59827f4` (merge do PR #757),
  reconfirmada pela API do helper, sem PR aberto da VTX-162;
  sincronização em união sem reversão sobre a main
  `8fab22f791b80d0878bc7c99c958bf14fe83fbf3` (merge do PR #771)
  durante a produção, arquivos do #771 preservados;
  ressincronização em união sem reversão sobre a main
  `abd9eb0c57ac7ad99d3b48a459e2d995d46fae89` (merge do PR #770)
  durante a revisão, arquivos do #770 preservados.
- Pacote anterior: PR #769 mesclado como parcial nomeada. Follow-up
  nomeado fora da HEAD mesclada: letra solta distinta de `x` entre
  grupos (ex.: `123a456a789a00`) não é ditado nem símbolo — reavaliar
  e fechar só com sintético se reproduzisse escape do mesmo
  mecanismo de separador entre grupos.
- Produtor Devi, rodada watchdog das 06:50 (America/Sao_Paulo). Só
  dado sintético; nenhuma captura, dado real/pessoal, custo,
  publicação, segredo ou mudança administrativa.

## Achado, exclusivamente sintético

Reproduzido na main: a letra solta escapava em todos os
agrupamentos numéricos do validador
`scripts/validar_dataset_fine_tuning.py`, porque o separador entre
grupos só aceitava sequência sem letra nem dígito ou ditado de nome
de símbolo. Variantes sintéticas que passavam: CPF
`123a456a789a00` (também maiúsculas, outra letra, letras distintas
por fronteira, espaçada, com pontuação em volta, acento, grego,
cirílico, micro, ordinal e mistura com símbolo/ditado nas demais
fronteiras), CNPJ `12a345a678a0001a00`, cartão
`4111a1111a1111a1111`, telefone `11a98765a4321` e
`(11) 98765a4321`, CEP `01310a100`, IP `192a168a10a25` e coordenada
`-22a123456 -47a123456`.

## Correção do produtor neste PR

Mesmo validador fail-closed, nenhum validador paralelo: uma única
letra qualquer (caixa, acento ou alfabeto, com espaço ou pontuação
em volta) vira separador entre grupos em CPF/CNPJ, cartão,
telefone e CEP; em IP e coordenada vale letra distinta do `x`,
porque esses agrupamentos têm tamanho de dimensão e
`100x200x300x400 mm` continua legítimo. CEP segue sem ponto nem
vírgula no separador e os demais seguem sem vírgula, preservando
medida e lista legítimas.

Palavra inteira ou duas letras entre grupos (`123de456de789de00`,
`123mm456mm789mm00`) não vira separador: unidade e prosa legítimas
(`mm`, `de`, `por`) não podem sobrebloquear. Segue follow-up
nomeado fora desta HEAD, a reavaliar se a superfície mudar. Letra
colada em domínio/e-mail (`contatoaexemploacom`) é indistinguível
de palavra e também fica fora.

Regressão sintética
`test_followup_769_letra_solta_entre_grupos` em
`tests/test_vtx162_dataset_fine_tuning.py`: 31 variantes recusadas
sem ecoar valor e 16 legítimas aceitas (dimensão com `x` inclusive
de quatro grupos, medida `12345.678 mm`/`01310,100 mm`, versão,
arquivo, perfil `W150x13`, sala/lote/quadra/nível, eixo/pilar,
código alfanumérico, unidade, lista e trecho). Sondagem local do
produtor contra a versão da main: 29 recusadas e 16 legítimas, sem
divergência; contrato completo 29/29 local em árvore simulada,
`py_compile` ok e YAML do mestre/diário válido. Ruff indisponível
no ambiente local do produtor, declarado — lint, suíte integral e
paridade do ROADMAP valem pelo CI na HEAD final exata. Contrato
`knowledge/engenharia/ia/dataset-fine-tuning.md` §4 atualizado com
a regra.

## Correção do revisor corretor independente neste PR

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, na HEAD despachada do produtor (CI integral verde
reconferido, sem comentário nem review do revisor dedicado até a
correção): a mistura colada de `x` com outra letra ou símbolo
entre os grupos de IP (`192x168a10a25`, `192a168x10a25`,
`192.168x10.25`) e de coordenada (`-22x123456 -47a123456`,
`-22a123456 -47x123456`, `-22.123456 -47x123456`) ainda escapava,
porque o `x` era excluído do separador de IP/coordenada em
qualquer fronteira. Fechado no mesmo validador: o `x` só é
dimensão legítima quando todos os separadores são `x`; mistura
colada sem vírgula/ponto e vírgula vira separador, sem
sobrebloquear dimensão só com `x` (inclusive quatro grupos),
lista/faixa de dimensões (`100x200, 300x400 mm`,
`100x200 e 300x400 mm`, `100x200 a 300x400 mm`), medida, versão,
arquivo, perfil, sala/lote, eixo, código alfanumérico, unidade
nem trecho. Regressões sintéticas novas no mesmo teste (5
recusadas e 2 legítimas a mais); contrato 29/29 local em árvore
simulada, `py_compile` ok, ruff indisponível local declarado —
lint, suíte integral e paridade do ROADMAP pelo CI na HEAD final
exata. Palavra inteira ou duas letras entre grupos segue
follow-up nomeado do produtor, sem ampliação de escopo.

## Continuidade da revisão (rodada das 07:20)

Revisor corretor independente seguinte, na HEAD
`1ba335af8d934055cff055831dd723d3bb7413b9` sobre a main
`abd9eb0c57ac7ad99d3b48a459e2d995d46fae89`, CI integral 22/22
verde reconferido; aprovação do revisor dedicado do ChatGPT
comentário 7838322830 nessa HEAD, sem bloqueador, reconciliada
sem duplicar veredito (revisor anterior interrompido por
timeout, sem veredito/merge); os escapes abaixo são posteriores
a essa aprovação e exigem veredito novo na HEAD final.
Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes restantes e fechou no mesmo
validador: mistura espaçada de `x` com outra letra ou símbolo em
IP (`192 x 168 a 10 a 25`, `192 a 168 x 10 a 25`,
`192.168 x 10.25`, `192 x 168.10.25`, caixa alta) e
ponto/vírgula colados na letra solta em CEP (`01310.a100`,
`01310a,100`), cartão (`4111,a1111a1111a1111`) e telefone
(`11,a98765a4321`). A mistura espaçada exige ao menos dois
separadores que não são `x` e nenhum com vírgula/ponto e
vírgula; a exclusão de ponto/vírgula passa a valer só para
separador de símbolo sem letra. Sem sobrebloquear dimensão só
com `x` (inclusive quatro grupos e espaçada), faixa/lista de
dimensões (`100 x 200 a 300 x 400 mm`, `100 x 200 e 300 x 400
mm`, `100 x 200, 300 x 400 mm`, `100 x 200. 300 x 400 mm`),
medida (`01310,100 mm`, `01310.100 mm`), lista sem letra
(`4111, 1111, 1111, 1111`), versão, arquivo, perfil, sala/lote,
eixo nem código alfanumérico. Regressões sintéticas novas no
mesmo teste (9 recusadas e 3 legítimas a mais); `py_compile` ok,
ruff indisponível local declarado — lint, suíte integral e
paridade do ROADMAP pelo CI na HEAD final exata. Follow-up
nomeado fora desta HEAD: mistura espaçada com um só separador
que não é `x` (`192 x 168 a 10 x 25`, `192 x 168 x 10 a 25`) é
indistinguível de faixa/lista de dimensões legítima e não vira
separador; palavra inteira ou duas letras entre grupos segue
follow-up nomeado do produtor. Parcial nomeada e donos
inalterados; sem A2, captura, custo, publicação, segredo ou
dado real/pessoal; só sintético.

Ressincronização em união sem reversão sobre a main
`8a3def176192b9a2ebcc0a2fd17f0964bef6deb6` (merge do PR #766)
durante a revisão, arquivos do #766 preservados; CI integral
regateado na HEAD final exata.

## Continuidade da revisão rodada das 08:05 (revisor corretor)

Veredito do revisor dedicado do ChatGPT comentário 7838322830
aprovando como parcial nomeada a HEAD anterior
`1ba335af8d934055cff055831dd723d3bb7413b9`, reconciliado sem
duplicar; ele não cobre a HEAD despachada nem a final. Sondagem
limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes da HEAD despachada
`cbd73ab7c18bc2e9e0dca4dfe62f4f28b1775e69` e fechou no mesmo
validador: letra solta colada na borda do agrupamento ou da
sequência contínua (`a123a456a789a00`, `12345678900a`, cartão e
CEP agrupados), glifo único que o NFKC expande para duas ou mais
letras entre grupos (numeral romano, ligadura, unidade em um só
caractere — letra solta visual, não palavra digitada) e par de
coordenadas com `x` nos dois separadores internos, colado ou
espaçado (`-22x123456 -47x123456`), sem sobrebloquear dimensão
`100x200x300x400 mm` (inclusive com `x` de largura cheia), faixa
`100 x 200 a 300 x 400 mm`, medida com unidade em glifo único,
código com duas ou mais letras coladas, eixo em numeral romano,
sala/lote, versão nem lista. Regressões no mesmo teste (16
recusadas e 3 legítimas a mais); suíte do arquivo local em árvore
simulada e `py_compile` ok, ruff indisponível local declarado —
lint, suíte integral e paridade do ROADMAP pelo CI na HEAD final
exata. Follow-ups nomeados fora desta HEAD: mistura espaçada com
um só separador que não é `x` e palavra/duas letras entre grupos
(acima) e reagrupamento dos dígitos em tamanhos diferentes dos
canônicos. Parcial nomeada e donos inalterados; sem A2, captura,
custo, publicação, segredo ou dado real/pessoal; só sintético.

Ressincronização em união sem reversão sobre a main
`552aa35ef89b7462810114c21637de0fc1dec657` (merge do PR #756)
durante a revisão, arquivos do #756 preservados; CI integral
regateado na HEAD final exata.

Ressincronização em união sem reversão sobre a main
`090ecc296febd9a38da6199e7f02304409b87f72` (merge do PR #776)
durante a revisão, arquivos do #776 preservados; CI integral
regateado na HEAD final exata. O comentário 7839183374 do
revisor dedicado 2 do ChatGPT, aguardando CI integral na HEAD
anterior sem bloqueador adicional, foi reconciliado sem duplicar
veredito.

Ressincronização em união sem reversão sobre a main
`1a473a3a732c5f4d4a84f2e4be40d145e9131304` (merge do PR #775)
durante a revisão, arquivos do #775 preservados; CI integral
regateado na HEAD final exata.

Ressincronização em união sem reversão sobre a main
`967a5304e3c35b45dd52334d79ce662476b9d0d1` (merge do PR #781)
durante a revisão, arquivos do #781 preservados; CI integral
regateado na HEAD final exata.

## Reconciliação e ROADMAP

- `backlog/projeto.yaml`: só a linha da VTX-162; status
  `aguardando` preservado, nota recebe este follow-up.
- `backlog/2026-12-18.yaml`: uma entrada `aguardando` da VTX-162,
  continuação sem duplicar o ID.
- `knowledge/ROADMAP.md`: fora do diff; status, título e
  entregável sem mudança, paridade pelo gerador no gate
  qualidade/CI.
- `registro/frequencia-acesso/2026-12.jsonl`: registros
  declarativos do produtor e do revisor em união, ids únicos.

## Declaração de reuso

Reutilizados e úteis: o validador existente
`scripts/validar_dataset_fine_tuning.py`, o teste contratual
existente, o contrato
`knowledge/engenharia/ia/dataset-fine-tuning.md` §4, a evidência
do PR #769
(`docs/evidencias/vtx-162-cpf-separadores-4plus-2026-12-18.md`), o
esquema de frequência, o mestre e o diário. O revisor reaproveitou os mesmos
arquivos e a sondagem sintética do produtor. Nenhuma lacuna de
reuso encontrada além da própria brecha de separador, fechada no
mesmo validador; nenhum validador paralelo, conjunto de captura ou dado
de teste real foi criado.

## Parcial nomeada e pendências

VTX-162 continua **não concluída**, status `aguardando`, etiqueta
`precisa do Samuel`. A lacuna de letra solta deste follow-up está
fechada em código com regressão; a tarefa segue parcial nomeada
pelas pendências de ativação, inalteradas e com donos: Samuel
(lançamento, validação comercial até 3 clientes pagantes, decisão
de ativar captura e provedor/custo), advogado + VTX-160 e
encarregado VTX-083 (consentimento final/governança), produto
(captura só após opt-in, anonimizador na origem, vínculo fora do
dataset, opt-out, expurgo, acesso restrito) e qualidade/VTX-163
(lote real validado e evals). Nada disso foi executado. Sem A2,
captura, custo, publicação, segredo, dado real/pessoal ou mudança
administrativa; só sintético.

O produtor não revisa nem mescla o próprio PR; a correção acima,
o veredito na HEAD final exata com CI integral verde e o merge
guardado são do revisor corretor independente.
