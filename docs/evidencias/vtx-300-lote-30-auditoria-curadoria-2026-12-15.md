# VTX-300 — auditoria de evidências da curadoria (lote 30)

Data: 15/12/2026  
Base de verificação: `19ed5c45db174620fa9e82d0df018f185bd171fc` (main após merge do PR #388)

## Escopo e método

Após o lote 29, foram selecionados os cinco primeiros registros ainda pendentes da classe `desenvolvimento`, na ordem do catálogo: fluxo de site/landing page, entrevista de descoberta, API e integrações, app mobile e engenharia de requisitos.

Os cinco documentos foram lidos individualmente na base indicada. A proveniência declarada foi confrontada com os PRs/commits históricos consultados. Todas as referências locais declaradas nos cinco registros foram consultadas na mesma base e existem.

A auditoria separa proveniência, conteúdo documentado e evidência de adoção/aceite. A existência de procedimento, checklist, exemplo, PR ou teste de presença não comprova uso sustentado, maturidade aceita, proprietário documental ou revisão formal.

## Registros verificados individualmente

| Documento | Evidência observada | Lacuna que impede promoção |
|---|---|---|
| `knowledge/processos/fluxos/site-landing-page.md` | PR #3, merge `21647ba`, alterou o documento para incluir o retorno à matriz ferramenta × fluxo; commit de criação `0de21a0` consta na proveniência do catálogo. O fluxo descreve descoberta, conteúdo/UX, arquitetura, preview, endurecimento, publicação e operação, com portões explícitos de aprovação. | O fluxo e o checklist não demonstram projeto real concluído, preview exercitado, métricas Core Web Vitals medidas ou aceite de publicação. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/processos/fluxos/entrevista-cliente.md` | PR #3, merge `21647ba`, atualizou os links da matriz; commit de criação `abf3d4b` consta na proveniência do catálogo. O documento descreve preparação, elicitação, síntese, revisão técnica, validação, roteiro de perguntas e modo assíncrono por chat. | O roteiro e o exemplo de piloto não comprovam entrevista executada, respostas registradas, briefing validado ou aprovação de saída. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/processos/fluxos/api-integracoes.md` | PR #3, merge `21647ba`, alterou o documento ao integrar o fluxo à matriz ferramenta × fluxo. O documento define contrato primeiro, estilos de integração, idempotência, adaptadores, testes e portões para conexão com parceiros. | A especificação não comprova API implantada, integração real, contrato exercitado com parceiro ou operação observada. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/processos/fluxos/app-mobile.md` | PR #1, merge `6c7bf77`, criou o fluxo; PR #3, merge `21647ba`, acrescentou a referência à matriz. O documento cobre plataformas, ADR, assinatura, CI, trilhas internas, push, offline/sincronização, deep links, permissões, acessibilidade e revisão das lojas. | O fluxo e o exemplo não comprovam builds em aparelhos reais, testes em trilhas internas, submissão aceita ou operação de aplicativo. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/processos/engenharia-de-requisitos.md` | PR #216, merge `fb33ac2`, ampliou o documento com IDs estáveis, ciclo de vida, registro mínimo, distinção entre verificação e validação, matriz de rastreabilidade, NFRs mensuráveis e controle de baseline. | O método documentado não comprova aplicação completa em um projeto real, baseline aprovada, rastreabilidade ponta a ponta ou verificação de requisitos com evidência. Não há proprietário documental nem revisão datada no catálogo. |

## Resultado

- Selecionados e inspecionados: **5/5**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **5/5**.
- Campos não inferidos: maturidade, proprietário, data e intervalo de revisão.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.
- Referências locais verificadas: todas as referências declaradas nos cinco registros existem na árvore da base.

Nenhum documento-fonte ou metadado do catálogo foi alterado. A evidência de proveniência não equivale a certificação de qualidade, maturidade ou operação.

## Limites e governança

Sem A2 nova, alteração de decisão, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. Nenhuma conta, serviço ou sistema externo foi acessado. ROADMAP não foi editado manualmente; a validação de paridade cabe ao job oficial. VTX-300 permanece parcial porque os registros continuam sem evidência conjunta suficiente para promoção da curadoria. VTX-010 permanece parcial e fora do escopo.

Produtor não mescla.
