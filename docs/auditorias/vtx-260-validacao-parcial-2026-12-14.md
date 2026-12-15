# VTX-260 — validação técnica parcial do repositório

- **Data:** 2026-12-14
- **Repositório/branch:** `SamAlencar/vtx-core` / `main`
- **Commit-base examinado:** `b8bfca635ea66a4ad4719b62fb1bfb7069380ea7`
- **Referência anterior registrada:** merge `4249dadb7a254bb464e652377024c32fed4571e0` (PR #239/#240)
- **Natureza:** validação parcial, somente leitura; não é auditoria integral, pentest, certificação ou teste operacional completo.

## 1. Escopo executado nesta rodada

Foi feita uma verificação pontual, de baixo custo, baseada na API do GitHub e em leitura dos arquivos versionados. O intervalo entre a referência anterior e a HEAD examinada contém 139 commits. O diff agregado foi consultado, mas **não houve inspeção individual de 100% dos arquivos alterados**; por isso, o requisito de cobertura integral do procedimento permanece pendente.

Arquivos/configurações lidos diretamente nesta rodada:

- `.github/workflows/testes.yml` — workflow de CI atualmente único em `.github/workflows/`;
- `.github/rulesets/protecao-main.json` — declaração versionada do ruleset;
- `.github/hooks/bloquear_segredo.py` — hook fail-closed para payload inválido, segredos e comandos destrutivos;
- `.github/prompts/auditar-repositorio.prompt.md` e `knowledge/processos/auditoria-periodica.md` — instruções e procedimento normativo;
- `SECURITY.md`, `.pre-commit-config.yaml`, `pyproject.toml` e `backlog/SCHEMA.md`.

Também foram consultados a árvore recursiva do repositório (1.071 entradas, sem truncamento), o backlog mestre/diário, a API de rulesets e a execução mais recente de CI da HEAD-base.

## 2. Evidências verificadas

| Verificação | Evidência | Resultado/limite |
|---|---|---|
| Integridade da árvore consultada | API GitHub: árvore recursiva de `main`, 1.071 entradas, `truncated=false` | Inventário estrutural obtido; não equivale à leitura individual de todos os arquivos. |
| Superfície de CI | Apenas `.github/workflows/testes.yml` aparece na árvore atual de `.github/workflows/` | Workflow localizado e lido integralmente. |
| CI da HEAD-base | Run [49401933793](https://github.com/SamAlencar/vtx-core/actions/runs/49401933793), evento `push`, HEAD `b8bfca635ea66a4ad4719b62fb1bfb7069380ea7` | **18/18 jobs concluídos com sucesso**, incluindo `unittest`, `lint-python`, `lint-markdown`, seis jobs `npm audit`, `qualidade` e `ci-required`. Evidência de CI automatizada, não de testes operacionais manuais. |
| Conteúdo do job qualidade | Workflow executa validadores de backlog/catálogo/INDEX/roteamento/memória, paridade do ROADMAP, links, Gitleaks no histórico completo e validação do hook pre-commit | A execução do job `qualidade` passou no run acima. O hook pre-commit declara explicitamente limite de dependências transitivas não lockadas. |
| Ruleset efetivo da main | API `GET /repos/SamAlencar/vtx-core/rulesets/29515867` | Ruleset “Proteção da main” com `enforcement=active`, condição `refs/heads/main`, bloqueio de exclusão/non-fast-forward, PR obrigatório e checks `unittest`, `lint-python`, `qualidade`, `ci-required`. `current_user_can_bypass=never`. |
| Política de reporte | `SECURITY.md` | Reporte privado do GitHub é preferido quando habilitado; documento não anuncia canal alternativo não verificado nem SLA. |
| Hook local | `.github/hooks/bloquear_segredo.py` | Código lido: payload ausente/ambíguo/inválido resulta em `deny`; padrões cobrem caminhos comuns de segredos e operações Git destrutivas. Não foi executado teste manual adicional nesta rodada. |

## 3. Achado confirmado

### A-12 — Divergência entre ruleset versionado e ruleset efetivo

- **Severidade:** Médio (P2).
- **Estado:** confirmado por comparação de fontes.
- **Evidência versionada:** `.github/rulesets/protecao-main.json` declara `allowed_merge_methods: ["squash"]` e `strict_required_status_checks_policy: false`.
- **Evidência efetiva:** API do ruleset ativo `29515867` retorna `allowed_merge_methods: ["merge", "squash", "rebase"]` e `strict_required_status_checks_policy: true`.
- **Impacto:** o arquivo versionado não reproduz fielmente a configuração administrativa efetiva; revisões futuras podem interpretar incorretamente os métodos permitidos e a exigência de atualização da branch.
- **Disposição:** existe item correlato VTX-250 (“Proteção de branch e portões do GitHub verificados”), cuja área/responsabilidade é Integração Cursor/F9. Esta frente de Qualidade não alterou o arquivo nem a configuração e não assumiu a tarefa de outra área. Encaminhar A-12 ao produtor responsável por VTX-250 para reconciliar a fonte declarativa com a configuração efetiva, preservando a decisão A2 já registrada.
- **Critério de aceite sugerido:** declaração versionada e ruleset efetivo coerentes, com evidência de leitura posterior pela API; qualquer mudança administrativa segue o fluxo A2 aplicável.

## 4. Verificações não realizadas / limites explícitos

- Não foi feita inspeção individual de todos os 139 commits ou de 100% dos arquivos alterados desde a referência anterior.
- A API de proteção clássica de branch retornou HTTP 403 (“Resource not accessible by integration”); portanto, essa superfície não foi confirmada por esse endpoint. O ruleset efetivo foi consultado separadamente e está ativo.
- Não foram executados localmente comandos de bootstrap, testes, lint, restauração de backup ou testes de editores/runtimes; não foram instaladas dependências nem baixadas ferramentas.
- Não foram testadas integrações externas, contas, credenciais, dados pessoais, sistemas de clientes, permissões de terceiros ou ambientes de produção.
- Não houve teste controlado de push direto, restauração real, revisão de documentos fora da amostra ou medição de tendência/duração de múltiplos ciclos de CI.
- A revisão independente deste relatório ainda está pendente.

## 5. Sincronização do ROADMAP

Após a mudança administrativa de status da VTX-302 para `aguardando`, o job `qualidade` apontou diferença legítima no ROADMAP. O arquivo foi regenerado por `uv run --locked python scripts/gerar_roadmap.py` em workflow temporário restrito à branch do PR; o commit resultante `82a6021ace3780d96793b090bb70e258680b353a` atualizou somente `knowledge/ROADMAP.md` e removeu o workflow temporário no mesmo commit. A árvore final do PR não mantém workflow temporário.

## 6. Estado da VTX-260

**Parcial nomeado:** a configuração central de CI, o ruleset efetivo consultável, a declaração versionada, o hook fail-closed e a política de reporte foram inspecionados; a execução automatizada mais recente na HEAD-base passou 18/18 jobs. Foi identificado o achado A-12 e vinculado à VTX-250 existente.

**Não declarar auditoria integral nem concluir VTX-260.** Permanecem pendentes a inspeção de 100% das alterações e configurações críticas, amostragem representativa das demais áreas, testes operacionais da seção 6 do procedimento, verificação das integrações/backup/restauração, análise de instabilidade do CI em janela comparável, disposição/revisão independente de todos os achados e validação técnica ampla prevista no aceite.

Nenhuma configuração, permissão, visibilidade, credencial, branch protection, publicação, integração ou dado foi alterado. Nenhuma despesa foi incorrida. Nenhuma decisão A2 foi tomada ou presumida.


## 7. Amostra de duração e estabilidade do CI (incremento em 14/12/2026)

A pendência de duração/instabilidade recebeu uma primeira medição reproduzível por leitura dos logs dos jobs, sem executar código localmente. Foram selecionadas oito execuções do workflow `testes`, evento `push`, todas concluídas em 14/12/2026. Em cada execução, os 18 jobs terminaram com sucesso (18/18); não houve falha, cancelamento ou job ignorado na amostra.

| Run | HEAD (prefixo) | Jobs | unittest (s) | qualidade (s) | ci-required (s) |
|---|---|---:|---:|---:|---:|
| [49416653500](https://github.com/SamAlencar/vtx-core/actions/runs/49416653500) | `a68c417` | 18/18 | 53,180 | 31,660 | 0,268 |
| [49418063704](https://github.com/SamAlencar/vtx-core/actions/runs/49418063704) | `99e7531` | 18/18 | 51,175 | 36,962 | 0,314 |
| [49421685196](https://github.com/SamAlencar/vtx-core/actions/runs/49421685196) | `e608cd5` | 18/18 | 57,388 | 44,178 | 0,383 |
| [49422708054](https://github.com/SamAlencar/vtx-core/actions/runs/49422708054) | `8d6711f` | 18/18 | 74,511 | 46,723 | 0,279 |
| [49423714689](https://github.com/SamAlencar/vtx-core/actions/runs/49423714689) | `c8ca6c5` | 18/18 | 68,552 | 42,235 | 0,305 |
| [49406200240](https://github.com/SamAlencar/vtx-core/actions/runs/49406200240) | `b371d67` | 18/18 | 67,396 | 33,290 | 0,228 |
| [49408337002](https://github.com/SamAlencar/vtx-core/actions/runs/49408337002) | `2afc73f` | 18/18 | 54,532 | 34,494 | 1,569 |
| [49424359504](https://github.com/SamAlencar/vtx-core/actions/runs/49424359504) | `5811c89` | 18/18 | 56,300 | 39,863 | 0,247 |

**Resumo da amostra (segundos):**

| Job | Mínimo | Mediana | Máximo |
|---|---:|---:|---:|
| `unittest` | 51,175 | 56,844 | 74,511 |
| `qualidade` | 31,660 | 38,413 | 46,723 |
| `ci-required` | 0,228 | 0,292 | 1,569 |

**Método e limites:** duração calculada pela diferença entre o primeiro e o último timestamp presentes no log de cada job. É uma aproximação observável do tempo no runner, não o campo oficial de duração da API; inclui inicialização/finalização que apareçam nos logs e não mede espera em fila. A amostra cobre oito execuções push concentradas em uma única data e janela inferior a duas horas; não demonstra tendência mensal, comportamento de PR, causas de flutuação, nem estabilidade longitudinal. Não foram inferidos resultados de outros jobs a partir dessas três métricas: a conclusão 18/18 foi verificada separadamente para cada run pela API de jobs.

**Correção de síntese anterior:** os valores de mínimo/mediana/máximo agora foram recalculados diretamente dos timestamps acima; esta tabela substitui qualquer resumo numérico aproximado comunicado antes desta consolidação.

## 8. Validações desta alteração documental

Nenhum teste, lint ou gerador foi executado localmente. A alteração será submetida ao workflow obrigatório do PR, que executa `unittest` com medição de cobertura, `ruff`/mypy, markdownlint, validadores de backlog e a verificação de paridade do ROADMAP por `scripts/gerar_roadmap.py`. O resultado do CI será reportado somente para a HEAD exata do PR. Como o status VTX-260 permanece `em andamento`, a atualização do diário não altera o conjunto de tarefas pendentes nem deve alterar o conteúdo gerado do ROADMAP.
