# VTX-030 — endurecimento fail-closed do calibrador (2026-12-17)

Parcial nomeada, não concluída. O aceite da VTX-030 no backlog mestre é
estimativa calibrada contra o prazo real do incremento 1 do med-hub, com
erro de no máximo 30%. O prazo real ainda não existe: falta o aceite
registrado de Samuel sobre o incremento e a retrospectiva com prazo real e
erro. Este pacote não fabrica nenhum dos dois; ele fecha o restante
executável real encontrado na conferência automatizada que medirá esse
aceite quando ele existir.

## Reverificação na main `e1820d47` (2026-12-17)

- Mestre: VTX-030 `aguardando`, entregável `knowledge/gestao/estimativas.md`,
  estimativa congelada de 16 dias corridos após o A2 da VTX-197 (respondido
  em 2026-12-11; data prevista 2026-12-27; janela calibrada de aceite entre
  2026-12-24 e 2027-01-02).
- Diário de 2026-12-17: uma entrada VTX-030 `aguardando`; ROADMAP lista a
  tarefa na F5 e o método de previsão; nenhuma decisão nova em
  `backlog/decisoes.yaml` libera o aceite.
- Histórias VTX-245, VTX-246 e VTX-247 concluídas no med-hub em 2026-12-16
  e relatório de QA mesclado (PR #5, merge `63a61fff`), conforme o §3.2 do
  entregável. Nada disso infere aceite de Samuel.

## Fail-open reproduzido só com sintético

Sondagem adversarial sobre `scripts/calibracao_estimativa.py` mesclado:

- `--estimado 6 --aceite 2026-12-17` devolvia `calibrada` com erro 0: o
  parâmetro permitia ajustar a estimativa congelada ao prazo real e
  transformar qualquer aceite em calibração aprovada.
- Aceite na janela com histórias `cancelado`, `a fazer` e `aguardando`
  devolvia `calibrada` e `incremento_aceito: true`: o status das histórias
  era lido, mas não conferido.
- Um segundo registro VTX-197 no mestre sobrescrevia o início em silêncio
  (o último vencia): o relógio da calibração dependia da ordem da lista.
- `aprovacao` fora de mapa derrubava o script com traceback;
  `respondido_em` em formato básico (`20261211`), semana ISO
  (`2026-W50-5`) ou inteiro era aceito, e valor inválido era ecoado na
  mensagem de erro, inclusive via `--hoje`.
- `avaliar`/`faixa_calibrada` aceitavam estimado booleano ou fracionário e
  tolerância não finita ou textual; `datetime` como início quebrava com
  `TypeError`.
- Inconsistência de método no §3.2 do entregável: o cenário de aceite em
  17/12 dizia que a VTX-030 fecharia pela via do erro acima de 30%, contra
  o aceite do mestre, que exige erro de no máximo 30%.

## Correção no mesmo calibrador

- Estimativa congelada imposta: `estado_do_backlog` e a CLI recusam
  estimado diferente de 16 dias corridos; `avaliar` continua genérico para
  teste do método, com tipos estritos (inteiro positivo, tolerância finita
  em (0, 1) como fração exata, só `date` puro).
- Aceite só com as três histórias do incremento em `concluído`; sem aceite,
  nada é inferido, como antes.
- Id de tarefa duplicado, tarefa sem id textual, `aprovacao` fora de mapa e
  backlog ilegível recusam sem ecoar conteúdo.
- Datas só no formato canônico AAAA-MM-DD (ou `date` do YAML), em
  `respondido_em`, `--hoje` e `--aceite`; erro não ecoa o valor.
- §3.2 do entregável corrigido: erro acima de 30% não atende ao aceite; a
  retrospectiva registra o fator, ajusta a seção 2.1 e o fechamento exige
  nova calibração ou decisão de Samuel sobre o aceite.

Limite nomeado do calibrador: ele confere o status atual das histórias e a
data de aceite informada; não prova que o aceite formal de Samuel ocorreu
nem que o relatório de QA precedeu o aceite. O registro do aceite e da
retrospectiva continua sendo a evidência, com Samuel como dono.

## Evidência e declaração de reuso

- Regressões sintéticas novas em `tests/test_calibracao_estimativa.py`
  (8 casos: estimado ajustável, aceite sem histórias concluídas, id
  duplicado, `respondido_em` não canônico e sem eco, `aprovacao` fora de
  mapa, tipos estritos, CLI sem eco, documento sem promessa de fechamento
  fora da faixa); arquivo inteiro 20/20 local do produtor (regressões do revisor verdes local; arquivo completo no gate `unittest`). Ruff indisponível no
  ambiente local do produtor, declarado; o gate `lint-python` da CI confere
  na HEAD do PR.
- Conferência real reproduzida: `--hoje 2026-12-17` devolve `pendente`,
  6 dias decorridos, janela 2026-12-24 a 2027-01-02, histórias concluídas e
  `incremento_aceito: false`.
- Reuso declarado: método, estimativa congelada e janela de
  `knowledge/gestao/estimativas.md` §3/§3.2, lógica e testes existentes de
  `scripts/calibracao_estimativa.py`, evidência anterior
  `docs/evidencias/vtx-030-calibracao-2026-12-15.md` e o gerador oficial do
  ROADMAP. Nenhum segundo estimador foi criado e a estimativa não mudou.
- Mestre e diário de 2026-12-17: uma entrada VTX-030 `aguardando` cada,
  status efetivo inalterado; ROADMAP sem diff esperado, paridade do gerador
  no gate qualidade. Frequência de acesso do produtor registrada.

## Bloqueio nomeado que permanece

Dono Samuel: registrar o aceite do incremento 1 do med-hub e a
retrospectiva com prazo real e erro, conferidos com
`python scripts/calibracao_estimativa.py --aceite AAAA-MM-DD`. Aceite entre
2026-12-24 e 2027-01-02 fecha a VTX-030 como calibrada; fora da janela, o
aceite não é atendido e vale o caminho do §3.2. Supabase Free real e modelo
real do chat seguem limites separados. Sem A2 executada, custo, publicação,
segredo, dado real ou pessoal, nem mudança administrativa; só sintético.
Produtor não revisa nem mescla o próprio PR.

## Correção do revisor independente (PR #704)

- Variantes do mesmo mecanismo reproduzidas só com sintético e fechadas no
  mesmo calibrador: estimado/início extremos estouravam `OverflowError` com
  traceback em `avaliar`, e o `argparse` ecoava o valor de `--estimado` não
  inteiro; agora recusa limpa sem eco, com 2 regressões novas (verdes local no subconjunto executável
  fora da árvore completa; ruff indisponível local declarado, gate `lint-python` confere).
- CI `qualidade` vermelho fora do diff: o Gitleaks varre todas as refs e os
  4 achados são falsos positivos sintéticos já diagnosticados — valores de
  teste da VTX-081 readicionados pelo commit de restauração de árvore do
  PR #696 e cabeçalhos sintéticos do PR #701. Correção em união: fingerprints
  exatos dos dois conjuntos no `.gitleaksignore` (sem `gitleaks:allow`, sem
  afrouxar regra) e fonte de `tests/test_vtx081_skills_arsenal.py` montando
  os dois valores em tempo de execução, preservando os valores exatos.
  Nenhum segredo real envolvido.
- Frequência de acesso do revisor registrada; status `aguardando` e a
  pendência nomeada de Samuel (aceite e retrospectiva) inalterados.

## Correção do revisor independente — continuação (PR #704)

- CI na HEAD `22c83cfb` vermelho em `lint-python`/`qualidade`/`ci-required`
  (19/22): `lint-python` era EXE001 — o script perdeu o bit executável
  (`100755`) na escrita; restaurado no mesmo arquivo. `qualidade` era o
  Gitleaks de todas as refs com 2 achados restantes, falsos positivos
  sintéticos de branches alheias já diagnosticados pelos revisores donos
  (valores de teste da VTX-187 do PR #696 e valores da VTX-081
  readicionados no commit intermediário do PR #702). Correção em união:
  os 4 fingerprints exatos adicionais no `.gitleaksignore`, sem
  `gitleaks:allow` e sem afrouxar regra; nenhum segredo real envolvido e
  nenhum valor ecoado.
- Variantes do mesmo mecanismo reproduzidas só com sintético e fechadas no
  mesmo calibrador: id duplicado no mesmo diário movia o `respondido_em`
  da VTX-197 em silêncio (a última entrada vencia no `carregar`), agora
  recusado como o duplicado do mestre; `--aceite ""`/`--hoje ""` eram
  ignorados e devolviam `pendente` com código 0, agora valor vazio
  explícito recusa (inclusive `--backlog ""`); o erro de aceite sem
  histórias concluídas ecoava o status registrado, agora só lista os ids;
  tolerância extrema válida (1e-9) colapsava para 0 na fração aproximada
  e era recusada, agora usa a fração exata nesse caso. 3 regressões novas
  (arquivo com 25 casos; subconjunto executável fora da árvore completa
  21/21 local do revisor da continuação, arquivo completo no gate
  `unittest`; ruff indisponível local declarado, gate `lint-python`
  confere).
- Frequência de acesso do revisor da continuação registrada; status
  `aguardando` e a pendência nomeada de Samuel (aceite e retrospectiva)
  inalterados, sem presumir aceite.
