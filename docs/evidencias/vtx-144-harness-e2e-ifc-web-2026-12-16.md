# VTX-144 — Harness e2e do exemplo IFC no navegador (parcial nomeada)

Data: 2026-12-16 · Base: main `463c0474acbea2cd7143ab109c2564e5ff1cfca7`
(49 pendentes) · Produtor subagente, só pela API; sem merge pelo produtor.

## Pendência que este pacote ataca

A parcial nomeada anterior (evidência
`vtx-144-fechamento-skill-ifc-web-2026-12-16.md`) deixou como pendência a
execução real no navegador do exemplo mínimo: carregar, navegar e
selecionar no visualizador, com WASM/Worker servidos do próprio domínio e
sem requisição externa comprovada. Este pacote entrega o harness que
executa e prova isso no job `ifc-web` do CI. **VTX-144 não é promovida
neste PR**: o fechamento depende do job `ifc-web` verde no CI na HEAD
final avaliada pelo revisor, com a saída `E2E VTX-144 OK` no log.

## O harness (`.cursor/skills/ifc-web/e2e/`)

- `executar.mjs`: serve só uma allowlist local (página, bundle,
  `/wasm/web-ifc.wasm`, `/worker/worker.mjs`, fixture IFC4) em
  `127.0.0.1` e dirige um Chrome/Chromium headless já instalado via
  DevTools Protocol (WebSocket nativo do Node), sem dependência nova e
  sem download de navegador. Falha fechado se faltar Chrome/build, se
  qualquer requisição sair da origem local, se WASM/Worker não forem
  servidos com HTTP 200 do próprio domínio, ou se
  carregar/selecionar/navegar/renderizar não produzirem evidência.
- `pagina.html`/`pagina.mjs`: carrega `fixtures/parede-ifc4.ifc` no
  visualizador real, seleciona por raycast (clique simulado em px),
  destaca a parede por GlobalId, lê dados/Psets, gira a câmera pelos
  controles reais e lê pixels do buffer WebGL (geometria desenhada, não
  canvas em branco).
- `executar.test.mjs`: 7 testes puros da validação (CDN reprova,
  WASM/Worker ausentes reprovam, etapas sem evidência reprovam), rodando
  no `npm test` sem navegador.
- CI: passo `Harness e2e IFC no navegador (VTX-144, sem rede externa)` no
  job `ifc-web` de `.github/workflows/testes.yml`, após
  testes/typecheck/build. Local: `npm run test:e2e`
  (`VTX_CHROME_BIN` para Chrome fora do PATH).

## Bug real exposto e corrigido

A primeira execução real quebrou o carregamento com o pin anterior:
`BindingError: function StreamMeshes called with 4 arguments, expected 3`
— o wrapper JS do `web-ifc` 0.0.78 chama o binding WASM com um quarto
argumento que ele não aceita. Pin corrigido para `web-ifc` **0.0.79**
(mesma licença MPL-2.0, dentro do peer `>=0.0.77` de
`@thatopen/components`/`fragments`); `package.json`, `package-lock.json`
e a tabela de pins da `SKILL.md` atualizados juntos. Também entrou
`selecionar(model, canvas, clienteX, clienteY)` no `visualizador.ts`
(raycast encapsulando o `THREE.Vector2` que a API do Fragments exige),
que era a operação de seleção que faltava na superfície da skill.

## Evidência local do produtor (não substitui o CI)

- `npm test`: 25/25 (inclui os 7 testes puros do harness).
- `npm run build`: bundle + assets WASM/Worker locais gerados.
- E2E real em Chromium headless local: `E2E VTX-144 OK` — fixture de
  2.923 bytes carregada (canvas 800×600), raycast atingiu elemento no
  centro, destaque por GlobalId resolveu 1 elemento, dados com GlobalId,
  nome "Parede externa" e `Pset_WallCommon`, câmera deslocou 3,65,
  3.486 pixels não-fundo amostrados, 7 requisições todas
  `http://127.0.0.1` com HTTP 200 (inclui `/wasm/web-ifc.wasm` e
  `/worker/worker.mjs`), nenhuma externa.
- Sem Chrome, o harness falha fechado com mensagem clara (não passa em
  silêncio).

## Pendência nomeada — segue parcial

1. Job `ifc-web` verde no CI na HEAD final, com `E2E VTX-144 OK` no log:
   só então o revisor pode marcar o item "WASM e Worker servidos do
   próprio domínio" da `SKILL.md` e avaliar o fechamento da VTX-144.
2. Fora deste pacote, como já registrado: integração no app hospedeiro
   (VTX-026), desempenho e arquivo real de cliente (VTX-152).

Sem custo, conta, segredo, dado pessoal, publicação ou A2 novo.
ROADMAP não muda (status segue `em andamento`); se a paridade exigir,
regenerar só pelo gerador oficial `scripts/gerar_roadmap.py`.
