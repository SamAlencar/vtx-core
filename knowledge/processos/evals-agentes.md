# Evals da operação de agentes

> VTX-254 · Fase F8 · Qualidade. Método de avaliação da qualidade da operação
> de agentes da VTX: casos reproduzíveis a partir de PRs reais, critérios de
> veredito, retrabalho atribuível, handoff incompleto, reabertura e tempo por
> tarefa. Medir a operação, não só o modelo. O catálogo de indicadores
> operacionais da empresa (tempo de ciclo, custo por entrega, capacidade) é a
> VTX-288 e não é redefinido aqui; os evals de ambiente/golden paths são a
> VTX-275. Este documento é a fonte do método e do dataset de casos.

## 1. Unidade de avaliação e dataset

- **Caso:** um PR mesclado no `vtx-core`, ligado à tarefa VTX do título.
  PR fechado sem merge não entra no dataset de casos; ele é registrado como
  retrabalho da tarefa no diário quando a mesma tarefa reabre em outro PR.
- **Registro por PR:** [`evals-agentes-registro.yaml`](evals-agentes-registro.yaml),
  um caso por PR, versionado junto deste método. Quem mescla (ou o revisor no
  veredito) acrescenta o caso do PR na mesma rotina de fechamento; padrão
  repetido vira tarefa de ambiente, não bronca em agente.
- **Resumo reproduzível:** `python scripts/evals_agentes.py` valida o registro
  (fail-closed: caso inválido, duplicado ou inconsistente recusa o cálculo) e
  imprime a linha de base. Nenhum número deste documento é calculado à mão:
  todos saem desse comando sobre o registro versionado.
- **Fonte primária:** API do GitHub (PR, comentários de veredito, reviews e
  check runs da HEAD mesclada), coletada pelo helper da operação. O registro
  guarda os valores coletados e a definição da janela, para o resumo continuar
  reproduzível mesmo quando a API já mostra outro estado.

## 2. Campos do caso

| Campo | Significado | Fonte |
|---|---|---|
| `pr`, `tarefa`, `titulo` | Identificação do caso | API do GitHub |
| `aberto_em`, `mesclado_em` | Instantes ISO 8601 com fuso (UTC) | API do GitHub |
| `commits`, `arquivos` | Tamanho do pacote entregue | API do GitHub |
| `rodadas_veredito` | Comentários de veredito + reviews; revalidação após ressincronização conta como rodada extra | API do GitHub |
| `veredito_final` | Vocabulário da §3 | Comentário/review do revisor |
| `sincronizacoes` | Commits de merge/sincronização com a `main` e regeneração do ROADMAP | Primeira linha da mensagem de commit |
| `commits_correcao` | Commits de correção (`fix`, `corrig*`, `correç*`, `ajust*`) | Primeira linha da mensagem de commit |
| `ci_final` | `verdes/total` dos check runs na HEAD mesclada | API do GitHub |
| `handoff_incompleto` | Critério da §4 (`true`, `false` ou `null`) | Corpo do PR |
| `reabertura_observada` | Critério da §5 (`true`, `false` ou `null`) | Diário/backlog após a janela de seguimento |

Classificação por mensagem de commit é uma aproximação declarada: ela mede o
retrabalho **atribuível e nomeado** pelo próprio autor/revisor, não todo o
esforço. Commit de correção sem marcador na mensagem não é contado; por isso a
convenção de nomear correção e sincronização na mensagem faz parte do método.

## 3. Critérios de veredito

Vocabulário fechado do campo `veredito_final`:

- `aprovado` — aceite inteiro evidenciado na HEAD final exata, CI verde.
- `aprovado_parcial` — merge aprovado com parcial nomeado e pendência registrada;
  a tarefa continua parcial, nunca é contada como concluída.
- `reprovado` — veredito contrário ao merge na HEAD avaliada.
- `parecer_sem_veredito_explicito` — há parecer técnico registrado, mas sem a
  palavra de veredito; conta como lacuna de registro, não como aprovação.
- `sem_veredito_registrado` — nenhum comentário/review de revisão no PR; lacuna
  de registro a corrigir no processo, nunca inferida como aprovação.

Rodada extra (`rodadas_veredito > 1`) mede o custo de revalidação: cada
ressincronização depois de um veredito exige veredito novo na HEAD final, e é
esse custo que a métrica expõe.

## 4. Handoff incompleto

O corpo do PR é o handoff do produtor para o revisor (ver
[handoff entre agentes](handoff.md)). É **incompleto** quando falta qualquer
um destes elementos nomeados:

1. tarefa e aceite endereçado;
2. evidência verificável (teste, comando, CI ou checklist);
3. pendências, limites ou parciais nomeados — ou a afirmação explícita de que
   não há pendência.

