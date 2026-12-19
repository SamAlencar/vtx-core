# Estimativas e planejamento

> VTX-030 · Fase F5 · Gestão · v1 de 2026-12-05. Como a VTX estima **esforço e prazo técnico** de um projeto feito por agentes, com números medidos no próprio vtx-core. Complementa [Scrum e Kanban adaptados](../processos/scrum-kanban-agentes.md) (regra 7: sem story points, previsão por throughput) e a gestão de projeto em `knowledge/gestao/gestao-de-projetos.md` (VTX-029: plano de base, riscos, mudança).

> **Fronteira:** estimativa aqui é de trabalho e calendário. Preço, proposta e contrato ficam fora do vtx-core (agentes de vendas). O prazo do primeiro cliente pagante é dependência externa, não aceite deste documento.

## 1. Conceitos

| Termo | Na VTX |
|---|---|
| Estimativa × compromisso × meta | Estimativa é uma faixa com probabilidade; compromisso é a data-alvo do plano de base (A2); meta é o desejo. Não confundir os três |
| Cone de incerteza | O erro de uma estimativa é maior no começo e cai à medida que requisitos e arquitetura se fixam (Boehm; McConnell). Por isso se re-estima a cada semana, não uma vez |
| Viés de otimismo | Previsões "de dentro" (somando tarefas) saem otimistas; a correção é olhar o desempenho real de casos parecidos (*reference class forecasting*, Flyvbjerg) |
| Throughput | Itens concluídos por período (Kanban Guide). Base da previsão: o histórico, não o palpite |
| Tempo de ciclo / idade | Do início ao fim de um item / há quanto tempo um item aberto está aberto (Kanban Guide) |
| Dias ativos | Dias em que os agentes de fato trabalharam no projeto (há diário ou merge). A cota semanal e as pausas fazem a fração ser bem menor que 100% |
| Espera | Tempo parado aguardando A2, revisão ou dependência externa. Em time de agentes costuma dominar o prazo |
| Três pontos | Otimista *a*, provável *m*, pessimista *b*; PERT: E = (a + 4m + b) / 6, desvio ≈ (b − a) / 6. Só para trabalho novo sem histórico |
| P50 / P85 | Valor que 50% / 85% dos casos históricos não ultrapassam. A data informada é a P85 |

## 2. Metodologia

1. **Decompor** o recorte do plano de base em itens P ou M (P = 1 sessão, M = 2; G volta ao refinamento), como na regra 7 do Scrum/Kanban: **sem story points** nem horas por tarefa.
   - **Contagem × esforço:** o backlog conta cada tarefa uma vez; a previsão pode ponderar G como duas unidades de esforço até a decomposição. Exibir sempre as duas grandezas separadas. O throughput histórico é número de tarefas concluídas por dia ativo, portanto a equivalência de G é uma aproximação explícita, não uma medição direta.
2. **Separar três números**, que têm causas diferentes:
   - **Esforço de agente** = itens ÷ throughput por dia ativo.
   - **Prazo corrido** = dias ativos necessários ÷ fração de dias ativos + esperas conhecidas (A2, dependências). Itens em sequência (uma onda de PR depende da anterior) contam pela latência de revisão, não pelo throughput.
   - **Horas do Samuel** = pedidos A2, leitura de relatório, decisões. Contadas à parte, contra o teto do plano.
3. **Calibrar com a classe de referência**: usar os números medidos (seção 2.1) do próprio repositório; trabalho de tipo inédito usa três pontos até existir histórico.
4. **Informar faixa** (otimista a P85), nunca um número só. A data comprometida no plano de base é a P85 mais as esperas.
5. **Re-prever toda semana** no status semanal e mostrar o escopo junto: escopo que cresce derruba a data mesmo com throughput estável (2.2).
6. **Conferir no fim**: a retrospectiva preenche "prazo planejado × real (erro %)" ([modelo](../templates/retrospectiva.md)) com **erro = |real − estimado| ÷ real**. Erro acima de 30% vira ajuste desta página (fração de dias ativos, latência ou classe de referência).

### 2.1 Dados medidos no vtx-core (05/12/2026)

