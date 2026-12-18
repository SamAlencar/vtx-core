# VTX-285 — exemplo ponta a ponta plug and play (parcial nomeada)

Data: 2026-12-17. Base: main `d35e0071`, sincronizada pelo revisor com a main `cc2e37de` (merge do PR #620). Status: **parcial nomeada, não
concluída** — `em andamento` no mestre e no diário.

## Aceite e o que este pacote entrega

Aceite original preservado: do pedido ao merge em exemplo anotado nos dois
editores, com tempos e aprovações contadas
(`knowledge/engenharia/golden-paths.md`).

| Item do aceite | Estado | Evidência |
|---|---|---|
| Fluxo de referência pedido → merge | entregue antes | golden-paths, seção plug and play |
| Histórico de PRs com tempo de ciclo | entregue antes | PRs #144/#147/#148/#149/#150 pela API (58m47s de ciclo somado) |
| Walkthrough reproduzível idêntico nos dois editores | **entregue neste pacote** | golden-paths, "Walkthrough reproduzível nos dois editores" |
| Regras de contagem de tempos e aprovações | **entregue neste pacote** | quatro tempos separados; aprovação só por ato rastreável |
| Exemplo de contagem conferível | **entregue neste pacote** | exemplo sintético abaixo, somas em `tests/test_vtx285_exemplo_ponta_a_ponta.py` |
| Execução real no Cursor | **pendente** | dono Samuel, piloto VTX-279 |
| Execução real no VS Code | **pendente** | dono Samuel, piloto VTX-279 |
| Tempo ativo medido por editor | **pendente** | só existe com a execução real |
| Aprovações contadas por execução real | **pendente** | comentários antigos não comprovam aprovação |
| Revisão independente do aceite completo | **pendente** | depois das duas execuções |

## Exemplo sintético de contagem (não é evidência real)

Números inventados só para provar que as regras fecham aritmeticamente:
tempo de ciclo do PR = ativo + espera humana + espera de CI + revisão, e
aprovações = número de atos válidos listados (tipo permitido, quem, o_que e quando; merge não conta). O teste de contrato recalcula as
somas a partir deste bloco; se alguém trocar um número sem ajustar os
outros, o CI acusa.

```yaml
exemplo_sintetico:
  - editor: cursor-sintetico
    ativo_min: 18
    espera_humana_min: 4
    espera_ci_min: 6
    revisao_min: 3
    ciclo_pr_min: 31
    produtor: agente-produtor-sintetico
    aprovacoes_contadas: 2
    atos_de_aprovacao:
      - tipo: cartao_aprovado
        quem: samuel-sintetico
        o_que: escopo do ensaio sintetico
        quando: 2026-12-17T12:00:00Z
      - tipo: veredito_revisao
        quem: agente-revisor-sintetico
        o_que: veredito na HEAD final sintetica
        quando: 2026-12-17T12:28:00Z
  - editor: vscode-sintetico
    ativo_min: 21
    espera_humana_min: 2
    espera_ci_min: 6
    revisao_min: 5
    ciclo_pr_min: 34
    produtor: agente-produtor-sintetico
    aprovacoes_contadas: 2
    atos_de_aprovacao:
      - tipo: decisao_registrada
        quem: samuel-sintetico
        o_que: escopo do ensaio sintetico
        quando: 2026-12-17T13:00:00Z
      - tipo: veredito_revisao
        quem: agente-revisor-sintetico
        o_que: veredito na HEAD final sintetica
        quando: 2026-12-17T13:29:00Z
```

## O que falta, com dono

Samuel executa o walkthrough uma vez no Cursor e uma vez no VS Code dele
(VTX-279), registrando por ensaio: editor e versão, o que carregou e o que
não carregou, pedido, branch, PR, HEAD final, os quatro tempos, os atos de
aprovação e o resultado. Com os dois registros, um revisor independente
confere o aceite e só então a VTX-285 pode fechar. Nenhum agente deve
fabricar esse registro: sem editor real, não há evidência.

## Declaração de reuso

Reaproveitados: `knowledge/engenharia/golden-paths.md` (fluxo e tabela de
ciclo já existentes), `backlog/projeto.yaml` (aceite original),
`tests/test_golden_paths_exemplos.py` (padrão de contrato) e o registro de
frequência. Nada foi copiado de fora do repositório; nenhum segredo, dado
real/pessoal, custo, publicação ou decisão A2 neste pacote. Produtor não
mescla nem revisa o próprio PR.
