# Evidência VTX-254 — evals da operação de agentes (2026-12-15)

## Aceite endereçado

Aceite mestre da VTX-254 no `backlog/projeto.yaml` (main `55ce5fe`): método de
avaliação da qualidade dos agentes — casos/dataset, critérios de veredito,
retrabalho atribuível, handoff incompleto, reabertura e tempo por tarefa — com
fórmula, unidade, fonte, janela, baseline e tratamento de ausências; evals
reproduzíveis a partir de PRs reais, registro por PR e primeira linha de base
documentada. Entregável: `knowledge/processos/evals-agentes.md` + registro de
evals por PR.

## O que foi entregue

- `knowledge/processos/evals-agentes.md` — método completo (substitui o esboço
  de 7 linhas que existia), com fronteiras declaradas: indicadores da empresa
  são VTX-288 e evals de ambiente são VTX-275, nenhum dos dois redefinido aqui.
- `knowledge/processos/evals-agentes-registro.yaml` — dataset com um caso por
  PR: os 20 PRs mesclados mais recentes até a main `55ce5fe` (PRs #461–#481,
  excluídos os fechados sem merge), coletados pela API do GitHub em
  2026-12-15 (America/Sao_Paulo) com definição de janela e de coleta no
  próprio arquivo.
- `scripts/evals_agentes.py` — validador fail-closed do registro e cálculo
  reproduzível da linha de base; ausência (`null`) sai do denominador, nunca
  vira zero.
- `tests/test_evals_agentes.py` — fórmulas em casos sintéticos, tratamento de
  ausências, recusa de casos inválidos e validação do registro real.

## Primeira linha de base

Saída de `python scripts/evals_agentes.py` sobre o registro versionado,
executada pelo produtor antes do push:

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

## Limites nomeados (não escondidos)

- Tempo por tarefa desde o despacho ainda não tem fonte registrada caso a
  caso; a base mede abertura→merge como piso declarado, e o método define o
  que falta registrar. Nenhum tempo foi estimado.
- Reabertura exige janela de seguimento de 7 dias: nesta janela ela é
  "não observável" (0/0), nunca 0%.
- Sincronizações e correções são classificadas pela primeira linha da
  mensagem de commit, aproximação declarada no método: mede retrabalho
  atribuível e nomeado, não todo o esforço.
- A dependência formal VTX-183 segue `a fazer` no mestre; os evals não
  dependem do exemplo ponta a ponta porque os casos são PRs reais da
  operação, e nenhuma parte do aceite ficou bloqueada por ela.

## Verificação

- Testes novos executados localmente pelo produtor sobre o pacote preparado:
  4 testes, todos verdes (`python -m unittest tests.test_evals_agentes`).
- A suíte completa, ruff e os validadores do repositório rodam no CI do PR;
  o veredito vale para a HEAD final exata com CI verde, em revisão
  independente. Produtor não mescla o próprio PR.
- Sem custo, publicação/deploy, segredo, dado pessoal, mudança administrativa
  ou decisão A2.
