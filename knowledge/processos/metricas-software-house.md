# Métricas da software house

Catálogo de indicadores operacionais da VTX (VTX-288): tempo de ciclo,
CI vermelho evitável, custo por entrega, capacidade e vazão de fechamento.
Cada indicador tem definição reproduzível, fonte identificada e decisão
operacional associada. Métrica sem decisão é vaidade: se um número não muda
nenhuma decisão de operação, ele sai do catálogo na revisão mensal.

## Fronteira com a VTX-254

Este documento cataloga métricas **da empresa e do fluxo** (quanto tempo,
quanto custa, quanta capacidade, quantas entregas fecham). O método de
avaliação da **qualidade dos agentes** — casos/dataset de evals, critérios
de veredito, retrabalho atribuível, handoff incompleto, reabertura e tempo
por tarefa como medida de agente — pertence à VTX-254
(`knowledge/processos/evals-agentes.md`) e não é redefinido aqui. Quando um
indicador deste catálogo usa um evento também medido pela VTX-254 (por
exemplo, CI vermelho), aqui ele entra apenas como agregado operacional do
fluxo; a atribuição de causa a agente, prompt ou ambiente é da VTX-254.

## Regras comuns de medição

- **Janela padrão:** 28 dias móveis, consolidada uma vez por mês, no
  primeiro dia útil. Janelas menores (semana) servem só para alerta
  operacional, nunca para comparar períodos de tamanhos diferentes.
- **Fonte antes do número:** todo valor publicado cita a fonte exata
  (API do GitHub, diário do backlog, registro de custo aprovado) e a
  janela. Número sem fonte e janela não é publicado.
- **Ausência não é zero:** denominador zero, fonte indisponível ou custo
  não registrado produzem o estado **não medido** na consolidação, com o
  motivo nomeado. Nunca preencher ausência com zero, média inventada ou
  estimativa sem rótulo.
- **Fechamento, não merge:** entrega conta quando a tarefa fecha com
  evidência verificável no backlog, não quando um PR mescla. Merge é
  evento de fluxo; fechamento é resultado. Os dois números aparecem
  separados e nunca são somados nem confundidos.
- **Responsável pela consolidação:** quem coordena a operação (Devi)
  consolida e publica; revisores registram os eventos dos PRs que revisam;
  Samuel decide qualquer ação que envolva custo, contratação, ferramenta
  paga ou mudança administrativa (A2). Nenhum indicador autoriza gasto
  por si só.
- **Onde registrar:** a consolidação mensal vai para
  `docs/evidencias/metricas-AAAA-MM.md`, com a tabela da seção
  "Consolidação mensal" preenchida, fontes e janela citadas. A métrica que
  piorou além do limiar vira tarefa no backlog, com dono e prazo, na mesma
  consolidação.
- **Baseline:** a primeira consolidação mensal completa fecha a linha de
  base de cada indicador (valor, janela e fonte registrados). Até lá, os
  limiares deste catálogo são provisórios e funcionam como gatilho de
  investigação, não de punição nem de comparação entre frentes. Baseline
  só muda com registro do motivo (mudança de definição, de fonte ou de
  escala da operação), nunca para esconder piora.

## Resumo do catálogo

| Indicador | Unidade | Fonte | Decisão associada |
|---|---|---|---|
| Tempo de ciclo de PR | horas (mediana e P85) | API do GitHub: abertura e merge dos PRs | tamanho de lote, despacho e gargalo de revisão |
| CI vermelho evitável | % dos PRs com CI concluído | checks do GitHub por HEAD + classificação do revisor | investir em verificação local, template ou ambiente |
| Custo por entrega | R$ por tarefa concluída com evidência | registro de custos aprovados (A2) + diários do backlog | manter, trocar ou cancelar ferramenta/serviço pago |
| Capacidade e WIP | frentes ocupadas / planejadas; PRs abertos por revisor | estado das frentes + PRs abertos na API do GitHub | abrir/fechar frente, escalar revisores, pausar despacho |
| Vazão de fechamento | tarefas concluídas com evidência por dia ativo | diários do backlog (`backlog/AAAA-MM-DD.yaml`) | ritmo real da operação e previsão de conclusão |

## 1. Tempo de ciclo de PR

- **Definição:** tempo decorrido entre a abertura do PR e o merge, para PRs
  mesclados na janela. Reportar mediana e P85; média sozinha é proibida
  porque poucos PRs muito longos a distorcem.
- **Fórmula:** para cada PR mesclado na janela,
  `ciclo_horas = (merged_at − created_at) em horas`; o indicador é a
  mediana e o percentil 85 da lista. Numerador e denominador não se
  aplicam (é distribuição, não razão); o tamanho da amostra (nº de PRs)
  acompanha sempre o valor.