| Medida | Valor | Como reproduzir |
|---|---|---|
| Dias com diário, 10/10 a 05/12/2026 | 28 de 57 dias corridos (**49%**); buraco de 22 dias sem diário (02/11 a 23/11) | `ls backlog/2026-*.yaml` |
| Tarefas concluídas (primeira vez `concluído` num diário) | 118 → 2,1 por dia corrido, 4,2 por dia com diário; pico de 34 em 24/11 (auditoria e reclassificação) | ler `backlog/2026-*.yaml` com PyYAML |
| PRs mesclados #3 a #61 (24/11 a 05/12/2026) | 59 PRs em 5 dias com merge (22, 12, 9, 1 e 15) → **11,8 por dia ativo**; 4,9 por dia corrido; 5 de 12 dias ativos (42%) | `gh pr list --state merged --limit 100 --json number,createdAt,mergedAt` |
| Abertura → merge (61 PRs mesclados) | mediana 0,26 h (cerca de 16 min); **P85 ≈ 22 h**; cauda de 159 h e 186 h em PRs que esperaram dias sem trabalho | mesmo comando |
| Progresso (`proxima_tarefa.py` no commit do dia) | 18/10: 24/129 · 01/11: 59/165 · 24/11: 89/174 · 27/11: 109/200 · 04/12: 110/201 · 05/12: 117/202 | `git archive <commit> backlog` + `python3 scripts/proxima_tarefa.py <dir>` |

Leitura: a distribuição é bimodal. Quando há sessão, os agentes entregam em lote (dezenas de PRs em um dia, merge em minutos); entre sessões, nada anda. O que governa o calendário é **quantos dias ativos** haverá e **quantas ondas em sequência** o trabalho exige, não a velocidade dentro do dia.

### 2.2 Retro-teste: a previsão de 18/10/2026

O Scrum/Kanban (§7) previu em 18/10: 24 de 129 concluídas, 2 por dia, término perto de 10/12/2026. Medido em 05/12 (48 dias depois): 24 → 117 concluídas, 93 contra 96 previstas (**erro de throughput de 3%**). Mas o escopo ativo foi de 129 → 202 tarefas (+57%) e ainda faltam 85. O método de throughput acertou; a **data** errou porque o escopo cresceu e ninguém re-previu com o escopo novo. Daí os passos 4 e 5.

## 3. Exemplo: previsão registrada do med-hub, incremento 1

Plano de base: `docs/plano.md` no repositório privado `SamAlencar/4medco-med-hub` (data-alvo 31/01/2027, teto 1,5 h/semana do Samuel). Itens em sequência, segundo os marcos do plano:

| # | Item | Tamanho | Depende de |
|---|---|---|---|
| 1 | VTX-197: repositório gerado pelo bootstrap e uma tarefa por HU | P | **A2 do Samuel** (`aguardando`) |
| 2 | HU-01 cadastro, login, recuperação | M | 1 |
| 3 | HU-04 aceite de termos e reaceite | P | 2 |
| 4 | HU-02a perfil por tela, CPF validado em `src/dominio/` | P | 2 |
| 5 | HU-02b CRM pelo chat com confirmação e log de auditoria | M | 4 |
| 6 | e2e da jornada cadastro → aceite → perfil | P | 3, 5 |
| 7 | Relatório de QA | P | 6 |
| 8 | Retrospectiva (VTX-205) | P | 7 |

- **Esforço de agente:** 8 itens ÷ 11,8 por dia ativo ≈ 0,7 dia ativo. Não é o gargalo.
- **Prazo corrido (P85):** 8 ondas em sequência × até 1 dia ativo cada (P85 de abertura → merge ≈ 22 h) = 8 dias ativos ÷ 0,49 = **16 dias corridos depois do A2 da VTX-197**. Com a fração recente (42%) daria 19 dias, dentro da faixa abaixo.
- **Otimista:** ondas mescladas na mesma sessão (mediana de 16 min), 2 dias ativos ≈ 4 dias corridos. **Faixa: 4 a 16 dias corridos após o A2.**
- **Horas do Samuel** (do plano): A2 do repositório (cerca de 15 min) e leitura do relatório final (cerca de 30 min); conta de homologação só se ele quiser preview.
- **Data prevista:** data do A2 + 16 dias corridos. Com o A2 até o marco de 20/12/2026, entrega até 05/01/2027, com folga para 31/01/2027. Sem A2 até 15/01/2027, a data-alvo fica em risco e vira pedido de mudança.

**Calibração (aceite da VTX-030):** na retrospectiva do incremento, real = dias corridos entre o `respondido_em` do A2 da VTX-197 e o aceite do incremento. Com erro = |real − estimado| ÷ real ≤ 30% e estimado = 16, a previsão está calibrada se o real ficar entre **13 a 22** dias corridos. Fora disso, a retrospectiva registra qual fator errou e ajusta a seção 2.1. Enquanto o incremento não fecha, este aceite fica pendente.

### 3.1 Previsão do backlog inteiro (VTX-248)

