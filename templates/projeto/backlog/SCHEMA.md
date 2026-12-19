# Formato dos registros do projeto

Mesmo formato do `vtx-core` (fonte canônica: `backlog/SCHEMA.md` do core);
este arquivo é o resumo operacional para o projeto nascer acompanhável
pela plataforma de acompanhamento. Em divergência, vale o core.

## Arquivos

| Arquivo | O que é | Quando registrar |
|---|---|---|
| `backlog/projeto.yaml` | Backlog mestre: fases e tarefas com id, título, fase, área, prioridade, status base, tamanho e aceite nas notas | Tarefa nova entra primeiro aqui |
| `backlog/AAAA-MM-DD.yaml` | Diário do dia: status efetivo das tarefas citadas | Ao fim de cada execução/PR que muda status |
| `backlog/decisoes.yaml` | Registro único de decisões A2 | Decisão do Samuel: pedido, resposta, resultado e evidência |
| `registro/aprovacoes.yaml` | Fila local de aprovações A2 pendentes | Ao pedir aprovação; não é canal de resposta nem autorização |
| `docs/evidencias/` | Evidência verificável por tarefa (teste, comando, checklist) | Junto da entrega que reivindica conclusão |
| `registro/frequencia-acesso/AAAA-MM.jsonl` | Uma linha por execução/PR: arquivos consultados/reaproveitados, utilidade, lacunas | Ao fim de cada execução/PR, no mesmo PR |
| `docs/perfil-projeto.yaml` | Perfil/manifesto que a plataforma lê: nome, slug, repositório e caminhos dos registros | Na criação e quando mudar escopo/risco/etapa |

## Regras
- **Fluxo planejado/kanban:** `fluxo.etapas` (id, nome, ordem, depende_de)
  no mestre são as colunas do kanban e as arestas do gráfico da plataforma;
  `etapa` da tarefa (diário mais recente prevalece) diz em que coluna ela
  está; clique abre os campos da tarefa. Sem fluxo, usa-se `fase` e nenhum
  gráfico é inventado. Mover de etapa: evento JSON com `etapa`.


- **Status efetivo** = diário mais recente que cita o id; senão, o mestre.
  Valores: `a fazer`, `em andamento`, `concluído`, `aguardando`, `cancelado`.
- `aguardando` e `cancelado` exigem motivo nas notas.
- Conclusão só com evidência verificável em `docs/evidencias/` ou link de PR.
- Sem dado de cliente, dado pessoal ou segredo em nenhum registro.
- Frequência de acesso segue `registro/frequencia-acesso/esquema.json`
  (cópia do esquema do core); `null` = não observável, nunca zero.

## Arquivos compartilhados (critério de disjunção de PRs)

Estes arquivos são tocados por quase toda entrega e, por isso, defasam
PRs paralelos: `backlog/projeto.yaml`, diário do dia
(`backlog/AAAA-MM-DD.yaml`), `backlog/decisoes.yaml`,
`registro/aprovacoes.yaml`, `registro/frequencia-acesso/AAAA-MM.jsonl`,
`docs/perfil-projeto.yaml` e lockfiles. Dois PRs só abrem em paralelo se
os conjuntos de arquivos forem disjuntos, sem nenhum destes em comum e
sem dependência de conteúdo; na dúvida, 1 PR por vez, sob o orquestrador.

## Gantt adaptado: previsto x executado (Samuel, 2026-12-19)

Kanban está decidido; ao lado dele, a plataforma exibe Gantt adaptado para
visualizar fluxos paralelos e prever alocação de recursos. Adaptação: nada de
data seca fingindo precisão.

- **Previsto** (dono: orquestrador, único escritor via evento JSON `plano`):
  em `fluxo.etapas[].plano` e/ou `tarefas[].plano` do mestre —
  `previsto: {inicio_min, inicio_max, fim_min, fim_max}` (faixa),
  `recurso` (slug da frente/recurso alocado; barras do mesmo recurso em
  janelas sobrepostas = conflito de alocação visível) e dependências
  (`depende_de` da etapa/tarefa, já validadas sem ciclo/inexistente).
- **Executado** é derivado, nunca digitado no plano: início = primeiro
  diário/evento `em andamento`, fim = diário/evento `concluído` com
  evidência, etapa atual = diário mais recente. Agentes emitem evento de
  início/conclusão; só o orquestrador emite `plano` (previsto/alocação).
- **Aguardando gatilho** não tem barra inventada: `plano: {gatilho: "..."}`
  sem `previsto`, marco aberto no gráfico. Validação fail-closed recusa
  janela incoerente, recurso fora de slug e previsto em tarefa aguardando.
- **Planejado passado opcional** (Samuel, 2026-12-19 11:56): interruptor
  mostrar/ocultar o previsto já passado no Gantt; o executado permanece
  sempre visível. A preferência é salva com as personalizações do usuário
  atrás do login. Sem redesenho sem aprovação do desenho.
