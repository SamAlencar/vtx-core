---
name: ifc-web
description: Use ao abrir, navegar, selecionar ou extrair propriedades de modelos IFC no navegador (That Open Components 3.6.1 + Fragments 3.6.0 + web-ifc), inclusive para destacar elementos alterados entre duas versões.
---

# IFC no navegador (That Open Components + web-ifc)

Exemplo testado: `extrair.mjs` (web-ifc, roda igual no Node e no navegador; testes `extrair.test.mjs` com `fixtures/minimo-ifc2x3.ifc` e `fixtures/parede-ifc4.ifc`) e `visualizador.ts` (compila com `npm run typecheck` e `npm run build`). O `visualizador.ts` compila e a renderização real no navegador com seleção por raycast foi demonstrada pelo harness `e2e/` no job `ifc-web` do CI (VTX-144 concluída em 2026-12-16); medição de desempenho/arquivo real pertence à VTX-152 e a integração ao app hospedeiro, à VTX-026. Domínio: `projects/plataforma-projetos/conhecimento/bim-ifc.md`.

## Pacotes (pin exato, todos grátis)
| Pacote | Versão | Licença | Papel |
|---|---|---|---|
| `@thatopen/components` | 3.6.1 | MIT | Mundo 3D, câmera, `IfcLoader`, `FragmentsManager` |
| `@thatopen/fragments` | 3.6.0 | MIT | Formato Fragments + Worker (geometria fora da thread principal) |
| `web-ifc` | 0.0.79 | MPL-2.0 | Parser IFC em WASM; usar sem modificar (MPL vale só para arquivos alterados) |
| `three` / `camera-controls` | 0.187.0 / 3.1.2 | MIT | Peers exigidos pelos pacotes acima |

`npm ci && npm test && npm run typecheck && npm run build` (CI: job `ifc-web` em `testes.yml`). O build executa `preparar-assets.mjs` antes do bundle e copia `web-ifc.wasm` e `worker.mjs` de `node_modules` para `dist/public/wasm` e `dist/public/worker`; o app hospedeiro deve servir essa pasta na raiz do mesmo domínio.

## Receitas
| Tarefa | Onde | Observação |
|---|---|---|
| Abrir e saber o esquema | `abrirModelo(api, bytes)` | Devolve `schema` (IFC2X3/IFC4/IFC4X3); registre-o na versão. |
| Listar elementos | `listarElementos(api, id, "IFCWALL")` | Tipo desconhecido gera erro claro; inclui subtipos. |
| Propriedades | `propriedades(api, id, expressID)` | `{Pset: {prop: valor}}`; sem Pset devolve `{}`; Pset/propriedade sem nome é erro, nunca chave `"undefined"`. |
| Fechar | `fecharModelo(api, id)` | Libera o modelo; id inválido é erro. |
| Ver em 3D | `criarVisualizador(div).carregar(bytes)` | Converte IFC em Fragments no Worker. |
| Destacar diff | `destacar(model, guids, cor)` | Casa por GlobalId (mesma chave da VTX-151). |
| Painel de dados | `dados(model, localId)` | Atributos + `IsDefinedBy` (Psets). |

## Regras para agentes
1. **Sem CDN em runtime:** `autoSetWasm: false` + `wasm.path` próprio e `fragments.init("/worker/worker.mjs")`. `FragmentsManager.getWorker()` e o WASM automático baixam do unpkg; não use (LGPD, disponibilidade, versão).
2. Copie `node_modules/web-ifc/web-ifc.wasm` e `node_modules/@thatopen/fragments/dist/Worker/worker.mjs` para a pasta pública no build; versão do WASM tem de bater com a do `web-ifc`.
3. `getPropertySets(..., true, true)` devolve **só** os Psets do tipo; para instância + tipo, chame com `false` e `true` e mescle (já feito em `propriedades`).
4. Arquivo grande: converta IFC em `.frag` uma vez (no backend ou no primeiro upload) e guarde; reabrir `.frag` é bem mais rápido que reconverter. Números reais ficam na VTX-152.
5. Edição de geometria não acontece no navegador: o front só mostra e seleciona; a mudança volta como script/função para o backend (`ifc-python`), que gera a nova versão.
6. Trate falha de WASM e arquivo inválido com mensagem ao usuário (as funções lançam erro com texto claro).
7. **Contrato fail-closed (`contrato.mjs`, VTX-144):** `iniciar(wasmPath)` e `criarVisualizador(container, base)` recusam URL externa/protocol-relative, `..` e barra invertida — a regra "sem CDN" é imposta no código, não só documentada — e garantem a barra final dos caminhos de WASM/Worker. Bytes vazios/não binários, tipo não textual, ids fracionários/negativos, GlobalId fora do formato de 22 caracteres, cor fora de `#rrggbb` e nome de modelo com caminho falham com erro claro antes de tocar WASM/Worker. Testes puros em `contrato.test.mjs` (sem rede nem navegador).

