# VTX-252 — endurecimento fail-closed do sanitizador da varredura (2026-12-17)

Estado: **parcial nomeada, não concluída**. O escopo de repositórios
de clientes segue decisão de Samuel e a rotação de eventual achado
futuro é A2 dele; a VTX-252 segue `em andamento`. Nenhuma varredura
nova foi disparada nesta rodada e nenhum valor de segredo foi lido,
impresso ou registrado — tudo sintético.

## Lacuna reproduzida (só sintético)

Sondagem adversarial sobre o sanitizador embutido em
`.github/workflows/vtx-252-varredura-historico.yml` na `main`
`52f4b7aa` reproduziu fail-open: relatório do scanner ausente, vazio,
corrompido ou fora do formato (objeto em vez de lista) com código 0
virava `achados: 0` e `resultado: nenhum vazamento encontrado` com
saída 0; falha do Git no alvo virava `head: ?`/`commits: ?` mantendo
o sucesso; e `RuleID`/`Commit` eram impressos sem validação de
formato, permitindo injetar linhas falsas de resultado no log e no
resumo do job. Ou seja, o workflow podia reivindicar histórico limpo
sem relatório válido nem histórico comprovado.

## Correção

No mesmo sanitizador, sem mudar escopo, matriz, permissões, versão
ou checksum do Gitleaks:

- repositório alvo só dentro dos quatro do escopo varrido;
- código do scanner só 0 ou 1, consistente com o relatório
  (0 somente com zero achados, 1 somente com achados);
- relatório obrigatório, JSON estrito (sem chave duplicada nem
  constante não JSON), lista com teto, cada achado objeto com
  `RuleID` em formato estrito e `Commit` SHA completo de 40 hex —
  fora disso, erro nomeado com saída 2, sem ecoar valor algum e sem
  a frase de sucesso;
- HEAD e contagem de commits do alvo comprovados pelo Git
  (SHA completo e contagem positiva) antes de qualquer resultado;
- saída sanitizada inalterada no caminho válido: só repositório,
  HEAD, commits, regra, commit e contagem; relatório e log brutos
  seguem apagados no job, sem artefato.

## Evidência

- Regressões executáveis em
  `tests/test_vtx252_varredura_historico.py`
  (`TestSanitizadorFailClosedVtx252`): o teste extrai o sanitizador
  do workflow e o executa contra repositório Git sintético e
  relatórios sintéticos — limpo válido sai 0, achado válido sai 1,
  relatório ausente/vazio/corrompido/não-lista/não-objeto, chave
  duplicada, `NaN`, código inconsistente ou inesperado, regra/commit
  fora do formato, alvo sem histórico comprovado e repositório fora
  de escopo saem 2 sem reivindicar limpeza nem ecoar o valor
  injetado.
- Local nesta rodada: 15/15 testes dos dois arquivos da VTX-252
  (`test_vtx252_varredura_historico` +
  `test_vtx252_relatorio_varredura`). Ruff indisponível localmente e
  suíte completa não rodada localmente (declarado); CI integral na
  HEAD exata do PR é a verificação completa.
- O resultado já registrado da varredura dos quatro históricos
  (run `49983272630`, zero achados) não muda: esta rodada endurece o
  mecanismo, não reivindica varredura nova.

## Correção do revisor independente (2026-12-17, só sintético)

Sondagem do revisor sobre a HEAD do produtor reproduziu três
lacunas restantes, fechadas no mesmo sanitizador com regressões
executáveis no mesmo arquivo de teste (13/13 locais neste arquivo;
ruff indisponível localmente, declarado):

- o alvo não era amarrado ao repositório declarado: `origin` de
  outro repositório ou ausente ainda saía como histórico limpo
  atribuído ao alvo — agora a origem precisa corresponder
  exatamente ao repositório declarado (formas https/ssh, com ou
  sem `.git`, sem ecoar a URL) e clone shallow (histórico parcial)
  não sustenta resultado limpo;
- variável de ambiente ausente, Git indisponível e resumo do job
  não gravável viravam traceback com saída 1 (semântica de
  achados) — agora viram erro nomeado com saída 2, sem frase de
  sucesso, e o código do scanner só aceita formato canônico.

A sincronização com a main avançada (merges dos PRs 678/VTX-251,
676/VTX-081 e 677/VTX-261 durante a revisão) foi feita em união
sem reversão. Continuação da revisão independente (o revisor
anterior foi interrompido após sincronizar, com o CI vermelho só
no `lint-markdown` MD018 desta evidência): sondagem sintética
reproduziu código do scanner não canônico (`000`/`01`) aceito e
`origin` com bytes não UTF-8 virando traceback com saída 1 —
fechados no mesmo sanitizador (código só canônico e falha de
decodificação do Git como erro nomeado saída 2), com regressões
executáveis (14/14 locais neste arquivo; ruff indisponível
localmente, declarado).
Nenhuma varredura nova foi disparada e nenhum valor de segredo foi
lido ou registrado.

## Pendências nomeadas (parcial, não concluída)

- **Escopo de repositórios de clientes (dono: Samuel)**: definir se
  há repositórios de clientes além dos cinco conhecidos da operação
  e como varrê-los; sem isso o aceite não fecha.
- **Rotação de eventual achado (dono: Samuel, A2)**: achado real
  futuro exige rotação/revogação decidida por Samuel, registrada de
  forma sanitizada, sem expor o valor.

Sem A2 executada, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa/de visibilidade. ROADMAP sem mudança de
status/contagem, só pelo gerador (paridade no gate de CI). Produtor
não mescla nem revisa o próprio PR.

## Declaração de reuso

Reaproveitados sem duplicar: o workflow somente-leitura entregue no
PR #631 e o relatório sanitizado do PR #636 (mesma versão/checksum
do Gitleaks, matriz dos quatro alvos, saída sanitizada), os testes
de contrato existentes da VTX-252 estendidos no mesmo arquivo e as
evidências anteriores da tarefa. O código novo é só o endurecimento
do sanitizador embutido, as regressões executáveis e esta
reconciliação.