O mesmo método roda sobre o backlog do vtx-core em [`scripts/previsao_backlog.py`](../../scripts/previsao_backlog.py), e o [`ROADMAP`](../ROADMAP.md) traz a tabela por fase. Toda tarefa aberta tem `tamanho` P, M ou G no `backlog/projeto.yaml`. A unidade é a tarefa dos dois lados: P/M valem 1 unidade e G vale 2 (volta ao refinamento antes de executar; a tabela mostra quantas G cada fase tem). A classe de referência é a janela dos últimos 28 dias de diário. **Dia ativo** é o diário com ao menos uma tarefa em `em andamento` ou `concluído`; diário vazio ou com entradas apenas em `a fazer`, `aguardando` ou `cancelado` não conta. Dias ativos sem nova conclusão entram com throughput zero, evitando inflar a taxa ao medir somente dias de entrega. Cada ID concluído só conta uma vez, na primeira data de conclusão. **Otimista** = tarefas acumuladas em ordem de prioridade ÷ throughput P50 por dia ativo ÷ fração de dias ativos. **Realista** = o mesmo com o P15, ou a cadeia de dependências abertas (uma onda de revisão por dia ativo) quando ela for maior. Ciclos em `depende_de` invalidam a previsão e são reportados com a sequência de IDs; não são truncados silenciosamente. Tarefas `aguardando` (inclusive as que só andam com demanda real, como VTX-203, 206 e 207) ficam sem data absoluta: mostram só a duração depois da liberação, porque a espera pelo Samuel ou por dependência externa domina o prazo (§1). A data-base é o diário mais recente, para o ROADMAP gerado ser reproduzível. O resumo do ROADMAP traz ainda o subtotal executável **fora dos pilotos** (F11 acompanhamento e F13 plataforma-projetos), com tarefas, unidades e datas otimista/realista próprias, para a leitura do backlog executável não misturar os pilotos; os pilotos continuam nas linhas por fase e nos totais gerais (VTX-248).

### 3.2 Acompanhamento em 17/12/2026 (parcial nomeada)

O relógio da calibração já começou e a **estimativa congelada** não muda: reestimar agora destruiria a conferência. Re-previsão operacional semanal (§2, passo 5) pode existir para gestão, mas o aceite continua sendo medido contra os 16 dias registrados em 05/12/2026.

- **A2 da VTX-197:** respondido em **11/12/2026** (`aprovacao.respondido_em` no diário de 2026-12-11; evidência em `docs/decisoes/2026-12-11-decisoes-samuel.md`). O repositório do piloto foi gerado por bootstrap em 12/12/2026 com CI verde (diário de 2026-12-12).
- **Data prevista (P85):** 11/12/2026 + 16 dias corridos = **27/12/2026**. Janela de aceite calibrado (erro ≤ 30%): real de 13 a 22 dias, ou seja, aceite entre **24/12/2026 a 02/01/2027**.
- **Decorridos em 17/12/2026:** 6 dias. As três histórias fecharam no repositório do produto `SamAlencar/4medco-med-hub`, todas em 16/12/2026: VTX-245 (HU-01) no PR #1 (merge `c3618b30`), VTX-246 (HU-04) no PR #3 (merge `e6f9b830`) e VTX-247 (HU-02) no PR #4 (merge `b8f13a00`), cada uma com CI verde na HEAD final exata, veredito independente e o e2e da jornada cadastro → aceite → perfil verde no PR #4. O relatório de QA (item 7) foi preparado em `testes/relatorio-qa-incremento-1.md` no med-hub e o PR #5 mesclado em `63a61fff` (HEAD `10068e76141ecbaef699100fc56950a4c4f49c5c`), com veredito independente aprovado e CI `qualidade` + `web` success nessa HEAD. **Nenhum aceite de incremento registrado**: a conclusão das histórias e o merge do relatório de QA não inferem o aceite de Samuel.
- **Cenário, não aceite:** se o aceite fosse registrado em 17/12/2026, o real seria 6 dias e o erro |6 − 16| ÷ 6 = 166,7%, muito fora da faixa de 13 a 22 dias. Nesse caso a retrospectiva registra o fator que errou (ondas mescladas no mesmo dia; fração de dias ativos e latência de revisão superestimadas para esta operação) e ajusta a seção 2.1 — mas erro acima de 30% **não atende ao aceite** da VTX-030 (estimativa calibrada com erro de no máximo 30%): a tarefa não fecha como calibrada por essa via, e o fechamento passaria a exigir nova calibração ou decisão de Samuel sobre o aceite. Aceite dentro da janela de 24/12/2026 a 02/01/2027 fecha como calibrada.
- **Conferência reproduzível:** `python scripts/calibracao_estimativa.py --hoje 2026-12-17` lê o A2 e o status das histórias do backlog e devolve `status: pendente`, sem inferir aceite da conclusão de história. Na retrospectiva, rodar com `--aceite AAAA-MM-DD` (data do aceite registrada): o script devolve dias reais, erro e `calibrada` ou `fora_da_faixa`. A conferência é fail-closed: o estimado é imposto em 16 dias (`--estimado` diferente é recusado, para ninguém ajustar a estimativa ao prazo real), aceite com alguma história do incremento fora de `concluído` é recusado, id duplicado no backlog não sobrescreve o início e datas só entram no formato canônico AAAA-MM-DD, sem ecoar valor inválido. O início também é congelado em 11/12/2026: diário posterior não move o `respondido_em` para ajustar o relógio ao aceite (mover e restaurar também é recusado), e aceite anterior à conclusão registrada das histórias, ou com história reaberta na data do aceite, é recusado mesmo que o status final seja `concluído`. Id variante de tarefa relevante (inclusive homóglifo de outro alfabeto, forma de compatibilidade Unicode e leet de dígito), `data` do diário divergente do nome do arquivo e divergência no mestre mascarada por diário posterior também são recusados; backlog com UTF-8 inválido é recusado como ilegível, sem eco. Se em 03/01/2027 ainda não houver aceite, o estado vira `vencida_sem_aceite`: com 23 dias decorridos, mesmo aceitando nesse dia o erro seria 7/23 ≈ 30,4% > 30%, ou seja, calibração reprovada aguardando registro, não pendência de medição.
- **O que falta para fechar a VTX-030:** o aceite registrado de Samuel sobre o incremento 1 (histórias concluídas, e2e verde e relatório de QA) e a retrospectiva registrando prazo real e erro. Com erro ≤ 30%, a tarefa fecha como concluída com essa evidência; com erro > 30%, o aceite não é atendido: a retrospectiva registra qual fator errou, ajusta a seção 2.1 e nenhuma nova estimativa é tratada como calibrada antes disso — o fechamento exige nova calibração ou decisão de Samuel sobre o aceite. Limites nomeados do incremento que não bloqueiam o aceite das histórias, mas seguem abertos: projeto Supabase Free de desenvolvimento do Samuel (persistência e RLS reais na nuvem) e modelo real do chat como decisão futura/A2. Até o aceite e a retrospectiva, a VTX-030 fica `aguardando` (parcial nomeada), não concluída.

