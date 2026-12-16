# VTX-144 — Skill IFC no navegador: parcial nomeada (evidência)

Data: 2026-12-16 · Base: main `a18e87ad5969c4579becf144342bf20445f43926`
(73 pendentes, pós-merge da VTX-143; escolha registrada sobre `d9f7a08b`) · Produtor subagente, só pela API; sem merge pelo produtor.

## Aceite do mestre

Skill `.cursor/skills/ifc-web/` com exemplo mínimo testado localmente,
carregar/navegar/selecionar/extrair propriedades, licenças confirmadas e
pins registrados. Dependências: VTX-143 (domínio BIM/IFC, fechamento no PR
513, mesclado) e VTX-026 (frontend; a integração no app hospedeiro é limite
nomeado, não o aceite desta skill). `A2-2026-002` já registrada libera a
base técnica F13; nenhum A2 novo.

## Já estava na main

- Pins exatos e licenças na tabela da skill: `@thatopen/components`
  3.6.1 (MIT), `@thatopen/fragments` 3.6.0 (MIT), `web-ifc` 0.0.78
  (MPL-2.0, usar sem modificar), `three` 0.187.0 e `camera-controls`
  3.1.2 (MIT), com `package-lock.json` versionado.
- Exemplo mínimo: `extrair.mjs` (abrir, esquema, listar por tipo com
  subtipos, Psets de instância + tipo) com fixtures IFC2X3/IFC4 e testes
  `node --test`; `visualizador.ts` (mundo 3D, `IfcLoader`, Fragments no
  Worker, destacar por GlobalId, painel de dados) compilando com
  typecheck/build; `preparar-assets.mjs` copiando WASM/Worker locais sem
  cópia parcial.
- CI: job `ifc-web` em `testes.yml` roda `npm ci`, testes, typecheck e
  build da skill.

## Lacunas fechadas neste pacote

A regra "sem CDN em runtime" era só documentação e entradas inválidas
atravessavam sem erro claro. Novo contrato puro compartilhado
`contrato.mjs` (+ `contrato.d.mts` para o TypeScript), usado por
`extrair.mjs` e `visualizador.ts`, fail-closed:

- `iniciar(wasmPath)` e `criarVisualizador(container, base)` recusam URL
  externa/protocol-relative, segmento `..` e barra invertida, e garantem
  a barra final dos caminhos de WASM/Worker (base sem barra quebrava os
  dois caminhos).
- `abrirModelo` recusa bytes vazios/não binários e API não inicializada,
  traduz exceção crua do WASM para "arquivo IFC inválido" e fecha o
  modelo se o esquema não for identificado; novo `fecharModelo` valida o
  id.
- `listarElementos` recusa tipo não textual e `modelID` inválido;
  elemento ilegível é erro; `GlobalId`/`Name` ausentes viram `null`
  explícito.
- `propriedades` valida `expressID`; Pset ou propriedade sem nome é
  erro, nunca chave `"undefined"`; `NominalValue` ausente vira `null`.
- `carregar` valida bytes e nome do modelo; `destacar` exige GlobalIds
  no formato de 22 caracteres (sem duplicados) e cor `#rrggbb`; `dados`
  valida `localId`; container sem `appendChild` é recusado.

## Testes

- `contrato.test.mjs`: 6 testes puros (bytes, caminho local/CDN, tipo,
  ids, GlobalIds, cor/nome/nome obrigatório) — verdes localmente com
  `node --test contrato.test.mjs`, sem rede nem navegador.
- `extrair.test.mjs`: novo caso de entrada inválida falhando fechado
  antes do WASM (CDN recusada, bytes vazios/texto, tipo numérico, ids
  inválidos, `fecharModelo`), além dos casos IFC4/IFC2X3 existentes —
  suíte completa pelo CI (`npm ci` da skill), pois o produtor não executa
  clone local nem instala dependências.
- `visualizador.test.mjs` e `preparar-assets.test.mjs` existentes seguem
  cobrindo pins, caminhos locais e preparação de assets.

## Pendência nomeada — parcial, não concluída (revisor independente)

O aceite do mestre pede exemplo mínimo testado localmente para carregar,
navegar, selecionar e extrair propriedades. Extrair está testado
(`extrair.test.mjs`, fixtures IFC2X3/IFC4) e o visualizador compila e
faz build no CI, mas carregar/navegar/selecionar no navegador nunca
rodou: a própria `SKILL.md` mantém a seção «Aceite parcial verificado
por contrato» e o item «WASM e Worker servidos do próprio domínio»
desmarcado. Por isso o revisor corrigiu o fechamento para **parcial
nomeada** (`em andamento` no mestre e no diário).

Pendência com dono VTX-152/integração VTX-026: execução real no
navegador do exemplo mínimo (carregar, navegar, selecionar), entrega
HTTP de WASM/Worker pelo app hospedeiro com conferência de ausência de
requisições externas, registro do esquema numa versão persistida e
desempenho com arquivo real. Só com essa evidência a VTX-144 conclui.
Nenhum modelo de cliente, conta, custo, segredo, dado pessoal ou
publicação. ROADMAP somente pelo gerador oficial
`scripts/gerar_roadmap.py`.
