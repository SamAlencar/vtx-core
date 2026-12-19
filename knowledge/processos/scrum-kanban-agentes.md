# Scrum e Kanban adaptados a agentes

> VTX-012 · Fase F1 · Base de Conhecimento. Como a VTX organiza o ritmo de trabalho dos agentes de IA combinando Scrum (metas e cadência) e Kanban (fluxo puxado e limite de WIP). Complementa o [SOP entre agentes](fluxo-entre-agentes.md), que define as etapas e as passagens.

## 1. Conceitos essenciais
**Scrum** (Scrum Guide 2020): trabalho em Sprints de duração fixa com uma **Meta da Sprint**. Papéis: Product Owner (valor e prioridade), Scrum Master (eficácia do time) e Developers (entrega). Eventos: Planejamento, Daily, Revisão e Retrospectiva. Artefatos: Product Backlog, Sprint Backlog e Incremento, cada um com um compromisso (Meta do Produto, Meta da Sprint, Definition of Done).

**Kanban** (Kanban Guide 2020): otimizar o fluxo de valor com três práticas: **visualizar** o trabalho num quadro, **limitar o trabalho em andamento (WIP)** e **gerenciar ativamente** os itens em fluxo. Métricas: WIP, **throughput** (itens concluídos por período), **tempo de ciclo** (início → fim) e **idade do item** (há quanto tempo está aberto). Lei de Little: tempo de ciclo médio ≈ WIP médio ÷ throughput, ou seja, menos WIP dá entrega mais rápida.

## 2. O que muda quando o time é de agentes

| Aspecto | Time humano | Time de agentes VTX | Consequência |
|---|---|---|---|
| Capacidade | Horas e pessoas | **Cota semanal compartilhada** (tokens/sessões) | Planejar em tarefas por dia, não em horas |
| Memória | Lembra da conversa | Cada sessão começa do zero | Tudo passa por artefato no repositório |
| Velocidade | Limitada por cansaço | Rápida, mas erra com contexto ruim | Lotes pequenos e revisão obrigatória |
| Reuniões | Síncronas | Não existem | Eventos viram **arquivos** |
| Decisão final | Time / PO | **Samuel** (dono do produto) | Portões de aprovação explícitos |
| Risco típico | Atraso | Alucinação, retrabalho, escopo inventado | DoD rígida, autor ≠ revisor |

## 3. Modelo VTX (híbrido "Scrumban")
- **Cadência de planejamento:** planejar em incrementos curtos (referência semanal), mas iniciar uma nova onda somente após conferir capacidade, bloqueios, prioridades e a situação real do backlog. A semana é uma janela de revisão, não uma promessa de trabalho diário.
- **Fluxo Kanban:** puxar o próximo item executável por prioridade e dependências; limitar WIP por agente e integrar pelo método 1 PR por vez com produção em paralelo ([SOP §4.1](fluxo-entre-agentes.md)): pacotes inteiros prontos sem abrir PR, só 1 PR aberto por vez por repositório; o orquestrador controla a vaga do PR (produtor declara pronto sem abrir PR por conta própria, orquestrador escolhe o próximo e despacha o revisor, revisor mescla e avisa o orquestrador, que libera a vaga). PR automático do Dependabot fica fora da vaga de produção, mas dentro da integração sequencial do orquestrador: um por vez entre pacotes, segurança fura a fila, revisão independente e CI verde na HEAD exata. O orquestrador pode abrir múltiplos PRs caso um não defase o outro: conjuntos de arquivos disjuntos, nenhum arquivo compartilhado e nenhuma dependência de conteúdo entre eles; na dúvida, 1 PR por vez, e o orquestrador declara a disjunção ao abrir.
- **Papéis:**
  - *Product Owner* = **Samuel** decide escopo e prioridade; o agente **Produto** prepara e refina o backlog para ele.
  - *Scrum Master / gestor de fluxo* = **Orquestrador**: cuida do quadro, WIP, bloqueios e cadência.
  - *Developers* = Arquiteto, Dev Backend, Dev Frontend-Mobile, QA, DevOps/SRE e especialistas.
- **Quadro do backlog:** os estados oficiais são `a fazer`, `em andamento`, `aguardando`, `concluído` e `cancelado`. Etapas internas de um PR (implementação, QA, revisão independente e aprovação humana quando exigida) são registradas no PR, não inventadas como novos estados do backlog. No vtx-core, a fonte de verdade é `backlog/projeto.yaml` conciliado com os diários; o ROADMAP é derivado.

## 4. Eventos adaptados (assíncronos, por artefato)

| Evento | Como acontece na VTX | Artefato |
|---|---|---|
| Planejamento | Orquestrador escolhe a meta e os itens compatíveis com a capacidade efetivamente verificada | Meta + lista de IDs no resumo semanal |
| Status assíncrono | Cada sessão registra avanço, evidência, bloqueio e próximo passo; não pressupõe reunião diária nem atividade em todos os dias | `backlog/AAAA-MM-DD.yaml` |
| Refinamento | Produto quebra itens grandes e completa critérios de aceite antes de entrarem em `Dev` | Backlog mestre atualizado |
| Revisão | Demonstração do incremento ao Samuel com links | Resumo semanal (Drive + painel) |
| Retrospectiva | 3 perguntas: o que funcionou, o que travou, o que mudar; 1 ação concreta | Seção "Lições" no relatório semanal |