- **Fonte:** API do GitHub do repositório (`created_at` e `merged_at` de
  cada PR). PR fechado sem merge não entra; PR de dependência automática
  (Dependabot) entra em linha separada, porque o ciclo dele mede outra
  fila.
- **Janela:** 28 dias móveis pela data do merge.
- **Responsável:** coordenação consolida; revisor registra no comentário
  de veredito qualquer espera externa que explique um ciclo fora da curva.
- **Baseline:** primeira consolidação mensal completa; até lá, sem meta
  numérica, apenas observação da distribuição.
- **Limiar de ação:** P85 acima do dobro da mediana na mesma janela, ou
  mediana subindo por duas consolidações seguidas.
- **Decisão operacional:** investigar onde o tempo espera (fila de
  revisão, CI, sincronização com a `main`, tamanho do pacote) e agir na
  causa dominante: reduzir lote, escalar revisores ou despachar tarefa
  inteira menor. Não agir sobre o número sem identificar a espera.

## 2. CI vermelho evitável

- **Definição:** parcela dos PRs cujo CI ficou vermelho por causa que uma
  verificação local ou o pacote completo teriam pego antes do push:
  lint/formatação, teste que já falhava localmente, ROADMAP desatualizado,
  link ou índice quebrado, arquivo gerado fora de sincronia. Não é
  evitável: falha de infraestrutura/runner, serviço externo fora do ar,
  flaky comprovado com evidência, ou quebra causada por mudança que entrou
  na `main` depois da abertura do PR.
- **Fórmula:** `evitável_% = 100 × PRs com ao menos um CI vermelho
  evitável / PRs com CI concluído na janela`. Um PR conta uma vez no
  numerador, mesmo com várias rodadas vermelhas; rodadas por PR são
  detalhe de diagnóstico, não o indicador.
- **Fonte:** check runs do GitHub por HEAD de cada PR, mais a
  classificação evitável/não evitável registrada pelo revisor no
  comentário de correção ou veredito. Sem classificação registrada, o PR
  entra como **não classificado** e aparece em linha própria; nunca é
  presumido evitável nem inevitável.
- **Janela:** 28 dias móveis pela data de abertura do PR.
- **Responsável:** revisor classifica no ato da correção; coordenação
  consolida e cobra classificação faltante.
- **Baseline:** primeira consolidação mensal completa, incluindo a taxa de
  não classificados como parte da baseline.
- **Limiar de ação:** evitável acima de 20% dos PRs com CI concluído, ou
  não classificados acima de 10%, em uma consolidação.
- **Decisão operacional:** a causa evitável dominante vira tarefa de
  ambiente (verificação local, template, validador, instrução de pacote),
  com dono e prazo. A atribuição de qualidade ao agente produtor é da
  VTX-254; aqui decide-se investimento no ambiente, não bronca em agente.

## 3. Custo por entrega

- **Definição:** custo direto pago da operação no período dividido pelas
  entregas fechadas no mesmo período. Entra apenas custo real aprovado e
  registrado (ferramenta, serviço, infraestrutura); tempo do Samuel e dos
  agentes não é convertido em dinheiro sem decisão dele.
- **Fórmula:** `custo_por_entrega = custo_direto_aprovado_no_período /
  tarefas_concluídas_com_evidência_no_período`. Numerador em R$ com fonte
  por item; denominador é a contagem de fechamentos da vazão (indicador
  5), nunca o número de merges.
- **Fonte:** registro de custos aprovados via decisão A2 (pedido, resposta
  e evidência no backlog) para o numerador; diários do backlog para o
  denominador. Custo sem registro A2 não entra nem como estimativa.
- **Janela:** mês calendário, alinhada à consolidação mensal.
- **Responsável:** coordenação consolida a partir dos registros; Samuel
  aprova qualquer custo novo, troca ou cancelamento (A2).
- **Baseline:** enquanto não houver custo direto aprovado registrado, o
  indicador fica **não medido — sem custo direto registrado**, e essa é a
  baseline honesta. O primeiro mês com custo registrado fecha a baseline
  numérica.
- **Limiar de ação:** custo por entrega subindo por duas consolidações
  seguidas sem aumento correspondente da vazão de fechamento, ou qualquer
  custo recorrente sem uso registrado no mês.
- **Decisão operacional:** manter, trocar, reduzir ou cancelar a
  ferramenta/serviço, sempre com decisão A2 do Samuel e comparação com a
  alternativa gratuita quando existir. O indicador nunca autoriza gasto
  novo sozinho.

## 4. Capacidade e WIP

- **Definição:** quanta capacidade produtora e revisora está realmente em
  uso, e quanto trabalho em andamento (WIP) espera em cada fila. Mede
  ocupação e fila, não esforço individual.
