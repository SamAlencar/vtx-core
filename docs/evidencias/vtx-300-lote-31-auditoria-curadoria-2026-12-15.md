# VTX-300 — auditoria de evidências da curadoria (lote 31)

Data: 15/12/2026  
Base de verificação: `8910d24c5cc51dd381dee8b62ac40ddd407a3cd3` (main após merge do PR #390)

## Escopo e método

Após o lote 30, foram selecionados os dez primeiros registros ainda pendentes da classe `desenvolvimento`, respeitando a ordem do catálogo e ignorando registros operacionais entre eles: stack de referência, modelo de retrospectiva, modelo de história de usuário, modelo de relatórios, orquestração de LLM, verificação rápida, regras do Cursor, README do memory bank, contexto ativo e decisões leves.

Os dez documentos foram lidos individualmente na base indicada. Para cada registro, a proveniência declarada no catálogo foi confrontada com o PR de origem e seu SHA de merge. Todas as referências locais declaradas nos dez registros foram verificadas na árvore da mesma base e existem.

A auditoria separa proveniência e existência do artefato de evidência de adoção, uso sustentado, aceite de maturidade, proprietário documental e revisão formal. Testes de contrato e referências a código demonstram verificabilidade estrutural, não operação ou maturidade por si sós.

## Registros verificados individualmente

| Documento | Proveniência conferida | Evidência observada | Lacuna que impede promoção |
|---|---|---|---|
| `knowledge/tecnologia/stack-de-referencia.md` | PR #52, merge `d1e5c490f614ef0411e91b1ec6382a6cdd1d963b`. | Define critérios de escolha, stack padrão por camada, alternativas sujeitas a ADR, versões fixadas e pontos de aprovação A2. Referencia template web e testes de alinhamento. | O guia não comprova adoção e operação sustentada da stack em projetos concluídos, ADRs de desvios efetivamente aplicados ou aceite formal do padrão. O catálogo não identifica proprietário documental nem revisão datada. |
| `knowledge/templates/retrospectiva.md` | PR #60, merge `44ed0da28228e6e513bd8b3d4c42f79401c63b31`. | Modelo orienta retrospectiva após entrega, limita ajustes e aponta verificador automatizado e teste correspondente. | O modelo e o verificador não comprovam retrospectivas preenchidas após entregas reais, ações acompanhadas até conclusão ou uso recorrente. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/templates/historia-de-usuario.md` | PR #69, merge `1a3ffd2a428e6ebe5fd472b0fd12d368faf1c94c`. | Define identificadores, fonte, INVEST, critérios Gherkin, rastreabilidade e um exemplo ilustrativo ligado à documentação de projeto. | O template e o exemplo não comprovam histórias reais aprovadas, critérios exercitados no CI e aceite do responsável pelo escopo. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/templates/relatorios.md` | PR #79, merge `a477e226cdab9fe27e2217ad51c03ab2cced0bf4`. | Separa diário oficial do backlog e resumo diário/semanal; exige fonte para números e apresenta modelos e checklist. | Não foram encontradas evidências de relatórios preenchidos, métricas medidas ao longo de ciclos ou uso consistente do modelo. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/engenharia/ia/orquestracao-llm.md` | PR #94, merge `d9dd24d1200a25156773fcfbf03ca103ec435ca7`. | Documenta roteamento, retry, fallback, timeout, streaming, validação e limites; aponta harness e testes. O próprio texto distingue heurísticas de benchmark e exemplos de operação conectada a provedor. | Guia, código de referência e testes não comprovam operação sustentada com provedor, benchmark medido, observabilidade em uso ou aceite operacional. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/engenharia/verificacao-rapida.md` | PR #126, merge `ab42b920b53b4110c0d115b981a25dd7795cddb4`. | Lista comandos mínimos por área e ressalva que CI integral e revisão independente continuam obrigatórios. | A lista não comprova uso consistente por entregas, resultados registrados nem cobertura efetiva de todas as áreas. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/templates/cursor/README.md` | PR #101, merge `575bb16ff0b21e57a85bdb2826898b45107f1c3c`. | Descreve regras de Cursor, bootstrap, cópias geridas, stacks sob demanda e referências a testes de sincronização. Declara aplicação no próprio vtx-core. | A declaração de aplicação local e os testes de bootstrap não comprovam adoção, atualização e conformidade sustentadas em repositórios derivados. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/templates/memoria-projeto/README.md` | PR #191, merge `e5420b339b104e82adf86bf73032950e11d1d58f`. | Define estrutura do memory bank, leitura sob demanda, tipos de observação, limites de conteúdo e contrato de frescor/validade. | O modelo não comprova memory banks preenchidos e mantidos em projetos reais, checkpoints revisados ou validade efetivamente acompanhada. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/templates/memoria-projeto/contexto-ativo.md` | PR #191, merge `e5420b339b104e82adf86bf73032950e11d1d58f`. | Fornece campos para tarefa, objetivo, evidência da sessão, pendências, bloqueios e atualização. | O arquivo é um modelo com placeholders; não comprova checkpoints reais preenchidos, retomada de incrementos ou revisão por responsável. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/templates/memoria-projeto/decisions.md` | PR #191, merge `e5420b339b104e82adf86bf73032950e11d1d58f`. | Fornece formato para decisões leves, alternativas recusadas e ponteiros, distinguindo-as de decisões que exigem ADR. | O arquivo é um modelo com placeholders; não comprova decisões reais registradas, rastreabilidade ou aplicação consistente do limite entre decisão leve e ADR. Não há proprietário documental nem revisão datada no catálogo. |

## Resultado

- Selecionados e inspecionados: **10/10**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **10/10**.
- Campos não inferidos: maturidade, proprietário, data e intervalo de revisão.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.
- Proveniência: oito PRs de origem conferidos; PR #191 sustenta os três artefatos de memória.
- Referências locais verificadas: todas as referências declaradas nos dez registros existem na árvore da base.

Nenhum documento-fonte ou metadado do catálogo foi alterado. A evidência de proveniência, código ou teste não equivale a certificação de qualidade, maturidade ou operação.

## Limites e governança

Sem A2 nova, alteração de decisão, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. Nenhuma conta, serviço ou sistema externo foi acessado. ROADMAP não foi editado manualmente; a validação de paridade cabe ao job oficial. VTX-300 permanece parcial porque os registros continuam sem evidência conjunta suficiente para promoção da curadoria. VTX-010 permanece parcial e fora do escopo.

Produtor não mescla.
