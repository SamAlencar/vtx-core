# Modelo: relatório diário e de sprint

> VTX-038 · Templates. Dois resumos de leitura escritos pelo Orquestrador: o **diário** (o que a rotina fez hoje) e o **de sprint** (a semana, sexta a sexta). Copie o bloco; não edite este arquivo.

## Como usar

- **Diário:** o registro oficial do dia continua sendo `backlog/AAAA-MM-DD.yaml` ([Scrum e Kanban](../processos/scrum-kanban-agentes.md) §4). O relatório diário é um resumo curto para quem lê, montado a partir do diário e dos PRs do dia. Não repete as `notas` inteiras: aponta o id e o PR.
- **Sprint:** é o "resumo semanal" citado no Scrumban (§4 e §6), na [governança](../processos/governanca-e-aprovacoes.md) (decisões A1) e na [operação de agentes](../processos/operacao-de-agentes.md) (Lições).
- **Números só com fonte:** progresso de `python scripts/proxima_tarefa.py`, throughput contado nos diários da semana, PRs pelo `gh pr list`. Sem número medido, escreva `não medido`.
- **Sem dado pessoal, segredo ou valor de contrato.** Cite papéis e ids.
- **Bloqueio que espera o Samuel** aparece como tal, com a data do pedido; o relatório não pede aprovação de PR (o portão de merge é do revisor de IA).

## Modelo: relatório diário

```markdown
# Relatório diário: AAAA-MM-DD

Fonte: backlog/AAAA-MM-DD.yaml

## Feito

| Tarefa | Status | PR | Entrega em uma linha |
|---|---|---|---|
| VTX-000 | em andamento / concluído | #000 | `<o que foi entregue>` |

## Bloqueios

- VTX-000: `<motivo>`; espera `<Samuel (A2, pedido em AAAA-MM-DD) / dependência VTX-000 / revisor>`. Sem bloqueio: `nenhum`.

## Próxima

- VTX-000: `<título>` (`proxima_tarefa.py`), ou `<motivo de pular>`.

## Progresso

- `<n>/<total> (<pct>%)` segundo `proxima_tarefa.py`.
```

## Modelo: relatório de sprint

```markdown
# Relatório de sprint: AAAA-MM-DD a AAAA-MM-DD

## Meta

- `<meta da semana em uma frase>`: atingida / parcial / não atingida (`<por quê>`).

## Entregas

| Tarefa | PR | Status ao fim da semana |
|---|---|---|
| VTX-000 | #000 | concluído |

## Throughput

- `<n>` tarefas concluídas na semana (meta atual: 14 = 2/dia); `<d>` dias com rodada.

## Progresso e previsão

- Progresso: `<n>/<total>`. Restantes ÷ throughput = `<x>` semanas; término previsto `<data>`, comparado com a meta.

## Cota

- Cota semanal usada: `<pct>%`. Acima de 70% antes de quinta: ritmo reduzido.

## Decisões

- A1: `<escolha e motivo>` (Samuel pode reverter).
- A2 pendentes do Samuel: `<id e data do pedido>`, ou `nenhum`.

## Bloqueios e idade

- `<id>`: `<motivo>`, parado há `<n>` dias (alerta acima de 3).

## Lições

- O que funcionou: `<fato com evidência>`.
- O que travou: `<fato com evidência>`.
- O que mudar: `<1 ação concreta>`, vira tarefa VTX se repetir.
```

## Checklist

- [ ] Diário do dia salvo em `backlog/AAAA-MM-DD.yaml` antes do relatório.
- [ ] Cada item cita id e PR; status igual ao status efetivo do backlog.
- [ ] Bloqueios com motivo e quem destrava.
- [ ] Sprint: meta, throughput, progresso e previsão, cota, decisões e lições preenchidos com fonte.
- [ ] Sem dado pessoal, segredo ou valor de contrato.

## Fontes

- Schwaber, K.; Sutherland, J. *The Scrum Guide* (2020), Sprint Review: https://scrumguides.org/scrum-guide.html
- Vacanti, D.; Coleman, Y. *The Kanban Guide* (2020), métricas de fluxo: https://kanbanguides.org/
- Cadência, daily e métricas semanais da VTX: [Scrum e Kanban adaptados a agentes](../processos/scrum-kanban-agentes.md).
- Faixa de previsão e throughput: [Estimativas e planejamento](../gestao/estimativas.md).
