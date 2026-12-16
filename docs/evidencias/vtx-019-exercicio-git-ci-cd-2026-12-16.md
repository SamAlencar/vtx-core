# VTX-019 — exercício sintético de Git e CI/CD

Data: 2026-12-16  
Tarefa: VTX-019 — Git e CI/CD  
Escopo: contrato documental e exemplo de fluxo; nenhuma configuração administrativa foi alterada.

## Entradas conferidas na main

- .github/workflows/testes.yml: gatilhos pull_request e push em main, jobs de validação e agregador ci-required.
- knowledge/processos/fluxo-entre-agentes.md: produtor não integra o próprio PR; verificador autorizado integra após CI verde e revisão aprovada na HEAD exata.
- Consulta administrativa registrada em 15/12/2026: repo.allow_auto_merge=false, main.protected=true, ruleset 29515867; exige PR e checks, mas registra zero aprovações obrigatórias e não exige resolução de conversas.
- Árvore .github/workflows/: testes.yml, supply-chain.yml e vtx-249-verificar-painel.yml; nenhum workflow de deploy automático do núcleo foi identificado.

## Cenário de exercício

| Passo | Ação sintética | Resultado esperado |
|---|---|---|
| 1 | Criar branch curta a partir da main para uma tarefa | Mudança isolada, sem escrita em main |
| 2 | Abrir PR com aceite, testes e evidências | Evento pull_request inicia o workflow |
| 3 | Um job de validação falha | ci-required falha; PR não está pronto |
| 4 | Corrigir e enviar nova HEAD | CI executa novamente na nova HEAD |
| 5 | Todos os jobs terminam com sucesso | ci-required confirma todos os jobs dependentes |
| 6 | Revisor independente aprova a HEAD exata | Veredito válido somente para aquela HEAD |
| 7 | Verificador autorizado integra | Produtor não faz merge; auto-merge não é usado |

O cenário é ilustrativo e não representa uma execução de produção, deploy ou alteração das regras administrativas.

## Verificação automatizada

O teste tests/test_git_ci_cd_doc.py verifica:
- presença das seções e do exemplo ponta a ponta;
- correspondência dos nomes de jobs documentados com o workflow real;
- coerência com o SOP de revisão e integração;
- ausência de afirmações de CD/deploy automático não comprovadas;
- existência dos caminhos internos referenciados.

A execução efetiva do teste e da suíte completa é a do GitHub Actions no PR desta tarefa, na HEAD final exata do veredito de revisão; nenhum resultado é declarado fora dessa execução.

## Limites

- A integração atual não comprova que a proteção administrativa exige aprovação formal ou resolução de threads; a política de revisão independente é operacional.
- Não foram criados ambientes, secrets, tags, releases, runners ou serviços pagos.
- Não houve deploy, publicação, alteração de branch protection nem decisão A2.

## Reconciliação e duplicação

- O diário de 2026-10-22 já registrava a VTX-019 como `concluído` e a tarefa já estava fora do ROADMAP gerado; o mestre seguia defasado em `a fazer`. Esta entrega alinha o guia ao estado real e reconcilia o mestre para `concluído`, com uma entrada no diário de 2026-12-16, sem mudar o status efetivo nem a contagem de pendentes.
- Houve um PR duplicado da mesma tarefa (#535, frente principal). Na revisão do par, este pacote (#538, F10) foi escolhido como referência por documentar os jobs e controles reais do workflow e remover afirmações de CD não comprovadas; o #535 foi fechado sem merge, com comentário apontando para cá. Nenhum dos dois foi mesclado na decisão.
