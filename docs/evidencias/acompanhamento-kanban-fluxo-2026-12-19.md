# Requisito: detalhe por projeto, kanban e fluxo planejado (2026-12-19)

Samuel, 2026-12-19 11:41: imprescindível na plataforma de acompanhamento
informação detalhada por projeto além de números — painel estilo
kanban/canvas com backlog, etapas e tarefas em cada etapa, clique na tarefa
abre detalhes, e visão do fluxo planejado em gráfico visual com as etapas a
seguir. Registrado como requisito da concepção em andamento: entrada para a
aprovação do desenho no editor, sem redesenho sem aprovação e sem dado real.

## Auditoria

- `fase` já agrupava tarefas tematicamente; não havia etapa por tarefa nem
  fluxo planejado ordenado com dependências — a plataforma teria de inventar
  colunas e arestas. Perfil tinha só `etapa` única do projeto. Evento JSON
  não movia tarefa de etapa.

## Delta

- `backlog/SCHEMA.md` (core e template): `fluxo.etapas` (id, nome, ordem,
  depende_de) e `etapa` da tarefa/diário; kanban, clique e gráfico definidos
  a partir desses campos; legado sem fluxo usa `fase`, sem gráfico inventado.
- `scripts/validar_backlog.py`: valida fluxo (ids/ordens únicos, depende_de
  existente, sem ciclo) e `etapa` de tarefa e diário, fail-closed.
- Evento JSON (schema core e template) ganha `etapa`; aplicador recusa etapa
  inexistente e grava no diário, preservando status.
- Template nasce com fluxo exemplo editável e perfil apontando para ele.

Reuso: schemas de backlog/evento/frequência existentes; nenhum dado real,
nada publicado, nenhum redesenho da plataforma.
