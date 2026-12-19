# Método 1 PR por vez com produção em paralelo — registro nos projetos da VTX

Data: 2026-12-19. Decisões do Samuel (America/Sao_Paulo): às
11:00–11:01, aplicar 1 PR por vez com produção em paralelo na
operação do núcleo e adotar o método nos projetos da VTX; às 11:08,
o orquestrador controla a vaga do PR; às 11:18, PR automático do
Dependabot fica fora da vaga de produção, com integração sequencial
pelo orquestrador; às 11:19, refinamento: o orquestrador pode abrir
múltiplos PRs caso um não defase o outro.

## Auditoria de onde a regra morava

- O teto anterior (mais de 4 PRs abertos, decisão de 2026-12-18) vivia
  só na rotina operacional das frentes, fora do repositório: nenhum
  documento ativo do `vtx-core` carregava teto de PRs. As ocorrências
  de "4 PRs" no repositório são histórico (diário, evidências).
- A fonte canônica do fluxo é o SOP entre agentes
  (`knowledge/processos/fluxo-entre-agentes.md`, VTX-010 concluída):
  tinha WIP de 1 tarefa por agente e merge sequencial no papel do
  revisor (`agents/revisor.md`), mas nenhuma regra de quantos PRs
  podem estar abertos nem de produzir pacote sem abrir PR.
- As entradas herdadas pelos projetos (`templates/projeto/AGENTS.md`,
  superfície Copilot e `AGENTS.md` dos esqueletos `api`, `site`,
  `web-next` e `app-expo`) pediam "PR pequeno, CI verde" sem o método;
  um agente em projeto novo não saberia a regra sozinho.
- `knowledge/processos/scrum-kanban-agentes.md` mandava "evitar abrir
  lotes de PR", direção certa sem a regra exata.

## O que este pacote muda

- SOP: princípio 9 e nova §4.1 com o método inteiro — produção em
  paralelo em áreas disjuntas, pacotes inteiros prontos sem abrir PR,
  só 1 PR aberto por vez por repositório sobre a branch principal
  atual, revisão independente, CI verde na HEAD exata, merge, próximo
  pacote abrindo em seguida, PR travado sem furar a fila, transição
  drenando um a um, exceção só com decisão do Samuel e métrica de
  tarefas concluídas com evidência por hora. Item novo no checklist
  do Orquestrador.
- `AGENTS.md` da raiz: regra em uma linha com ponteiro para a §4.1.
- Templates: mesma regra curta na entrada do esqueleto `projeto`, na
  superfície Copilot e nos esqueletos `api`, `site`, `web-next` e
  `app-expo`; versões dos esqueletos sobem MINOR (regra nova
  compatível) com entrada no `templates/CHANGELOG.md` e migração
  manual para projetos já gerados, sem atualização silenciosa.
- Divisão de papéis da vaga (11:08): produtor entrega o pacote inteiro
  e declara pronto para a vaga, sem abrir PR por conta própria;
  orquestrador detém a vaga única, escolhe o próximo pacote, manda
  abrir sobre a branch principal atual e despacha o revisor; revisor
  corrige, dá veredito na HEAD exata, mescla e avisa o orquestrador,
  que libera a vaga. Sem agente controlador separado — é papel do
  orquestrador. Projeto com agente único acumula os papéis em
  sequência registrando a troca, com revisão independente mantida.
  Gravado no SOP (§4.1 e checklist), na entrada do núcleo, nos
  templates herdados e no Scrumban, com paridade testada.
- Dependabot (11:18): PR automático fora da vaga de produção, mas
  dentro da integração sequencial do orquestrador — um revisado e
  mesclado por vez entre pacotes, atualização de segurança furando a
  fila de integração, revisão independente e CI verde na HEAD exata,
  sem auto-merge. Gravado no SOP (§4.1 item 7 e checklist), na entrada
  do núcleo, nos templates herdados e no Scrumban, com paridade
  testada. A configuração do Dependabot em si não muda neste pacote.
- Disjunção (11:19): o orquestrador pode abrir múltiplos PRs caso um
  não defase o outro, pelo critério objetivo de conjuntos de arquivos
  disjuntos, nenhum arquivo compartilhado (backlog, diário, ROADMAP,
  índice, catálogo, registro de frequência, lockfile) e nenhuma
  dependência de conteúdo entre os PRs; na dúvida, 1 PR por vez. O
  orquestrador declara a disjunção ao abrir. Gravado no SOP (§4.1
  item 8 e checklist), na entrada do núcleo, nos templates herdados e
  no Scrumban, com paridade testada.
- Scrumban passa a apontar para o método em vez da recomendação vaga.
- `tests/test_metodo_um_pr.py` trava a paridade: SOP canônico e todas
  as superfícies carregando os mesmos trechos da regra.

Sem tarefa nova no backlog: a VTX-010 (SOP) está concluída e este
pacote é evolução do processo por decisão do Samuel, sem reabrir
status nem mudar contagem do ROADMAP.

## Limite resolvido

A política de dependências (`atualizacao-dependencias.md`) permite até
cinco PRs abertos do Dependabot por entrada, o que tensionava com
"1 PR por vez" se PR automático contasse na vaga. Samuel decidiu em
2026-12-19 às 11:18: PR automático do Dependabot fica fora da vaga de
produção, com integração sequencial pelo orquestrador (um por vez
entre pacotes, segurança furando a fila, revisão independente e CI
verde na HEAD exata). Este pacote registra a regra; não altera a
configuração nem os limites do Dependabot.

## Declaração de reuso e frequência

Consultados e reaproveitados: SOP entre agentes (fonte canônica),
`AGENTS.md` da raiz, entradas dos templates, Scrumban,
`versionamento-templates.md` (regra de versão/changelog) e o padrão
de teste de paridade de `tests/test_paridade_agentes.py`. Lacuna
encontrada: nenhuma superfície herdada carregava regra de PRs abertos
— é o que este pacote fecha. Registro de frequência em
`registro/frequencia-acesso/2026-12.jsonl`, id
`2026-12-19-vtx-010-produtor-metodo-1-pr`.
