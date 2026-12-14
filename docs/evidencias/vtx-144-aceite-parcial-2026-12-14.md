# VTX-144 — evidência de aceite parcial do visualizador IFC

Data: 2026-12-14  
Escopo: incremento contratual da skill `.cursor/skills/ifc-web/`.

## Alterações

- `SKILL.md` passa a separar explicitamente os contratos estáticos já verificáveis dos requisitos ainda não demonstrados em navegador.
- `visualizador.test.mjs` adiciona quatro testes de contrato:
  1. pins diretos e versões do lockfile coincidentes;
  2. caminhos locais para Worker e WASM, com `autoSetWasm: false` e sem referências de CDN no código do visualizador;
  3. presença das operações públicas de carregar, destacar por GlobalId, ler dados e descartar;
  4. documentação explícita das limitações e dependências.
- O job existente `ifc-web` já executa `npm test`, `npm run typecheck` e `npm run build`; o PR solicitará execução integral do workflow.

## O que esta evidência demonstra

Somente a consistência estática do contrato descrito acima, sujeita à execução do CI na HEAD do PR. Não é prova de execução do visualizador no navegador.

## Limites preservados

- Não foi iniciado navegador ou servidor HTTP, nem executado Worker/WASM em app hospedeiro.
- Não foi demonstrada cópia/entrega real de `web-ifc.wasm` e `worker.mjs`, nem ausência de chamadas externas na aba de rede.
- Renderização visual, seleção integrada à interface, registro persistido do esquema e medição permanecem não demonstrados.
- VTX-026 continua dependência para integração frontend; VTX-152 continua responsável pela prova visual e medição.
- VTX-144 permanece **em andamento** até CI completo, revisão independente na HEAD exata e aceite dos limites.

## Governança

Somente base técnica F13 já liberada. Sem A2 nova, custo, conta, credencial, MCP, provedor, dados de cliente, publicação ou deploy.
