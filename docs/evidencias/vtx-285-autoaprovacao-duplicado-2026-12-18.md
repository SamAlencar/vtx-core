# VTX-285 — autoaprovação, ato duplicado e instante futuro não contam (parcial nomeada)

Data: 2026-12-18. Base: main `3ce1e336`. Status: **parcial nomeada, não
concluída** — `em andamento` no mestre e no diário.

## Lacuna reproduzida (só sintético)

A sondagem desta produção, só com atos sintéticos sobre o contrato de
contagem de 2026-12-17, reproduziu quatro escapes:

- `cartao_aprovado` e `decisao_registrada` com `quem` igual ao produtor
  contavam como aprovação: só o `veredito_revisao` exigia identidade
  diferente de quem produziu. Autoaprovação por cartão ou decisão
  registrada inflava a contagem do ensaio.
- O mesmo ato repetido contava duas vezes, inclusive com o instante em
  outra grafia UTC equivalente (`Z` e `+00:00`).
- Instante no futuro contava como ato já ocorrido.
- `o_que` só com caractere invisível ou pontuação contava como
  descrição do ato; campo não textual derrubava o validador com erro
  de tipo em vez de recusa limpa.

## Correção no mesmo contrato

- `quem` diferente do produtor em qualquer tipo permitido; produtor
  nunca aprova o próprio ensaio, por cartão, decisão ou veredito.
- Ato duplicado (mesmo tipo, quem, `o_que` visível e instante, em
  qualquer grafia do instante) recusa o registro.
- Instante no futuro recusa; `o_que` exige caractere visível
  alfanumérico; campo não textual e ato que não é mapa recusam limpo.
- Controles legítimos preservados: cartão de quem decide somado ao
  veredito de quem não produziu conta 2, e dois atos distintos do
  mesmo aprovador contam 2. Regressão nova
  `test_contagem_recusa_autoaprovacao_duplicado_e_futuro` no mesmo
  arquivo de teste; golden-paths alinhado na mesma regra.

Ruff indisponível nesta máquina e suíte completa só no CI, declarados;
o gate é o CI na HEAD exata do PR, com revisão independente. Produtor
não revisa nem mescla o próprio PR.

## Revisão independente do PR #812 (2026-12-18)

Sondagem limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu cinco escapes da HEAD despachada e corrigiu no mesmo PR, sem
ampliar escopo: `o_que` só com filler Hangul invisível (alfanumérico)
contava; o espaço Braille em branco U+2800 anexado a texto visível
também disfarçava duplicado; identidade com hífen final, hífen
repetido ou quebra de linha final disfarçava a autoaprovação do
produtor; e ato duplicado com caixa, espaço interno, espaço não
separável, pontuação final ou acento decomposto/sem acento contava
duas vezes. Correção: identidade exige correspondência integral
(`fullmatch`), sem hífen final/repetido nem quebra de linha; U+2800 é
removido junto aos fillers invisíveis, `o_que` exige letra ou dígito
visível (filler e símbolo sozinhos recusados) e a chave de duplicado é
normalizada. Controles
legítimos preservados: hífen interno na identidade, acento, pontuação
interna e número no `o_que`, cartão de quem decide, veredito de quem
não produziu e dois atos distintos do mesmo aprovador. Regressão nova
`test_revisao_812_identidade_filler_e_duplicado_normalizado` com casos de U+2800 isolado/anexado e identidade com quebra de linha final; suíte do
arquivo 8/8 local em árvore simulada, `py_compile`/YAML/JSONL ok, ruff
indisponível local declarado, lint no CI. Reuso nesta revisão: o mesmo
contrato, golden-paths e esta evidência; nenhuma lacuna nova além da
pendência nomeada abaixo.

## O que falta, com dono

Nada muda na pendência: dono Samuel, piloto VTX-279 — executar o
walkthrough real no Cursor e no VS Code dele registrando editor e
versão, o que carregou/não carregou, os quatro tempos separados e os
atos de aprovação neste formato; depois, revisão independente do
aceite completo. Sem os dois registros reais, a VTX-285 não fecha e
nenhum agente deve fabricá-los.

## Declaração de reuso

Reaproveitados: `knowledge/engenharia/golden-paths.md` (regra de
contagem e walkthrough já existentes),
`docs/evidencias/vtx-285-contagem-aprovacoes-2026-12-17.md` (contrato
anterior e lacuna que ele fechou),
`tests/test_vtx285_exemplo_ponta_a_ponta.py` (contrato ampliado no
mesmo arquivo), `knowledge/ROADMAP.md` (pendentes conferidas na main,
nenhuma fecha integral agora), `backlog/projeto.yaml`,
`backlog/2026-12-18.yaml`, `knowledge/INDEX.md`,
`registro/frequencia-acesso/README.md` e o registro de frequência.
Lacuna procurada e não encontrada: registro real de walkthrough nos
editores — depende do Samuel (VTX-279), não de busca. Nada foi copiado
de fora do repositório; nenhum segredo, dado real/pessoal, custo,
publicação ou decisão A2 neste pacote.

## Reconciliação e verificação independente — watchdog 23:50

A main avançou de `0e0a38f` para `bd5bb81638ed36ca506ee33057c4642406b664d1` pelo merge do PR #763 (VTX-227). O PR #812 foi sincronizado pelo commit de união `fb52fd1686395422fead73c97cdf7b64541a40e5`, com a main como primeiro pai e a HEAD anterior do PR como segundo pai; foram preservados os efeitos do #763, sem reversão. Os arquivos comuns foram unidos por conteúdo: diário VTX-285 anexado à main, seção VTX-285 atualizada sem substituir outras tarefas, e frequência de acesso unida por IDs únicos. Os demais arquivos específicos do PR foram mantidos. A pendência segue exclusivamente o walkthrough real de Samuel no Cursor e no VS Code (piloto VTX-279); merge e CI não a substituem.


## Revisão corretora watchdog 01:05 — sincronização pós-#815

A main avançou para `6f17ca411977ed67306ee617edaf3ee2eb10c9f6` (merge #815). A revisão criou união sem reversão: commit `4d57d2e52f7d171d8a5a10df77d49f562caa489c`, com a main como primeiro pai e a HEAD anterior `af5b537c603fa23891964692af725f0d8371cfa1` como segundo pai. Backlog diário e mestre, INDEX e frequência foram reconciliados; frequência deduplicada por IDs, preservando os registros de #815. Evidência, golden-paths e testes VTX-285 mantidos. ROADMAP não alterado. CI da HEAD anterior estava 22/22 verde; essa evidência não substitui a CI da nova HEAD. Parcial nomeada e pendência real de Samuel no Cursor/VS Code (VTX-279) preservadas. Nenhuma A2, custo, publicação, segredo ou dado real.