## 4. Checklist

- [ ] Recorte decomposto em itens P/M; nenhum G; sem story points
- [ ] Esforço de agente, prazo corrido e horas do Samuel estimados separadamente
- [ ] Ondas em sequência e esperas (A2, dependências externas) listadas no prazo
- [ ] Classe de referência do repositório usada (2.1); três pontos só para trabalho inédito
- [ ] Faixa otimista–P85 informada; data-alvo do plano = P85 + esperas
- [ ] Re-previsão semanal com escopo atual no status semanal
- [ ] Retrospectiva com erro = |real − estimado| ÷ real; acima de 30% gera ajuste nesta página
- [ ] Nada de valor comercial na estimativa (só esforço e calendário)

## 5. Fontes

Conferidas em 05/12/2026 (curl). Dados internos medidos no mesmo dia, no commit `db47050` de `origin/main`.

- *The Kanban Guide* (versão 2025.5; throughput, tempo de ciclo, idade do item): https://kanbanguides.org/
- Vacanti, D. *When Will It Be Done?* (previsão probabilística, Monte Carlo × projeção linear): https://leanpub.com/whenwillitbedone
- Flyvbjerg, B. *From Nobel Prize to Project Management: Getting Risks Right* (2006; viés de otimismo e reference class forecasting): https://arxiv.org/abs/1302.3642
- Wikipedia, *Cone of Uncertainty* (Boehm, "Funnel Curve"; McConnell): https://en.wikipedia.org/wiki/Cone_of_Uncertainty
- Wikipedia, *Three-point estimation* (E = (a + 4m + b) / 6): https://en.wikipedia.org/wiki/Three-point_estimation
- Cohn, M. *Agile Estimating and Planning* (2005): https://www.mountaingoatsoftware.com/books/agile-estimating-and-planning
- DORA, *Software delivery performance metrics* (change lead time): https://dora.dev/guides/dora-metrics-four-keys/
- Internas: [Scrum e Kanban adaptados](../processos/scrum-kanban-agentes.md) §5 e §7, plano do med-hub (`docs/plano.md` no repositório privado `SamAlencar/4medco-med-hub`), [modelo de retrospectiva](../templates/retrospectiva.md), [`scripts/proxima_tarefa.py`](../../scripts/proxima_tarefa.py).
