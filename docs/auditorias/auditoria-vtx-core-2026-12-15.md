# Auditoria periódica do vtx-core — ciclo de 2026-12-15

- Data: 2026-12-15
- Repositório: `SamAlencar/vtx-core`
- Commit-base: `cf434ab22aadb53b3a5fcd386778958a3d175fe4` (main)
- Relatório anterior: `docs/auditorias/vtx-260-testes-operacionais-2026-12-14.md` (e ciclos parciais de 2026-12-14; primeiro ciclo em `docs/auditorias/auditoria-maturidade-vtx-core-2026-12-13.md`)
- Natureza: diagnóstico somente leitura conforme `knowledge/processos/auditoria-periodica.md`; não é certificação de segurança, conformidade ou prontidão para produção. Este relatório não corrige achados: cada um termina em tarefa existente ou descarte justificado, e a correção ocorre em tarefa/PR separado.

## Objetivo, método e amostra

Verificar, na main atual, a integridade do backlog (IDs, dependências, aceite, entregáveis), a paridade documental básica e o estado do CI, revalidando os achados abertos dos ciclos anteriores. Método: leitura do backlog mestre com status efetivo (mestre + diários, mesma regra do gerador do ROADMAP), árvore completa do repositório, validadores versionados e check runs da main pela API. Limites da amostra: não houve inspeção linha a linha de todo o código, teste em editor real, restauração de backup, push remoto controlado nem exercício de integração externa — esses itens pertencem às tarefas próprias citadas nos achados e não são presumidos a partir de configuração.

## Comandos e resultados

| Verificação | Resultado na commit-base |
|---|---|
| `python scripts/validar_backlog.py` | OK — "Backlog e INDEX válidos." |
| `python scripts/verificar_links.py` | OK — links relativos, âncoras e limites da raiz |
| IDs duplicados no backlog | 0 (302 tarefas no mestre) |
| Dependências para tarefa inexistente | 0 |
| Status efetivo | 172 concluído, 46 em andamento, 33 a fazer, 18 aguardando, 33 cancelado; 97 pendentes no ROADMAP |
| CI da main (check runs de `cf434ab2`, API) | 19/19 success, incluindo `unittest`, `lint-python`, `lint-markdown`, `qualidade` e `ci-required` |
| `python scripts/validar_auditoria_periodica.py` sobre este relatório | válido (validador novo deste ciclo, fail-closed) |

## Resumo por severidade

Crítico (P0): 0. Alto (P1): 0. Médio (P2): 2. Baixo (P3): 2. Validar: 0 como severidade (um achado Baixo está em estado validar).

## Achados

| ID | Severidade | Estado | Evidência | Responsável | Critério de aceite | Disposição |
|---|---|---|---|---|---|---|
| A-013 | Médio (P2) | confirmado | 51 das 97 tarefas pendentes sem "Aceite:" nas notas do mestre em `backlog/projeto.yaml` (incluía a própria VTX-260) | orquestrador | cada tarefa pendente com aceite verificável no mestre antes do despacho | VTX-260 (reverificar a cada ciclo; dono de cada tarefa restaura o aceite) |
| A-014 | Baixo (P3) | validar | 34 entregáveis de caminho único (sem espaços nem "+") ausentes em tarefas pendentes; 0 ausentes em tarefas concluídas pelo mesmo método | orquestrador | reavaliar no próximo ciclo se algum concluído perder o entregável | descarte: entregável ausente é esperado em tarefa ainda não executada |
| A-015 | Médio (P2) | confirmado | `.github/rulesets/protecao-main.json` ainda declara `allowed_merge_methods: ["squash"]` e `strict_required_status_checks_policy: false`, divergente do ruleset efetivo registrado em 2026-12-14 (achado A-12) | orquestrador | declaração versionada e ruleset efetivo coerentes, com leitura posterior pela API | VTX-250 |
| A-016 | Baixo (P3) | confirmado | VTX-260 sem aceite no mestre e pendências de outras tarefas (editor real, restauração, integrações) registradas como se fossem dela | orquestrador | aceite restaurado no mestre e pendências nomeadas nas tarefas donas | VTX-260 (corrigido no PR deste ciclo) |

## Disposição e próximos passos

- A-013: nenhuma tarefa nova criada (proposta nova entra no backlog só após decisão de Samuel); a auditoria periódica reverifica a contagem a cada ciclo e o despacho de tarefa sem aceite deve restaurar o aceite antes de produzir. A VTX-260 saiu da lista neste ciclo.
- A-014: descarte justificado acima; contagem reproduzível na commit-base pelo campo `entregavel` de caminho único (sem espaços nem "+") ausente na árvore: 34 pendentes e 0 concluídas (campos compostos/texto livre fora do método, para não gerar falso positivo).
- A-015: segue com a VTX-250, sem alteração administrativa nesta auditoria; o ruleset efetivo não foi relido neste ciclo (o helper de API não expõe essa leitura), portanto a divergência é confirmada contra o registro de 2026-12-14, não contra leitura nova.
- A-016: corrigido no PR deste ciclo (aceite no mestre, diário e evidência); editor real é VTX-279, restauração é VTX-251, catálogo/INDEX é VTX-300 — nenhum deles bloqueia o procedimento de auditoria.
- Revisão independente: pendente por desenho — o produtor deste ciclo não aprova o próprio PR; o revisor confere evidência, severidade e disposição na HEAD exata antes do merge.
