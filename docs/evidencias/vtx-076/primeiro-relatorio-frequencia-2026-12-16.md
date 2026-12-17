# Primeiro relatório de frequência de acesso (VTX-076)

> Gerado em 2026-12-16 por `scripts/arsenal/medir_uso.py` sobre
> `registro/frequencia-acesso/2026-12.jsonl` (universo: arquivos rastreados
> em `knowledge/`, `agents/`, `.github/prompts/` e `scripts/` na `main`
> `b0093f7d6ce9e4fc050f9882f20bdbd552969425`). Cobertura **parcial e
> declarada**: 4 registros retrospectivos com fonte versionada (PRs #335,
> #602 e #603) e 2 declarados desta entrega (produtor e revisor do
> PR #605). Nenhum acesso foi reconstruído sem evidência; a coleta oficial
> segue até **2027-01-13** e este relatório não fecha a VTX-076. A tela de
> métricas da plataforma de acompanhamento já foi mesclada no
> `SamAlencar/vtx-acompanhamento` PR #10 (merge `beeaec43`), com fixture
> sintética alinhada a este esquema; dado real só atrás do Access da
> VTX-096.

Leitura honesta do primeiro recorte: entre os registrados, o SOP
`knowledge/processos/fluxo-entre-agentes.md` e seu teste de contrato são os
mais acessados (4 registros cada), seguidos do diário do dia, do inventário
do arsenal, de `medir_uso.py` e de seu teste (3 cada). A taxa de
reaproveitamento geral é 0,684 e a utilidade declarada é 38/38 `util` —
viés óbvio de amostra inicial retrospectiva e autodeclarada. A lacuna
recorrente é o contrato entre fatias sem dono (2 ocorrências: piloto
VTX-051 e retrospectiva VTX-052), já tratada no SOP pelo PR #603 — é o
exemplo de como a lacuna registrada vira ajuste de base. Os arquivos do
universo sem acesso registrado são a maioria porque a coleta começou
agora; isso mede cobertura da declaração, não desuso.

---

## Relatório gerado pelo agregador

- Registros válidos: **6** (inválidos excluídos: 0)
- Período registrado: ['2026-12-14', '2026-12-16']
- Tarefas distintas: 3 · origens: {'declarado': 2, 'retrospectivo': 4}
- Taxa de reaproveitamento geral: 0.684
- Viés de declaração: Frequência declarada pelo agente ao fim da execução; execução sem registro não aparece e arquivo sem registro não prova desuso. Retrospectivos só entram com fonte versionada citada.

## Arquivos mais acessados (entre os registrados)

| Arquivo | Registros | Reaproveitado | Só consultado |
|---|---:|---:|---:|
| `knowledge/processos/fluxo-entre-agentes.md` | 4 | 2 | 2 |
| `tests/test_fluxo_entre_agentes.py` | 4 | 3 | 1 |
| `backlog/2026-12-16.yaml` | 3 | 3 | 0 |
| `scripts/arsenal/INVENTARIO.md` | 3 | 3 | 0 |
| `scripts/arsenal/medir_uso.py` | 3 | 3 | 0 |
| `tests/test_medicao_arsenal.py` | 3 | 3 | 0 |
| `.github/prompts/revisar-pr.prompt.md` | 2 | 1 | 1 |
| `.github/prompts/executar-tarefa.prompt.md` | 1 | 1 | 0 |
| `.gitleaksignore` | 1 | 0 | 1 |
| `agents/orquestrador.md` | 1 | 0 | 1 |
| `agents/revisor.md` | 1 | 1 | 0 |
| `backlog/2026-12-14.yaml` | 1 | 1 | 0 |
| `backlog/projeto.yaml` | 1 | 0 | 1 |
| `docs/evidencias/vtx-051-piloto-antecipado-2026-12-16.md` | 1 | 1 | 0 |
| `docs/evidencias/vtx-076/primeiro-relatorio-frequencia-2026-12-16.md` | 1 | 1 | 0 |
| `knowledge/ROADMAP.md` | 1 | 0 | 1 |
| `knowledge/templates/retrospectiva.md` | 1 | 1 | 0 |
| `projects/plataforma-projetos/docs/retrospectivas/2026-12-16-piloto-vtx051.md` | 1 | 0 | 1 |
| `registro/frequencia-acesso/2026-12.jsonl` | 1 | 1 | 0 |
| `registro/frequencia-acesso/README.md` | 1 | 0 | 1 |

## Por tipo e por papel

- Por tipo de arquivo: {'backlog': 5, 'codigo': 7, 'knowledge': 8, 'outro': 7, 'prompt': 5, 'script': 5, 'template': 1}
- Registros por papel: {'produtor': 4, 'revisor': 2}
- Por projeto (frequência/utilidade): {'plataforma-projetos': {'registros': 1, 'arquivos': 2, 'reaproveitado': 2, 'consultado': 0, 'util': 2, 'neutro': 0, 'nao_util': 0, 'taxa_utilidade': 1.0}, 'vtx-core': {'registros': 5, 'arquivos': 36, 'reaproveitado': 24, 'consultado': 12, 'util': 36, 'neutro': 0, 'nao_util': 0, 'taxa_utilidade': 1.0}}
- Sucesso do fluxo por projeto: {'plataforma-projetos': {'desfecho_tarefa': {'parcial': 1}, 'ci': {'verde': 1}, 'retrabalho_revisao_ciclos': 0, 'retrabalho_registros_observados': 0}, 'vtx-core': {'desfecho_tarefa': {'fechada': 2, 'parcial': 3}, 'ci': {'desconhecido': 1, 'verde': 4}, 'retrabalho_revisao_ciclos': 3, 'retrabalho_registros_observados': 3}}

## Lacunas recorrentes

- incompleto: contrato entre fatias com dono antes do despacho — 2 ocorrência(s)
- nao_encontrado: log de execução versionado das rotinas do arsenal — 1 ocorrência(s)
- nao_encontrado: persistência e transação entre elos do piloto — 1 ocorrência(s)
- nao_encontrado: registros declarados de acesso por execução anteriores a 2026-12-16 — 1 ocorrência(s)
- incompleto: obrigação de registro de acesso nos prompts de despacho e revisão — 1 ocorrência(s)
- incompleto: tela de métricas mesclada citada no registro e no diário — 1 ocorrência(s)

## Sem acesso registrado no universo declarado

204 de 215 arquivos do universo. Sem acesso registrado no período, dentro do universo declarado; candidato a revisão de descoberta/prompt, não a exclusão automática.

## Como alimenta prompt e coordenação

- Lacuna recorrente (`nao_encontrado`/`desatualizado`) vira tarefa de base ou correção do documento, não memória de conversa.
- Arquivo muito consultado e pouco reaproveitado indica prompt, índice ou roteamento falhando: revisar descoberta antes de criar documento novo.
- Arquivo sem acesso registrado em janela longa é candidato a revisão de necessidade, com decisão registrada; nunca exclusão automática por esta métrica.
- Reaproveitamento baixo por tarefa/papel orienta o despacho: incluir no pacote de contexto o que o papel de fato reaproveita.