Sem corpo acessível para classificar, o campo é `null` (não observado), nunca
`false` presumido.

## 5. Reabertura

Tarefa conta como **reaberta** quando, depois de registrada como concluída,
volta a `em andamento`/`a fazer` no diário ou gera novo PR de correção da mesma
tarefa por defeito do aceite já dado como fechado. Fechamento formal pós-merge
e parcial nomeado que continua não são reabertura.

A observação exige **janela de seguimento de 7 dias** após o merge: antes de a
janela fechar, `reabertura_observada` é `null`. Só casos com janela fechada
entram no denominador da taxa.

## 6. Métricas: fórmula, unidade, janela e ausências

| Métrica | Fórmula | Unidade | Ausências |
|---|---|---|---|
| Tempo abertura→merge | `mesclado_em - aberto_em`, mediana e mín–máx | horas | Caso sem os dois instantes é recusado pelo validador |
| Tempo por tarefa | Despacho→merge, quando o despacho estiver registrado no estado das frentes | horas | Sem registro de despacho, não é estimado: a abertura do PR é só um piso declarado, porque o pacote costuma nascer pronto |
| Retrabalho atribuível | `(sincronizacoes + commits_correcao) / casos` | commits/PR | Sincronização e correção são contadas separadas para distinguir custo de fila (main avançando) de custo de qualidade |
| Rodada extra de veredito | PRs com `rodadas_veredito > 1` / casos | % | Revalidação conta; parecer sem veredito não vira aprovação |
| Handoff incompleto | Casos `true` / casos observados | % | `null` sai do denominador |
| Reabertura | Casos `true` / casos com janela de 7 dias fechada | % | Janela aberta é `null` e sai do denominador; taxa sem denominador é "não observável", nunca 0% |
| CI final verde | PRs com `ci_final` integralmente verde / casos | contagem | Mede a HEAD mesclada; CI vermelho corrigido no caminho aparece no retrabalho, não aqui |

**Janela da linha de base:** os 20 PRs mesclados mais recentes até a `main`
`55ce5fe` (merge do PR #481), coletados em 2026-12-15. Janelas seguintes
acrescentam casos ao registro sem reescrever os anteriores; comparação válida
exige a mesma definição de caso e de classificação.

## 7. Primeira linha de base (2026-12-15)

Saída de `python scripts/evals_agentes.py` sobre o registro versionado;
evidência completa em
[`docs/evidencias/vtx-254-evals-agentes-2026-12-15.md`](../../docs/evidencias/vtx-254-evals-agentes-2026-12-15.md):

| Métrica | Linha de base |
|---|---|
| Casos (PRs mesclados) | 20 |
| Tempo abertura→merge (mediana; mín–máx) | 0,23 h; 0,04-0,35 h |
| Commits por PR (mediana; total) | 8,5; 161 |
| Retrabalho atribuível por PR (sincronizações + correções) | 3,70 commits/PR (35 sincronizações, 39 correções) |
| PRs com rodada extra de veredito | 6/20 (30,0%) |
| Veredito final | 13 aprovados, 4 aprovados parciais, 3 sem veredito explícito |
| CI final verde na HEAD mesclada | 20/20 |
| Handoff incompleto | 2/20 (10,0%) |
| Reabertura observada | 0/0 (não observável) |

Leitura honesta da base, sem inventar resultado:

- O tempo abertura→merge é curto porque o PR abre com o pacote pronto; ele
  **não** mede o tempo por tarefa desde o despacho, que segue sem fonte
  registrada caso a caso. Fechar essa lacuna é registrar o instante do
  despacho no estado das frentes e citá-lo no caso.
- O retrabalho atribuível é dominado por sincronização com a `main` avançando
  em paralelo (35) e correções nomeadas (39): é o custo mensurável da operação
  paralela, e a alavanca é reduzir rodadas extras de veredito (30,0%) com
  merge sequencial mais rápido ou sincronização única antes do veredito.
- Três casos têm parecer sem veredito explícito e dois têm handoff incompleto
  pelo critério da §4: lacunas de registro do próprio processo, corrigíveis
  por convenção, sem custo.
- Reabertura ainda não é observável nesta janela; a primeira taxa só existe
  quando os casos completarem 7 dias de seguimento.

## 8. Rotina de atualização

1. Ao mesclar, acrescentar o caso ao registro com os campos da §2.
2. Rodar `python scripts/evals_agentes.py` e conferir que o resumo muda só
   pelo caso novo.
3. Após 7 dias do merge, fechar `reabertura_observada` do caso.
4. Padrão repetido (mesma causa de correção, handoff ou rodada extra) vira
   tarefa de ambiente no backlog, citando os casos que o evidenciam.
