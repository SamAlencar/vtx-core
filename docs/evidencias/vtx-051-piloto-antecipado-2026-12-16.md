# VTX-051 — Piloto antecipado: fluxo real entre agentes (2026-12-16)

## Decisão

Samuel decidiu em 2026-12-16 20:57 (America/Sao_Paulo), decisão
**A2-2026-011**, antecipar a execução do piloto `plataforma-projetos`
(VTX-051) com dado sintético, sem cliente, sem custo, sem publicação e
sem dado real, em vez de aguardar as capacidades F13 centrais e a
validação comercial (VTX-160/161). O que faltar da base vira achado do
piloto para a VTX-052, não pré-requisito.

Numeração: A2-2026-010 está reservada no pacote preparado da VTX-249,
aguardando autorização de Samuel; esta decisão usa o próximo número
livre na `main`.

## Desenho da execução

Seguindo o PRD aprovado (A2-2026-009, opção A), três frentes produtoras
em áreas disjuntas no `SamAlencar/plataforma-projetos`, uma fatia inteira
por frente, com revisores independentes podendo corrigir e mesclar:

1. Conta/tenant/papéis com isolamento testado e upload de IFC sintético
   preservando o original.
2. Versionamento, diff semântico por GlobalId e comentários BCF.
3. IA embutida simulada com aprovação humana registrada, quantitativos
   de propriedades verificadas e créditos só em modo de teste.

Limites: nenhum provedor real de LLM, gateway, deploy público,
credencial nova ou dado real. Visualização 3D no navegador, merge
assistido e cálculo Tekto real dependem de capacidades F13 ainda
parciais e entram como achados nomeados, não como promessa.

## Estado

## Resultado da execução (2026-12-16, noite)

Quatro frentes produtoras e quatro revisores independentes, áreas
disjuntas, tudo pela API e só com dado sintético:

| Fatia | PR | HEAD final | Merge | Testes |
|---|---|---|---|---|
| Tenancy/papéis/isolamento + upload IFC | plataforma-projetos #5 | `c6c02f04` | `1113fb07` | 31 |
| Versionamento + diff GlobalId + BCF | plataforma-projetos #6 | `476bac2f` | `a09b971b` | 23 |
| IA simulada + quantitativos + créditos teste | plataforma-projetos #4 | `34487871` | `23a52df7` | 24 |
| Integração ponta a ponta | plataforma-projetos #7 | `bb7f1533` | `4e2e3dad` | 11 |

CI verde 2/2 na HEAD final exata de cada PR, veredito independente
citando a HEAD e merge confirmado `closed/merged=true`. Total: 89
testes do piloto. Revisores corrigiram furos reais antes do merge
(aprovação forjável por status, NaN em quantitativo/diff, isolamento
e hash do original, regeneração de proposta sobrescrevendo rejeitada),
cada um com teste de regressão — o fluxo de revisão pegou o que a
produção deixou passar, que era o ponto do piloto.

## Achados do fluxo (para a VTX-052)

1. Áreas disjuntas funcionaram: três produtores em paralelo sem
   conflito de arquivo; o atrito foi de **contrato entre fatias**, que
   não tinha dono — três representações incompatíveis do mesmo
   elemento, isolamento só na fatia de tenancy, autor/quem como texto
   livre nas outras.
2. IFC enviado não vira objetos: falta parser real com extração,
   conversão de unidades e correspondência de GlobalId.
3. Sem persistência/transação em nenhum elo; fronteira real de
   isolamento precisa ser serviço/banco (RLS), não convenção em
   processo.
4. Lacunas F13 nomeadas: visualização 3D, merge assistido de três
   vias, Tekto real, identidade/storage/HTTP, IA e créditos reais —
   estes últimos com portão A2.

Detalhe completo em `docs/piloto-vtx051-integracao-achados.md` no
repositório do piloto.

## Estado

VTX-051 segue **em andamento, parcial nomeada**: o fluxo sintético
completo foi executado e evidenciado, mas o aceite integral do MVP
depende das lacunas acima. VTX-052 segue aguardando, alimentada pelos
achados; nenhuma das duas fecha sem evidência integral.
