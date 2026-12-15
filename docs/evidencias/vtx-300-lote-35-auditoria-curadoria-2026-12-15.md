# VTX-300 — auditoria de evidências da curadoria (lote 35)

Data: 15/12/2026  
Base de verificação: `f0b5e6b25769c3b2417186c85be06660f8f103d1` (main após merge do PR #397, lote 34)

## Escopo e método

Após o lote 34, foram selecionados os seis próximos registros de desenvolvimento com `curadoria: pendente` que permanecem dentro do escopo geral do núcleo:

1. `knowledge/ferramentas/mobile/expo.md`
2. `knowledge/ferramentas/observabilidade/sentry.md`
3. `knowledge/ferramentas/pagamentos/stripe-mercado-pago.md`
4. `knowledge/organizacao/papeis-de-agentes.md`
5. `knowledge/processos/pesquisa-de-dominio.md`
6. `knowledge/ferramentas/versoes-pinadas.md`

A sequência do catálogo foi respeitada. Foram deixados fora deste lote os registros vinculados à frente IFC/F13 (`versionamento-ifc.md` e `funcoes-de-dominio.md`), avaliações explicitamente identificadas como pilotos (Graphify e Trail-Code), o documento de competências cujo primeiro uso provável é a plataforma-projetos/F13, a plataforma interna de acompanhamento/F11 e registros de classe operacional. Nenhum desses itens foi alterado ou concluído.

Os seis documentos elegíveis foram lidos individualmente na base indicada. A proveniência foi confrontada com os commits e seus arquivos alterados. As referências locais declaradas no catálogo foram verificadas quanto à existência na árvore da base; a referência ao med-hub foi apenas verificada como caminho local, sem reabrir ou auditar o conteúdo do piloto.

A auditoria distingue existência e proveniência documental de uso real, adoção sustentada, aceite em projeto, revalidação de condições comerciais, proprietário documental e revisão formal.

## Registros verificados individualmente

| Documento | Proveniência conferida | Evidência observada | Lacuna que impede promoção |
|---|---|---|---|
| `knowledge/ferramentas/mobile/expo.md` | Commit `36b5bb17424dadd147ed351b14783d3d5b6f90b9`, que adicionou as fichas Firebase e Expo/EAS (VTX-104/105). | Define Expo/React Native como opção condicionada ao ADR, descreve build local e EAS Free, cotas, atualização OTA, segredos e portões de publicação. | A ficha foi revisada em 30/10/2026; não comprova aplicação RN aceita, build/teste em aparelho real ou revalidação atual de cotas e preços. Plano pago, contas de loja e submissão continuam condicionados a A2. |
| `knowledge/ferramentas/observabilidade/sentry.md` | Commit `daf984fc686d038c2db4e705cd8a23349dcfea87`, que adicionou as fichas de Sentry e Stripe/Mercado Pago (VTX-106/107). | Descreve SDKs, alternativas, limites do plano Developer, amostragem, releases, filtragem de PII, residência de dados e opção GlitchTip. | A ficha foi revisada em 31/10/2026; não há evidência de integração aceita em aplicação, teste real de scrubbing/alertas ou operação sustentada. Cotas e preços precisam de revalidação; plano pago depende de A2. |
| `knowledge/ferramentas/pagamentos/stripe-mercado-pago.md` | Commit `daf984fc686d038c2db4e705cd8a23349dcfea87`, que adicionou a comparação de gateways (VTX-106). | Registra Stripe como padrão e Mercado Pago como alternativa, compara meios de pagamento, taxas, checkout, webhooks, idempotência e tratamento de dados. | Valores e condições são fotografia de 31/10/2026; não comprovam reconferência atual, integração aceita, testes de webhooks em projeto ou operação. Conta live, taxas, contrato e dinheiro real exigem aprovação de Samuel. |
| `knowledge/organizacao/papeis-de-agentes.md` | Commit `19808833b806ed9e9565a5a02a61cb3c35cc2955`, commit raiz que adicionou o documento e a estrutura inicial de agentes. | A proposta descreve sete papéis centrais, especialistas sob demanda, responsabilidades, artefatos e supervisão humana; o próprio cabeçalho mantém status de proposta aguardando aprovação. | Não há aceite formal da proposta nem evidência suficiente de operação consistente dos papéis, handoffs e resultados. A existência dos arquivos individuais de agentes não equivale, isoladamente, à aprovação da estrutura. |
| `knowledge/processos/pesquisa-de-dominio.md` | Commit `26563d0800a9088ea50d3c538a62d23ecbb9142f`, que adicionou VTX-130 e o documento junto ao plano de execução. | Define etapa entre entrevista e PRD, papéis Produto/Arquiteto, fontes primárias, limites de pesquisa, separação fato/hipótese, modelo de oito seções e checklist. | O SOP e seu exemplo referenciado não demonstram repetição validada em projetos independentes, aceite de PRDs derivados nem revisão formal datada. A referência med-hub não foi reavaliada neste lote por ser piloto fora do escopo. |
| `knowledge/ferramentas/versoes-pinadas.md` | Histórico conferido: commit `02162b3412a1508e1310c2cb5e8530868ba3b578` adicionou o arquivo; `ae6adbd0df4e6fbe4a8c033148142e89b909c4e2` ampliou a baseline e fontes; `8341b608f2390a29ab87ba3d90ce34b7979391b5` atualizou a seção Python/uv.lock. | Registra versões declaradas nos templates, npm/Node, pins Python, lockfile, hashes, limites PEP 517/pre-commit e comandos de verificação. | A baseline é datada de 13/12/2026 e declara não representar o estado mais recente do mercado. O campo `evidencia` do catálogo aponta `f897301`, commit VTX-303 que não altera este arquivo; a origem registrada ali está inconsistente com o histórico efetivo. A divergência foi documentada, sem alterar metadados do catálogo neste lote. |

## Resultado

- Selecionados e inspecionados: **6/6** registros elegíveis.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **6/6**.
- Campos não inferidos: maturidade, proprietário, data e intervalo de revisão.
- Proveniência: commits de origem e arquivos alterados conferidos; para versões pinadas, criação e atualizações relevantes foram separadas.
- Referências locais: todas as referências declaradas nos seis registros existem na árvore da base.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.

Status de adoção, recomendação, proposta ou baseline não foi convertido em maturidade de curadoria. Datas históricas de conferência de planos, preços e cotas não foram tratadas como prova de atualização na data desta auditoria. A divergência de proveniência em `knowledge/catalogo.yaml` foi registrada como lacuna, sem correção silenciosa do metadado.

Nenhum documento-fonte ou metadado do catálogo foi alterado. Não foram consultadas contas, serviços externos, credenciais ou ambientes de clientes; não houve ativação, contratação ou uso de dinheiro real.

## Limites e governança

Sem A2 nova, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. ROADMAP não foi editado manualmente; a paridade cabe ao gerador oficial. VTX-300 permanece parcial porque os seis registros continuam sem evidência conjunta suficiente para promoção da curadoria. VTX-010 permanece parcial e fora do escopo.

Testes locais não foram executados nesta sessão via API; aguardar CI integral e revisão independente na HEAD exata.

Produtor não mescla.
