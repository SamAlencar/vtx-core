# VTX-300 — auditoria de evidências da curadoria (lote 33)

Data: 15/12/2026  
Base de verificação: `b8f1e53db96e906cbc8927713a010bf5fdaf1164` (main após merge do PR #394)

## Escopo e método

Após o lote 32, foram selecionados os dez próximos registros de desenvolvimento com `curadoria: pendente`, respeitando a ordem do catálogo e sem completar artificialmente o lote com registros de outra classe:

1. `knowledge/engenharia/padroes-de-codigo.md`
2. `knowledge/engenharia/padroes-de-projeto-ddd.md`
3. `knowledge/engenharia/testes-e-qualidade.md`
4. `knowledge/engenharia/git-e-ci-cd.md`
5. `knowledge/tecnologia/design-de-apis.md`
6. `knowledge/tecnologia/modelagem-de-dados.md`
7. `knowledge/tecnologia/frontend-web.md`
8. `knowledge/tecnologia/mobile.md`
9. `knowledge/tecnologia/ux-ui-acessibilidade.md`
10. `knowledge/design/principios-de-ux.md`

Os dez documentos foram lidos individualmente na base indicada. A proveniência foi confrontada com os arquivos efetivamente alterados nos commits de origem: `26563d0800a9088ea50d3c538a62d23ecbb9142f` (padrões de código), `3a1b1826caa159818d432eafe006d3263e5c7ff6` (DDD), `1ba8e888a451d8cf952d289f7fb6d2fbab1d586e` (testes/qualidade e Git/CI-CD), `3d88030e520dbc191543b7f4f91f771f6f19bfb3` (design de APIs e modelagem de dados), `07dd88f2e9f19626e911102b20c02e14afc6b71e` (frontend e mobile), `cd16906c58444640766c61e2204fa31ebceab589` (UX/UI e acessibilidade) e `ec1179b688307eb57c6699165aef082a5cd7badd` (princípios de UX). Para cada commit, os nomes dos arquivos alterados foram conferidos; as referências locais declaradas no catálogo são verificadas pelo teste de contrato contra a árvore do repositório.

A auditoria separa existência e proveniência documental de execução em projetos, adoção sustentada, métricas observadas, aceite de qualidade, proprietário documental e revisão formal.

## Registros verificados individualmente

| Documento | Proveniência conferida | Evidência observada | Lacuna que impede promoção |
|---|---|---|---|
| `engenharia/padroes-de-codigo.md` | Commit `26563d0`, que adicionou VTX-017 e o documento. | Princípios de legibilidade, DRY/YAGNI, tratamento de erros, ferramentas por linguagem, critérios e roteiro de code review em dois eixos, checklist e fontes. | O texto normativo e o histórico de criação não comprovam aplicação consistente em projetos, revisão independente registrada nem avaliação periódica do padrão. |
| `engenharia/padroes-de-projeto-ddd.md` | Commit `3a1b182`, que adicionou VTX-016 e atualizou arquitetura/DDD. | Conceitos estratégicos e táticos de DDD, contextos delimitados, agregados, padrões e critérios explícitos para não aplicar DDD em soluções simples. | Exemplos e checklists não comprovam modelos de domínio aceitos em projetos reais, ADRs aplicados ou resultados de manutenção medidos. |
| `engenharia/testes-e-qualidade.md` | Commit `1ba8e88`, que adicionou VTX-018. | Pirâmide de testes, ligação entre critérios de aceite e testes, TDD, ferramentas, metas de cobertura/tempo e checklist. | Metas declaradas não são resultados: faltam baselines por projeto, relatórios de cobertura, estabilidade/flakiness e aceite documentado. |
| `engenharia/git-e-ci-cd.md` | Commit `1ba8e88`, que adicionou VTX-019. | Fluxo trunk-based, convenções de branch/merge, pipeline proposto, segurança de Actions, métricas DORA e portões de produção. | O guia não prova que todos os repositórios seguem a política, que os gates estão uniformemente configurados ou que métricas operacionais foram medidas. |
| `tecnologia/design-de-apis.md` | Commit `3d88030`, que adicionou VTX-024. | Abordagem contract-first, semântica HTTP, Problem Details, idempotência, autorização, testes e versionamento compatível. | Exemplos e contrato de referência não demonstram APIs de projeto aceitas, testes de contrato executados em produção ou compatibilidade acompanhada. |
| `tecnologia/modelagem-de-dados.md` | Commit `3d88030`, que adicionou VTX-025. | Modelagem conceitual/lógica/física, normalização, RLS, migrações, convenções e checklist de segurança/desempenho. | O exemplo SQL e o procedimento não comprovam migrações aceitas, testes RLS com identidades distintas, restauração ou desempenho medido em projetos. |
| `tecnologia/frontend-web.md` | Commit `07dd88f`, que adicionou VTX-026; alteração de referência posterior no commit `cd16906`. | Server Components, fronteira de segredos, Core Web Vitals, acessibilidade, estados de tela, formulários e checklist. | Metas e checklist não comprovam medições Lighthouse em dispositivos reais, teste manual de acessibilidade nem aceite de telas de projeto. |
| `tecnologia/mobile.md` | Commit `07dd88f`, que adicionou VTX-027. | Critérios para escolher app ou PWA, Expo, binário versus OTA, proteção de sessão, permissões, testes e portões de publicação/custo. | Não há evidência de app aceito em aparelhos reais, compatibilidade de versões, ensaio de OTA ou publicação em loja; custos permanecem condicionados a A2. |
| `tecnologia/ux-ui-acessibilidade.md` | Commit `cd16906`, que adicionou VTX-028 e atualizou referências do frontend. | Critérios WCAG 2.2 AA, semântica, foco, contraste, responsividade, leitores de tela, testes automatizados e manuais. | Checklist documental não comprova teste manual por teclado/leitor de tela, auditoria de telas reais nem correções aceitas por projeto. |
| `design/principios-de-ux.md` | Commit `ec1179b`, que registrou texto fornecido por Samuel e checklist. | Princípios de Hick, Miller, Jakob, Tesler, Postel, Pareto e Pico-Fim com perguntas de revisão. | A origem do texto está identificada, mas não há evidência rastreável de aplicação em decisões de produto, avaliação com usuários ou revisão formal datada. |

## Resultado

- Selecionados e inspecionados: **10/10**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **10/10**.
- Campos não inferidos: maturidade, proprietário, data e intervalo de revisão.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.
- Proveniência: sete commits de origem conferidos pelos arquivos alterados; os dez documentos existem na base de verificação.
- Referências locais: preservadas e verificadas pelo teste de contrato adicionado neste lote.

Nenhum documento-fonte ou metadado do catálogo foi alterado. A existência de guias, exemplos, checklists, commits ou testes de presença não equivale a certificação de qualidade, maturidade, adoção ou operação.

## Limites e governança

Sem A2 nova, alteração de decisão, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. Nenhuma conta, serviço ou sistema externo foi acessado. ROADMAP não foi editado manualmente; a validação de paridade cabe ao job oficial. VTX-300 permanece parcial porque os registros continuam sem evidência conjunta suficiente para promoção da curadoria. VTX-010 permanece parcial e fora do escopo.

Produtor não mescla.
