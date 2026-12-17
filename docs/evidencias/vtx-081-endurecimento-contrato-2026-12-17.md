# Evidência — VTX-081: endurecimento do contrato das skills (parcial nomeada)

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
`skills/`. Base: main `fc6818bb`. Sem A2 executado, custo,
publicação, segredo ou dado real ou pessoal; só sintético.
Produtor não mescla nem revisa o próprio PR. Classe de risco:
sensível (skill de ferramenta de agente) — PR com etiqueta
"precisa do Samuel", CI verde e revisão independente na HEAD
exata, conforme a porta para produção.

## Aceite e reverificação

Backlog mestre (`backlog/projeto.yaml`): VTX-081, "Skills: receitas
curtas que usam o arsenal de scripts", status `aguardando`,
entregável `skills/`, dependências VTX-077 (cancelada), VTX-078,
VTX-079 e VTX-080 — os três últimos `a fazer`, dependentes da
coleta da VTX-076 (`em andamento`) até 2027-01-13. Diário de
2026-12-17: uma entrada `aguardando`. ROADMAP lista a VTX-081.
A parcial anterior (quatro receitas dos scripts existentes) já
está mesclada no PR #624 (merged=true, merge `0227c9a9`); os
scripts `revisao.py`, `seguranca.py`, `prontidao_deploy.py` e
`scaffold.py` não existem na árvore da main, portanto nenhuma
receita nova pode fechar nesta rodada sem documentar comando
inexistente.

## Lacuna reproduzida (sintético)

Sondagem sobre cópia sintética da estrutura da main mostrou que o
contrato vigente (`tests/test_vtx081_skills_arsenal.py`) falhava
aberto:

- receita nova em `skills/` fora da lista fixa do teste passava
  sem nenhuma conferência (o teste iterava só os quatro nomes
  conhecidos);
- bloco de comando fora do padrão passava quando o script citado
  em prosa existia (o teste conferia citações, não os comandos);
- frontmatter com chave duplicada passava (o último valor vencia);
- receita com linha enorme passava (só havia teto de linhas);
- bloco de comando no `skills/README.md` não era conferido.

## Correção

- Descoberta: o contrato enumera todo o conteúdo de `skills/` —
  só `README.md` e um diretório por receita conhecida, cada um só
  com `SKILL.md`, sem link simbólico nem arquivo extra. Receita
  nova só entra atualizando índice, contrato e pendências no
  mesmo PR.
- Comandos: cada linha de bloco cercado (receitas e README) só
  pode ser `python scripts/<script existente>.py` com argumentos
  simples (`--flag` ou valor sem metacaractere de shell); cerca
  sem fechamento, linguagem fora de `bash`, caminho não canônico,
  script futuro ou inexistente e argumento fora do padrão falham.
- Frontmatter estrito: exatamente `name` e `description`, sem
  chave duplicada, sem valor citado/estrutural e `name` no padrão
  de slug.
- Receita curta de verdade: tetos de linhas, de caracteres totais
  e de largura de linha.
- Citações de script: canônicas, só `.py`, arquivo regular
  existente (sem link simbólico); varredura de proibidos
  normalizada (caixa e espaços) sobre receitas e README.
- Regressões sintéticas no próprio teste cobrem frontmatter
  duplicado/com campo extra, comando fora do padrão, operador de
  shell, caminho com `..`, script futuro/inexistente, argumento
  curto, bloco sem fechamento, linguagem estranha e arquivo extra
  em receita descoberta.
- Regra registrada em `skills/README.md`; mestre e diário de
  2026-12-17 reconciliados (uma entrada, `aguardando` preservado);
  registro de frequência do produtor.

## Evidência executada

- Conferência pela API antes de escrever: main `fc6818bb`; PRs
  abertos #674 (VTX-118) e #675 (VTX-152) no vtx-core e #22
  (VTX-118) no vtx-acompanhamento, áreas disjuntas; nenhum PR da
  VTX-081.
- Contrato endurecido executado localmente sobre cópia da
  estrutura da main (receitas, README, backlog e diário reais;
  scripts citados como arquivos de presença): 8/8 testes.
- As cinco mutações sintéticas da sondagem (receita nova fora do
  índice, comando fora do padrão com citação em prosa,
  frontmatter duplicado, linha enorme, bloco no README) passaram
  no contrato anterior e são recusadas pelo novo.
- YAML do mestre e do diário validados localmente; diário segue
  com uma única entrada da VTX-081.
- Ruff e suíte completa não rodados localmente (ruff indisponível
  no ambiente do produtor); a CI integral do PR, na HEAD exata,
  é a evidência de lint e suíte, conferida pelo revisor.
- ROADMAP: status (`aguardando`), título e entregável não mudam,
  portanto o gerador oficial produz o mesmo arquivo e o ROADMAP
  fica fora do diff; paridade conferida pelo gate de qualidade.

## Declaração de reuso

Reaproveita as quatro receitas e o índice da parcial mesclada no
PR #624, o padrão de endurecimento fail-closed com sondagem
sintética das entregas recentes da VTX e o formato de evidência,
reconciliação e registro de frequência já adotados. Nenhuma
dependência nova, nenhum script novo, nenhuma receita nova e
nenhum código copiado de fora do repositório.

## Limites nomeados (parcial)

- Receita do checklist de revisão: aguarda VTX-078
  (`scripts/arsenal/revisao.py`), após a coleta da VTX-076 até
  2027-01-13 (tempo; dono da coleta: VTX-076).
- Receita das verificações de segurança: aguarda VTX-079
  (`scripts/arsenal/seguranca.py`), mesma coleta.
- Receita da prontidão pré-deploy: aguarda VTX-080
  (`scripts/arsenal/prontidao_deploy.py`), mesma coleta.
- VTX-077 cancelada: nenhuma receita de scaffold.
- VTX-081 permanece `aguardando`; fecha quando as três receitas
  restantes entrarem com os scripts e o contrato cobrir o
  conjunto inteiro (a descoberta já falha se entrarem sem
  atualizar índice e contrato).

## Correção do revisor independente (2026-12-17)

Sondagem sintética do revisor sobre a HEAD despachada reproduziu
três desvios que ainda passavam: bloco cercado com til (`~~~bash`),
cerca indentada, bloco HTML (`<pre>`) ou bloco indentado escapavam
de `_comandos` sem conferência; argumento com segmento `..` ou
citando script futuro como argumento passava; e script sob
diretório-pai link simbólico passava como se estivesse no
repositório. Correção no mesmo contrato, sem ampliar escopo: só a
cerca canônica ```bash na coluna zero abre bloco, qualquer outra
cerca/HTML/indentação falha fechado, argumento não aceita `.`/`..`
nem script futuro e nenhum segmento do caminho do script (comando
ou citação) pode ser link simbólico, com regressões sintéticas.
Regra espelhada em `skills/README.md`. A main avançou durante a
revisão (PRs #674/#675 mesclados): sincronização em união sem
reversão de diário, mestre e frequência, preservando os fatos da
VTX-118/VTX-152 e o pacote da VTX-081; o merge do #678 (VTX-251)
durante a revisão exigiu ressincronização em união preservando a
VTX-251, com veredito novo na HEAD final. ROADMAP sem diff,
paridade do gerador no gate de qualidade.
