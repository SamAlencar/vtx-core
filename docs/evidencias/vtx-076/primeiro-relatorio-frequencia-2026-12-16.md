# Primeiro relatório de frequência de acesso (VTX-076)

> Gerado em 2026-12-16 por `scripts/arsenal/medir_uso.py` sobre
> `registro/frequencia-acesso/2026-12.jsonl` (universo: arquivos rastreados
> em `knowledge/`, `agents/`, `.github/prompts/` e `scripts/` na `main`
> `0a3ad6a7193da9cb817e77cce143f7c07ee3ef2f`). Cobertura **parcial e
> declarada**: 4 registros retrospectivos com fonte versionada (PRs #335,
> #602 e #603) e 1 declarado desta execução. Nenhum acesso foi reconstruído
> sem evidência; a coleta oficial segue até **2027-01-13** e este relatório
> não fecha a VTX-076.

Leitura honesta do primeiro recorte: entre os registrados, o SOP
`knowledge/processos/fluxo-entre-agentes.md` e seu teste de contrato são os
mais acessados (3 registros cada), seguidos do diário do dia (2). A lacuna
recorrente é o contrato entre fatias sem dono (2 ocorrências: piloto
VTX-051 e retrospectiva VTX-052), já tratada no SOP pelo PR #603 — é o
exemplo de como a lacuna registrada vira ajuste de base. Os arquivos do
universo sem acesso registrado são a maioria porque a coleta começou
agora; isso mede cobertura da declaração, não desuso.

---

## Relatório gerado pelo agregador

- Registros válidos: **5** (inválidos excluídos: 0)
- Período registrado: ['2026-12-14', '2026-12-16']
- Tarefas distintas: 3 · origens: {'declarado': 1, 'retrospectivo': 4}
- Taxa de reaproveitamento geral: 0.769
- Viés de declaração: Frequência declarada pelo agente ao fim da execução; execução sem registro não aparece e arquivo sem registro não prova desuso. Retrospectivos só entram com fonte versionada citada.

## Arquivos mais acessados (entre os registrados)

| Arquivo | Registros | Reaproveitado | Só consultado |
|---|---:|---:|---:|
| `knowledge/processos/fluxo-entre-agentes.md` | 3 | 2 | 1 |
| `tests/test_fluxo_entre_agentes.py` | 3 | 3 | 0 |
| `backlog/2026-12-16.yaml` | 2 | 2 | 0 |
| `scripts/arsenal/INVENTARIO.md` | 2 | 2 | 0 |
| `scripts/arsenal/medir_uso.py` | 2 | 2 | 0 |
| `tests/test_medicao_arsenal.py` | 2 | 2 | 0 |
| `.github/prompts/executar-tarefa.prompt.md` | 1 | 1 | 0 |
| `.github/prompts/revisar-pr.prompt.md` | 1 | 1 | 0 |
| `agents/orquestrador.md` | 1 | 0 | 1 |
| `agents/revisor.md` | 1 | 1 | 0 |
| `backlog/2026-12-14.yaml` | 1 | 1 | 0 |
| `backlog/projeto.yaml` | 1 | 0 | 1 |
| `docs/evidencias/vtx-051-piloto-antecipado-2026-12-16.md` | 1 | 1 | 0 |
| `knowledge/ROADMAP.md` | 1 | 0 | 1 |
| `knowledge/templates/retrospectiva.md` | 1 | 1 | 0 |
| `projects/plataforma-projetos/docs/retrospectivas/2026-12-16-piloto-vtx051.md` | 1 | 0 | 1 |
| `scripts/registrar_uso_acesso.py` | 1 | 0 | 1 |
| `scripts/verificar_retrospectiva.py` | 1 | 1 | 0 |

## Por tipo e por papel

- Por tipo de arquivo: {'backlog': 4, 'codigo': 5, 'knowledge': 6, 'outro': 2, 'prompt': 4, 'script': 4, 'template': 1}
- Registros por papel: {'produtor': 4, 'revisor': 1}
- Por projeto (frequência/utilidade): {'plataforma-projetos': {'registros': 1, 'arquivos': 2, 'reaproveitado': 2, 'consultado': 0, 'util': 2, 'neutro': 0, 'nao_util': 0, 'taxa_utilidade': 1.0}, 'vtx-core': {'registros': 4, 'arquivos': 24, 'reaproveitado': 18, 'consultado': 6, 'util': 24, 'neutro': 0, 'nao_util': 0, 'taxa_utilidade': 1.0}}
- Sucesso do fluxo por projeto: {'plataforma-projetos': {'desfecho_tarefa': {'parcial': 1}, 'ci': {'verde': 1}, 'retrabalho_revisao_ciclos': 0, 'retrabalho_registros_observados': 0}, 'vtx-core': {'desfecho_tarefa': {'fechada': 2, 'parcial': 2}, 'ci': {'desconhecido': 1, 'verde': 3}, 'retrabalho_revisao_ciclos': 2, 'retrabalho_registros_observados': 2}}

## Lacunas recorrentes

- incompleto: contrato entre fatias com dono antes do despacho — 2 ocorrência(s)
- nao_encontrado: log de execução versionado das rotinas do arsenal — 1 ocorrência(s)
- nao_encontrado: persistência e transação entre elos do piloto — 1 ocorrência(s)
- nao_encontrado: registros declarados de acesso por execução anteriores a 2026-12-16 — 1 ocorrência(s)
- incompleto: obrigação de registro de acesso nos prompts de despacho e revisão — 1 ocorrência(s)

## Sem acesso registrado no universo declarado

204 de 215 arquivos do universo. Sem acesso registrado no período, dentro do universo declarado; candidato a revisão de descoberta/prompt, não a exclusão automática.

## Como alimenta prompt e coordenação

- Lacuna recorrente (`nao_encontrado`/`desatualizado`) vira tarefa de base ou correção do documento, não memória de conversa.
- Arquivo muito consultado e pouco reaproveitado indica prompt, índice ou roteamento falhando: revisar descoberta antes de criar documento novo.
- Arquivo sem acesso registrado em janela longa é candidato a revisão de necessidade, com decisão registrada; nunca exclusão automática por esta métrica.
- Reaproveitamento baixo por tarefa/papel orienta o despacho: incluir no pacote de contexto o que o papel de fato reaproveita.