## Aceite verificado por contrato e por execução real no navegador

Os testes `preparar-assets.test.mjs` exercitam a cópia dos dois arquivos a partir de fixtures locais e a falha sem cópia parcial quando uma origem está ausente. Isso valida o estágio de preparação, não a entrega HTTP pelo app hospedeiro. Os testes `contrato.test.mjs` exercitam o contrato puro compartilhado por `extrair.mjs` e `visualizador.ts` (recusa de CDN, bytes/ids/GlobalIds inválidos). Os testes `visualizador.test.mjs` conferem estaticamente os pins declarados no manifesto e no lockfile, o uso de caminhos locais para WASM/Worker, a desativação do download automático do WASM e a superfície pública do visualizador. Esses testes protegem o contrato do código; **não** iniciam navegador, servidor HTTP, Worker ou WebAssembly.

O harness `e2e/` (VTX-144) executa o exemplo mínimo num Chrome/Chromium headless já instalado, sem dependência nova e sem rede externa: serve só uma allowlist local (página, bundle, `/wasm/web-ifc.wasm`, `/worker/worker.mjs` e a fixture IFC4) em `127.0.0.1`, carrega o modelo, seleciona por raycast (`selecionar`, coordenadas de clique em px), destaca por GlobalId, lê os dados/Psets, navega com a câmera e confere pixels renderizados; reprova se qualquer requisição sair da origem local ou se WASM/Worker não forem servidos com HTTP 200 do próprio domínio. Roda no job `ifc-web` do CI após o build (`node e2e/executar.mjs`; local: `npm run test:e2e`, Chrome fora do PATH via `VTX_CHROME_BIN`). A execução real local de 2026-12-16 expôs e corrigiu o pin do `web-ifc`: 0.0.78 quebrava o carregamento (`StreamMeshes` chamado com 4 argumentos, binding WASM esperando 3); 0.0.79 carrega/seleciona/navega/renderiza. O job `ifc-web` ficou verde no CI na HEAD `a9054d9c4748f882acab39630a63ce0db520357f` (19/19 checks, `E2E VTX-144 OK`), o item do checklist abaixo está marcado e a VTX-144 foi concluída com essa evidência.

A entrega de `/wasm/` e `/worker/worker.mjs` foi verificada em execução pelo harness `e2e/` (HTTP 200 da própria origem, nenhuma requisição externa, renderização e seleção reais). Não fazem parte deste aceite: entrega por um app hospedeiro real e registro do esquema em versão persistida (VTX-026), nem desempenho/arquivo real (VTX-152).

## Checklist
- [x] Pins exatos e `package-lock.json` versionado.
- [x] WASM e Worker servidos do próprio domínio (nenhuma requisição externa; provado pelo harness `e2e/` no job `ifc-web` do CI, VTX-144).
- [x] Esquema do arquivo devolvido por `abrirModelo` e coberto por teste (IFC4 e IFC2X3); exibição/registro na versão é do app hospedeiro.
- [x] Testes `node --test` para as receitas existentes, preparação dos assets e contrato estático do visualizador.

## Fontes
- That Open Components (MIT): https://github.com/ThatOpen/engine_components
- Fragments (MIT): https://github.com/ThatOpen/engine_fragment
- web-ifc (MPL-2.0): https://github.com/ThatOpen/engine_web-ifc
- Tutoriais: https://docs.thatopen.com/Tutorials/Components/Core/IfcLoader
- MPL-2.0 FAQ: https://www.mozilla.org/en-US/MPL/2.0/FAQ/