- **Fórmula:** `ocupação = frentes_produtoras_ocupadas /
  frentes_produtoras_planejadas` no instante da consolidação semanal; e
  `WIP_por_revisor = PRs_abertos_aguardando_revisão / revisores_ativos`.
  Frente ocupada é a que tem tarefa despachada, PR com CI rodando, PR
  aguardando revisor ou correção em curso; frente ociosa sem fallback
  elegível é registrada com o motivo (dependência, A2, falta de área
  disjunta), nunca escondida na média.
- **Fonte:** arquivo de estado das frentes da operação e PRs abertos na
  API do GitHub, conferidos no mesmo instante.
- **Janela:** fotografia semanal, consolidada na revisão mensal como
  série das fotografias do mês.
- **Responsável:** coordenação mantém o estado das frentes e consolida.
- **Baseline:** primeira fotografia semanal registrada após a adoção
  deste catálogo, com frentes planejadas e revisores ativos nomeados.
- **Limiar de ação:** ocupação abaixo de 100% com tarefa executável
  elegível disponível (frente ociosa sem motivo), ou WIP por revisor
  acima de 3 PRs aguardando.
- **Decisão operacional:** redespachar frente ociosa para área disjunta,
  abrir conversa produtora adicional, escalar revisores na mesma
  proporção dos produtores, ou pausar novo despacho até a fila de revisão
  drenar. Capacidade sem revisão proporcional só acumula PR aberto.

## 5. Vazão de fechamento

- **Definição:** quantas tarefas fecham de verdade, com evidência
  verificável, por dia ativo. É o indicador principal de ritmo da
  operação; merges por hora são detalhe de fluxo e não substituem este
  número.
- **Fórmula:** `vazão = tarefas_concluídas_com_evidência_na_janela /
  dias_ativos_na_janela`. Cada tarefa conta uma única vez, na primeira
  data em que aparece como concluída no diário; dia ativo é o diário com
  ao menos uma tarefa em andamento ou concluída (mesma definição da
  previsão do ROADMAP). Tarefa parcial, incremento mesclado sem
  fechamento e fechamento formal de tarefa já entregue aparecem em linhas
  separadas de diagnóstico, sem inflar o numerador.
- **Fonte:** diários do backlog (`backlog/AAAA-MM-DD.yaml`) cruzados com o
  status efetivo do mestre (`backlog/projeto.yaml`).
- **Janela:** 28 dias móveis; a consolidação mensal reporta também o mês
  calendário para comparação com custo por entrega.
- **Responsável:** coordenação consolida; quem fecha a tarefa registra a
  evidência no diário no ato do fechamento.
- **Baseline:** primeira consolidação mensal completa. Âncora de leitura
  já conhecida: em 15/12/2026 o diário registrou 10 tarefas concluídas
  enquanto o dia teve dezenas de merges — ordens de grandeza distintas,
  que é exatamente por que merge não mede vazão.
- **Limiar de ação:** vazão caindo por duas consolidações seguidas com
  ocupação de frentes em 100% (gargalo fora da produção), ou vazão zero
  em janela com merges acontecendo (fragmentação sem fechamento).
- **Decisão operacional:** atacar o gargalo nomeado — escalar revisão,
  despachar tarefa inteira em vez de incrementos, destravar dependência
  ou pedir decisão A2 pendente com contexto. Nunca responder à queda
  fragmentando entregas para gerar merge.

## Consolidação mensal

Modelo da tabela publicada em `docs/evidencias/metricas-AAAA-MM.md`:

| Indicador | Valor | Janela | Fonte | Baseline | Limiar | Decisão tomada |
|---|---|---|---|---|---|---|
| Tempo de ciclo de PR (mediana/P85) | | | API do GitHub | | P85 > 2× mediana | |
| CI vermelho evitável (%) | | | checks + classificação do revisor | | > 20% | |
| Custo por entrega (R$) | | | registro A2 + diários | | 2 altas seguidas | |
| Capacidade e WIP | | | estado das frentes + PRs abertos | | WIP/revisor > 3 | |
| Vazão de fechamento | | | diários do backlog | | 2 quedas seguidas | |

Regras da consolidação:

- Valor ausente entra como **não medido**, com o motivo na célula da
  fonte; célula vazia sem explicação invalida a consolidação.
- Indicador além do limiar gera tarefa no backlog com dono, prazo e
  critério de aceite, citada na coluna de decisão; "observar mais um mês"
  só vale com motivo registrado e vale uma única vez seguida.
- Mudança de definição, fonte ou limiar é registrada na consolidação do
  mês em que ocorre e vale prospectivamente; meses anteriores não são
  recalculados em silêncio.
- A revisão mensal pergunta, para cada indicador: que decisão este número
  mudou? Indicador que não mudou decisão nenhuma em três consolidações
  seguidas sai do catálogo ou é redefinido, com registro do motivo.
