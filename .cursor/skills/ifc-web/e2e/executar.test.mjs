// Testes puros do harness e2e da VTX-144 (sem navegador nem rede): a
// validação que reprova CDN, WASM/Worker fora do domínio e etapas sem
// evidência. A execução real no navegador roda no job ifc-web do CI.
import { test } from "node:test";
import assert from "node:assert/strict";
import { ROTAS, candidatosChrome, classificarRequisicoes, validarResultado } from "./executar.mjs";

const ORIGEM = "http://127.0.0.1:4321";

function resultadoBom() {
  return {
    ok: true,
    concluido: true,
    etapas: [
      { nome: "carregado", bytesFixture: 2923, canvas: { largura: 800, altura: 600 } },
      {
        nome: "selecionado",
        raycast: { localId: 7 },
        localIdParede: 7,
        destacados: 1,
        dadosParede: { temGlobalId: true, temNomeParede: true, temPsetWallCommon: true },
      },
      { nome: "navegado", deslocamento: 3.2 },
      { nome: "renderizado", webgl: true, pixelsNaoFundo: 5000 },
      {
        nome: "desempenho-diff-visual",
        escalas: [2000, 10000].map((total) => ({
          total,
          bytesIfc: total * 200,
          carregarMs: 1200,
          esperados: {
            alterados: total / 100,
            adicionados: total / 100,
            removidos: total / 100,
          },
          destacados: {
            alterados: total / 100,
            adicionados: total / 100,
            removidos: total / 100,
          },
          quadros: { quadros: 59, mediaMs: 33, p95Ms: 50, maxMs: 80, fpsMedio: 30.3 },
          desenho: { chamadas: 12, triangulos: total * 12 },
          pixels: { webgl: true, pixelsNaoFundo: 9000, coresDistintas: 6 },
        })),
      },
    ],
  };
}

function requisicoesBoas() {
  return Object.keys(ROTAS).map((caminho) => ({ url: `${ORIGEM}${caminho}`, status: 200 }));
}

test("resultado completo com WASM/Worker locais não tem problemas", () => {
  assert.deepEqual(validarResultado(resultadoBom(), requisicoesBoas(), ORIGEM), []);
});

test("requisição externa (CDN) reprova", () => {
  const reqs = [...requisicoesBoas(), { url: "https://unpkg.com/web-ifc.wasm", status: 200 }];
  const problemas = validarResultado(resultadoBom(), reqs, ORIGEM);
  assert.ok(problemas.some((p) => p.includes("externas")), problemas.join("; "));
});

test("WASM ou Worker ausente do próprio domínio reprova", () => {
  const reqs = requisicoesBoas().filter((r) => !r.url.endsWith("/worker/worker.mjs"));
  const problemas = validarResultado(resultadoBom(), reqs, ORIGEM);
  assert.ok(problemas.some((p) => p.includes("/worker/worker.mjs")), problemas.join("; "));
});

test("etapas sem evidência reprovam (raycast, câmera, pixels)", () => {
  const resultado = resultadoBom();
  resultado.etapas[1].raycast = null;
  resultado.etapas[2].deslocamento = 0;
  resultado.etapas[3].pixelsNaoFundo = 0;
  const problemas = validarResultado(resultado, requisicoesBoas(), ORIGEM);
  assert.equal(problemas.length, 3, problemas.join("; "));
});

test("página que falhou ou não concluiu reprova", () => {
  const problemas = validarResultado({ ok: false, concluido: true, erro: "boom", etapas: [] }, [], ORIGEM);
  assert.ok(problemas.some((p) => p.includes("boom")), problemas.join("; "));
});

test("classificação ignora data:/blob: e separa externas", () => {
  const { locais, externas } = classificarRequisicoes(
    [`${ORIGEM}/`, "data:,", "blob:http://127.0.0.1/x", "https://cdn.exemplo/x.js"],
    ORIGEM,
  );
  assert.deepEqual(locais, [`${ORIGEM}/`]);
  assert.deepEqual(externas, ["https://cdn.exemplo/x.js"]);
});

test("desempenho VTX-152 sem destaque completo ou com travamento reprova", () => {
  const resultado = resultadoBom();
  const etapa = resultado.etapas.find((e) => e.nome === "desempenho-diff-visual");
  etapa.escalas[0].destacados.alterados = 0;
  etapa.escalas[1].quadros.p95Ms = 1500;
  const problemas = validarResultado(resultado, requisicoesBoas(), ORIGEM);
  assert.ok(problemas.some((p) => p.includes("diff visual alterados")), problemas.join("; "));
  assert.ok(problemas.some((p) => p.includes("travamento")), problemas.join("; "));

  const semEtapa = resultadoBom();
  semEtapa.etapas = semEtapa.etapas.filter((e) => e.nome !== "desempenho-diff-visual");
  assert.ok(
    validarResultado(semEtapa, requisicoesBoas(), ORIGEM).some((p) =>
      p.includes("escalas sintéticas ausentes"),
    ),
  );
});

test("VTX_CHROME_BIN tem prioridade nos candidatos", () => {
  assert.equal(candidatosChrome({ VTX_CHROME_BIN: "/opt/chrome" })[0], "/opt/chrome");
});
