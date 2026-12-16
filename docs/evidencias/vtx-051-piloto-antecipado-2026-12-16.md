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

VTX-051 em andamento. Não fecha sem aceite integral e evidência; os
achados do fluxo alimentam a VTX-052.