## 5. Regras de fluxo
1. **WIP = 1 tarefa ativa por agente.** Itens bloqueados devem ser marcados como `aguardando`, com motivo, responsável pela liberação e condição de retomada; não contam como trabalho ativo. Limite de aprovação humana deve ser respeitado, sem converter aprovação de PR em autorização para decisões A2.
2. **Puxar, não empurrar:** um item só avança quando a etapa seguinte tem vaga e a DoD da etapa atual foi cumprida.
3. **Definition of Ready:** critérios de aceite, dependências resolvidas, entregável e caminho definidos.
4. **Definition of Done:** artefato salvo, critérios atendidos, testes/CI verdes (skill `verification-before-completion`), revisão independente na HEAD final, conversas resolvidas e backlog diário atualizado. Aprovação não equivale a integração.
5. **Item grande demais** (não cabe numa sessão) volta para refinamento e é dividido.
6. **Bloqueado por mais de 1 dia ativo** → pular para o próximo item e registrar; escalar se for decisão do Samuel.
7. **Integração de PR:** o autor não integra o próprio trabalho. O verificador responsável pelo ciclo do PR faz a sincronização da branch com a `main`, confirma a integridade do diff, acompanha a CI e obtém revisão independente aprovada na HEAD exata. Somente então, com CI verde, conversas resolvidas e todos os portões satisfeitos, o próprio verificador autorizado realiza o merge. Se qualquer condição falhar, mantém o PR aberto e comunica o bloqueio; nunca contorna regras de proteção.
8. **Sem story points.** Tamanho em P/M/G: P = uma sessão delimitada, M = até duas sessões, G = decompor antes de executar. A previsão usa histórico recente de throughput e dias ativos, conforme `knowledge/gestao/estimativas.md` e `knowledge/ROADMAP.md`; não extrapolar uma meta fixa por semana.

## 6. Métricas acompanhadas (semanal)
- **Throughput:** itens concluídos por período, medidos a partir dos diários e do backlog; declarar janela, dias ativos e regra de contagem.
- **Progresso e previsão:** usar a previsão gerada a partir do backlog atual; mostrar separadamente trabalho executável, aguardando liberação e dependências.
- **Idade dos itens:** medir tempo corrido e dias ativos em andamento/aguardando; escalar por bloqueio real, não apenas por ultrapassar um número fixo de dias.
- **Tempo de ciclo:** medir início → conclusão e identificar espera por CI, revisão ou decisão.
- **Retrabalho:** registrar devoluções de QA/revisão e causa; não impor meta sem baseline confiável.
- **Capacidade/cota:** registrar somente dados efetivamente disponíveis. Não inferir consumo, disponibilidade ou limite de tokens. Se não houver medição, declarar “não medido” e planejar conservadoramente.

## 7. Exemplo: leitura do backlog atual

O número de tarefas e a previsão mudam com novas entregas, dependências e liberações. Não reutilizar contagens antigas como se fossem atuais. Para responder “o que vem agora”:

1. ler `backlog/projeto.yaml` e os diários relevantes;
2. excluir tarefas canceladas e verificar dependências concluídas;
3. distinguir `a fazer` executável de `aguardando` e de `em andamento`;
4. consultar `knowledge/ROADMAP.md`, gerado a partir do estado efetivo, e recalcular se o backlog mudou;
5. informar a data-base e a regra de contagem junto com qualquer número.

O throughput é histórico, não uma meta imposta. Uma previsão não é compromisso nem autorização para ampliar escopo.

## 8. Checklist do Orquestrador
- [ ] Janela de revisão definida sem promessa de volume diário
- [ ] Quadro reflete o estado real (diário do dia salvo e painel sincronizado)
- [ ] Nenhum agente com mais de 1 item ativo
- [ ] Itens em `Dev` têm critérios de aceite (DoR)
- [ ] DoD verificada com evidência antes de marcar concluído
- [ ] Throughput, janela de medição, dias ativos e previsão registrados com data-base
- [ ] Capacidade não medida identificada como desconhecida, sem inferir cota
- [ ] Retrospectiva com 1 ação de melhoria

## Fontes
- Schwaber, K.; Sutherland, J. *The Scrum Guide* (2020): https://scrumguides.org/scrum-guide.html
- Vacanti, D.; Coleman, Y. *The Kanban Guide* (2020): https://kanbanguides.org/
- Scrum.org, *The Kanban Guide for Scrum Teams*: https://www.scrum.org/resources/kanban-guide-scrum-teams
- Anderson, D. *Kanban: Successful Evolutionary Change for Your Technology Business* (2010).
- Little, J. D. C. *A Proof for the Queuing Formula L = λW* (1961), Operations Research 9(3).
- DORA, *Working in small batches*: https://dora.dev/capabilities/working-in-small-batches/
- Anthropic, *Building effective agents* (2024): https://www.anthropic.com/research/building-effective-agents
- Hong et al., *MetaGPT* (2023): https://arxiv.org/abs/2308.00352
