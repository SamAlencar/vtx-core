# VTX-097 — diário, symlink interno e rótulos no catálogo de projetos

Data: 2026-12-17
Base `vtx-core` ao despachar: `28a43225ac6dae6bea9fbd026c92d13c6a8cae82`
Base `vtx-core` da reconciliação: `4b34146c1484d00729f297c01b61d403c70ad942`
Base `vtx-acompanhamento`: `844741fd3037f6920668af26c0c4eb35c9364c23`

## Reverificação

Na `main` atual, a VTX-097 está `em andamento`, entregável
`vtx-acompanhamento/gerador/`, depende da VTX-094, e o diário de
2026-12-17 tem uma entrada `em andamento`. O mecanismo sintético de
catálogo e o endurecimento anterior já estão mesclados no
`vtx-acompanhamento` (PRs #13 e #24); a inclusão operacional de
clientes segue bloqueada pela VTX-094 (semana de uso real e decisão
continuar/pivotar, dono Samuel), e nenhuma decisão nova em
`backlog/decisoes.yaml` libera cliente ou repositório real. VTX-097
segue parcial nomeada, não concluída; ROADMAP sem diff (status e
dependência não mudam).

## Restante executável entregue

Sondagem adversarial só com sintético reproduziu fail-open no mesmo
gerador mesclado: diário do snapshot com status ausente, `null` ou
inválido sobrescrevia o mestre e a biblioteca canônica coagia para
`a fazer`, mascarando tarefa `concluído`; data declarada divergente
do nome do arquivo mudava a precedência temporal; id duplicado no
mesmo dia fazia o último vencer em silêncio. Link simbólico interno
no caminho declarado lia outro snapshot e atribuía as tarefas ao
repositório errado; link em `backlog/` ou num diário duplicava o dia
sem o caminho declarado mudar. Apelido aceitava domínio nu
(`cliente.exemplo.com`) e `www` espaçado. Título/fase com quebra de
linha ou invisível (bidi/zero-width) entrava no painel, id duplicado
só por caixa (`APP-1`/`app-1`) colidia no painel e nos ids de
evento, e tarefa podia depender de si mesma.

Correção no mesmo `gerador/gerar.py` do `vtx-acompanhamento` PR #27
(branch `vtx-097-diario-symlink-catalogo`, HEAD
`91af127de819c2c0303de53604ca1873c1fa3d7a` sobre a main `844741fd`
daquele repositório, CI 2/2 verde nessa HEAD exata incluindo
`preview-and-generator-tests`, aguardando revisão independente):
diário declara a data do nome do arquivo, com status válido
obrigatório em cada entrada e sem id duplicado no dia; link
simbólico em qualquer componente do caminho, em `backlog/` ou nos
YAML lidos é recusado mesmo dentro da raiz/snapshot; apelido recusa
domínio nu e `www` espaçado; campo curto de tarefa/fase recusa
controle, quebra de linha e invisível (notas livres seguem
multilinha); duplicidade de id/dependência sem caixa e sem tarefa
depender de si mesma. Regra em `gerador/README.md` e evidência
completa naquele repositório em
`docs/evidencias/vtx-097-diario-symlink-catalogo-2026-12-17.md`.

## Testes

- Quatro regressões sintéticas novas em
  `tests/test_gerador_projetos.py` do `vtx-acompanhamento`.
- Local: `test_gerador_projetos` + `test_gerador` 31/31 verdes com a
  biblioteca canônica; as 307 tarefas e 15 fases reais da `main`
  passam na sanitização estrita e o snapshot parcial real (mestre +
  diário de 2026-12-17) passa na validação nova, sem sobrebloqueio.
- Ruff indisponível local e suíte completa não rodada localmente
  (declarado); o CI dos PRs é a evidência integral na HEAD exata.

## Frequência de acesso e reuso

Uma linha do produtor acrescentada a
`registro/frequencia-acesso/2026-12.jsonl` neste PR (246 registros,
ids únicos, validada pelo `medir_uso.py` sem linhas inválidas).
**Reuso:** biblioteca canônica `backlog_lib.carregar()`/`ler_yaml()`,
allowlist e sanitização existentes do gerador, fixture sintética
`demo-org/*`, testes `unittest` e workflows existentes. Skills,
bibliotecas, dependências e serviços novos: nenhum.

## Parcial nomeada

**VTX-094 — uso real por uma semana e decisão continuar/pivotar.**
Dono: Samuel. Sem A2 executada, custo, publicação, segredo, dado
real ou pessoal de cliente, ou mudança administrativa; só sintético.
Produtor não revisa nem mescla o próprio PR.
