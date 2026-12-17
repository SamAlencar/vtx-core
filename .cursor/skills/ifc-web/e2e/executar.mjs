// Harness e2e da VTX-144: execução real do exemplo IFC num navegador
// headless, sem dependência nova e sem rede externa.
//
// - Serve só uma allowlist de arquivos locais (página, bundle, WASM, Worker
//   e fixture) em 127.0.0.1, registrando cada requisição.
// - Dirige um Chrome/Chromium já instalado via DevTools Protocol (CDP),
//   usando o WebSocket nativo do Node >= 22; nenhum download de navegador.
// - Falha fechado se: faltar Chrome, faltar o build, qualquer requisição
//   sair da origem local, WASM/Worker não forem buscados com HTTP 200, ou
//   carregar/selecionar/navegar/renderizar não produzirem evidência.
//
// Uso: npm run build && node e2e/executar.mjs   (ou: npm run test:e2e)
// Chrome fora do PATH: VTX_CHROME_BIN=/caminho/do/chrome npm run test:e2e
import { spawn } from "node:child_process";
import { access, mkdtemp, readFile, rm, stat } from "node:fs/promises";
import { constants } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const RAIZ = fileURLToPath(new URL("..", import.meta.url));
const TIMEOUT_MS = 240_000;

// Rota pública -> arquivo local + content-type. Nada fora desta lista é
// servido: caminho desconhecido é 404 registrado e reprova o harness.
export const ROTAS = {
  "/": ["e2e/pagina.html", "text/html; charset=utf-8"],
  "/pagina.mjs": ["e2e/pagina.mjs", "text/javascript; charset=utf-8"],
  "/gerar-modelo-sintetico.mjs": [
    "e2e/gerar-modelo-sintetico.mjs",
    "text/javascript; charset=utf-8",
  ],
  "/visualizador.js": ["dist/visualizador.js", "text/javascript; charset=utf-8"],
  "/wasm/web-ifc.wasm": ["dist/public/wasm/web-ifc.wasm", "application/wasm"],
  "/worker/worker.mjs": ["dist/public/worker/worker.mjs", "text/javascript; charset=utf-8"],
  "/fixtures/parede-ifc4.ifc": ["fixtures/parede-ifc4.ifc", "text/plain; charset=utf-8"],
};

export function candidatosChrome(env = process.env) {
  const doAmbiente = [env.VTX_CHROME_BIN, env.CHROME_BIN].filter(Boolean);
  return [
    ...doAmbiente,
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ];
}

async function executavel(caminho) {
  if (!caminho.includes("/")) {
    for (const dir of (process.env.PATH || "").split(":")) {
      if (dir && (await executavel(join(dir, caminho)))) return join(dir, caminho);
    }
    return null;
  }
  try {
    await access(caminho, constants.X_OK);
    return caminho;
  } catch {
    return null;
  }
}

export async function localizarChrome(env = process.env) {
  for (const candidato of candidatosChrome(env)) {
    const achado = await executavel(candidato);
    if (achado) return achado;
  }
  return null;
}

/** Separa requisições da origem local das externas (CDN reprova). */
export function classificarRequisicoes(urls, origem) {
  const locais = [];
  const externas = [];
  for (const url of urls) {
    if (url.startsWith("data:") || url.startsWith("blob:")) continue;
    if (url.startsWith(`${origem}/`) || url === origem) locais.push(url);
    else externas.push(url);
  }
  return { locais, externas };
}

/** Valida o resultado da página + rede; devolve a lista de problemas. */
export function validarResultado(resultado, requisicoes, origem) {
  const problemas = [];
  if (!resultado?.concluido) problemas.push("página não concluiu o harness");
  if (resultado?.ok !== true) {
    problemas.push(`página falhou: ${resultado?.erro || "sem detalhe"}`);
  }
  const etapa = (nome) => resultado?.etapas?.find((e) => e.nome === nome);
  const carregado = etapa("carregado");
  if (!carregado || !(carregado.bytesFixture > 0) || !carregado.canvas?.largura) {
    problemas.push("carregar: fixture/canvas sem evidência");
  }
  const selecionado = etapa("selecionado");
  if (!selecionado?.raycast || !Number.isInteger(selecionado.raycast.localId)) {
    problemas.push("selecionar: raycast não atingiu elemento");
  }
  if (selecionado?.destacados !== 1 || !Number.isInteger(selecionado?.localIdParede)) {
    problemas.push("selecionar: destaque por GlobalId não resolveu 1 elemento");
  }
  if (
    !selecionado?.dadosParede?.temGlobalId ||
    !selecionado?.dadosParede?.temNomeParede ||
    !selecionado?.dadosParede?.temPsetWallCommon
  ) {
    problemas.push("selecionar: dados do elemento sem GlobalId/nome/Pset esperados");
  }
  const navegado = etapa("navegado");
  if (!(navegado?.deslocamento > 0.1)) {
    problemas.push("navegar: câmera não se deslocou");
  }
  const renderizado = etapa("renderizado");
  if (!renderizado?.webgl || !(renderizado.pixelsNaoFundo > 50)) {
    problemas.push("renderizar: canvas sem geometria visível nos pixels");
  }
  // VTX-152: desempenho 3D e diff visual em escala sintética (2 mil e
  // 10 mil paredes). Fail-closed em evidência, não em fluidez de GPU: o
  // CI renderiza por software, então o teto de p95 só reprova travamento.
  const desempenho = etapa("desempenho-diff-visual");
  const escalas = desempenho?.escalas;
  if (!Array.isArray(escalas) || escalas.length !== 2) {
    problemas.push("desempenho VTX-152: escalas sintéticas ausentes");
  } else {
    for (const escala of escalas) {
      const rotulo = `desempenho VTX-152 (${escala?.total} paredes)`;
      if (!(escala?.bytesIfc > 0) || !(escala?.carregarMs > 0)) {
        problemas.push(`${rotulo}: carga sem evidência`);
      }
      for (const categoria of ["alterados", "adicionados", "removidos"]) {
        if (
          !Number.isInteger(escala?.esperados?.[categoria]) ||
          escala.esperados[categoria] <= 0 ||
          escala?.destacados?.[categoria] !== escala.esperados[categoria]
        ) {
          problemas.push(
            `${rotulo}: diff visual ${categoria} destacou ` +
              `${escala?.destacados?.[categoria]} de ${escala?.esperados?.[categoria]}`,
          );
        }
      }
      if (!(escala?.quadros?.quadros >= 30) || !(escala?.quadros?.p95Ms > 0)) {
        problemas.push(`${rotulo}: quadros de órbita sem evidência`);
      } else if (escala.quadros.p95Ms > 1000) {
        problemas.push(
          `${rotulo}: p95 de quadro ${escala.quadros.p95Ms} ms indica travamento`,
        );
      }
      if (!(escala?.desenho?.triangulos > 0) || !(escala?.pixels?.coresDistintas >= 4)) {
        problemas.push(`${rotulo}: desenho/pixels do diff visual sem evidência`);
      }
    }
  }
  const { externas } = classificarRequisicoes(
    requisicoes.map((r) => r.url),
    origem,
  );
  if (externas.length) problemas.push(`requisições externas: ${externas.join(", ")}`);
  for (const caminho of ["/wasm/web-ifc.wasm", "/worker/worker.mjs"]) {
    const ok = requisicoes.some(
      (r) => r.url === `${origem}${caminho}` && r.status === 200,
    );
    if (!ok) problemas.push(`${caminho} não foi servido do próprio domínio (HTTP 200)`);
  }
  const ruins = requisicoes.filter((r) => r.status !== null && r.status !== 200);
  if (ruins.length) {
    problemas.push(
      `respostas não-200: ${ruins.map((r) => `${r.status} ${r.url}`).join(", ")}`,
    );
  }
  return problemas;
}

export function criarServidor(raiz = RAIZ) {
  const requisicoes = [];
  const servidor = createServer(async (req, res) => {
    const caminho = new URL(req.url, "http://127.0.0.1").pathname;
    const rota = ROTAS[caminho];
    if (!rota) {
      requisicoes.push({ caminho, status: 404 });
      res.writeHead(404).end("não encontrado");
      return;
    }
    try {
      const corpo = await readFile(resolve(raiz, rota[0]));
      requisicoes.push({ caminho, status: 200, bytes: corpo.byteLength });
      res.writeHead(200, { "content-type": rota[1] }).end(corpo);
    } catch {
      requisicoes.push({ caminho, status: 500 });
      res.writeHead(500).end("arquivo local ausente; rode npm run build");
    }
  });
  return { servidor, requisicoes };
}

async function esperar(condicao, rotulo, timeoutMs = TIMEOUT_MS) {
  const inicio = Date.now();
  for (;;) {
    const valor = await condicao();
    if (valor) return valor;
    if (Date.now() - inicio > timeoutMs) throw new Error(`timeout: ${rotulo}`);
    await new Promise((r) => setTimeout(r, 200));
  }
}

function conectarCdp(urlWs) {
  const ws = new WebSocket(urlWs);
  const pendentes = new Map();
  const ouvintes = new Map();
  let proximoId = 1;
  ws.addEventListener("message", (evento) => {
    const msg = JSON.parse(evento.data);
    if (msg.id && pendentes.has(msg.id)) {
      const { resolve: ok, reject } = pendentes.get(msg.id);
      pendentes.delete(msg.id);
      if (msg.error) reject(new Error(JSON.stringify(msg.error)));
      else ok(msg.result);
    } else if (msg.method && ouvintes.has(msg.method)) {
      for (const fn of ouvintes.get(msg.method)) fn(msg.params);
    }
  });
  return {
    pronto: new Promise((ok, reject) => {
      ws.addEventListener("open", ok, { once: true });
      ws.addEventListener("error", reject, { once: true });
    }),
    enviar(metodo, params = {}) {
      const id = proximoId++;
      ws.send(JSON.stringify({ id, method: metodo, params }));
      return new Promise((ok, reject) => pendentes.set(id, { resolve: ok, reject }));
    },
    ao(metodo, fn) {
      if (!ouvintes.has(metodo)) ouvintes.set(metodo, []);
      ouvintes.get(metodo).push(fn);
    },
    fechar: () => ws.close(),
  };
}

export async function executarE2e({ raiz = RAIZ, env = process.env } = {}) {
  for (const arquivo of ["dist/visualizador.js", "dist/public/wasm/web-ifc.wasm", "dist/public/worker/worker.mjs"]) {
    const info = await stat(resolve(raiz, arquivo)).catch(() => null);
    if (!info?.isFile()) {
      throw new Error(`build ausente (${arquivo}); rode npm run build antes do e2e`);
    }
  }
  const chrome = await localizarChrome(env);
  if (!chrome) {
    throw new Error(
      "nenhum Chrome/Chromium encontrado (defina VTX_CHROME_BIN); harness não executado",
    );
  }
  const { servidor, requisicoes: servidas } = criarServidor(raiz);
  await new Promise((ok) => servidor.listen(0, "127.0.0.1", ok));
  const origem = `http://127.0.0.1:${servidor.address().port}`;
  const perfil = await mkdtemp(join(tmpdir(), "vtx144-chrome-"));
  const processo = spawn(
    chrome,
    [
      "--headless=new",
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--use-angle=swiftshader",
      "--window-size=900,700",
      "--remote-debugging-port=0",
      `--user-data-dir=${perfil}`,
      "about:blank",
    ],
    { stdio: ["ignore", "ignore", "pipe"] },
  );
  let stderr = "";
  processo.stderr.on("data", (d) => (stderr += d));
  const rede = new Map();
  const errosConsole = [];
  let cdp;
  try {
    const porta = await esperar(() => {
      if (processo.exitCode !== null) {
        throw new Error(
          `Chrome headless encerrou (código ${processo.exitCode}): ${stderr.trim().split("\n").at(-1) || "sem stderr"}`,
        );
      }
      const m = stderr.match(/DevTools listening on ws:\/\/127\.0\.0\.1:(\d+)\//);
      return m && Number(m[1]);
    }, "Chrome headless não abriu a porta DevTools", 30_000);
    const alvos = await esperar(async () => {
      const lista = await fetch(`http://127.0.0.1:${porta}/json/list`)
        .then((r) => r.json())
        .catch(() => []);
      return lista.find((a) => a.type === "page" && a.webSocketDebuggerUrl);
    }, "alvo de página do Chrome", 30_000);
    cdp = conectarCdp(alvos.webSocketDebuggerUrl);
    await cdp.pronto;
    cdp.ao("Network.requestWillBeSent", ({ requestId, request }) => {
      rede.set(requestId, { url: request.url, status: null });
    });
    cdp.ao("Network.responseReceived", ({ requestId, response }) => {
      const item = rede.get(requestId) || { url: response.url };
      item.status = response.status;
      rede.set(requestId, item);
    });
    cdp.ao("Runtime.exceptionThrown", ({ exceptionDetails }) => {
      errosConsole.push(exceptionDetails?.text || "exceção na página");
    });
    await cdp.enviar("Network.enable");
    await cdp.enviar("Page.enable");
    await cdp.enviar("Runtime.enable");
    await cdp.enviar("Page.navigate", { url: `${origem}/` });
    const resultado = await esperar(async () => {
      const { result } = await cdp.enviar("Runtime.evaluate", {
        expression: "window.__VTX144__ && window.__VTX144__.concluido ? window.__VTX144__ : null",
        returnByValue: true,
      });
      return result?.value || null;
    }, "página do harness concluir");
    // O script do Worker pode não emitir responseReceived na sessão da
    // página; o log do servidor local é a fonte do status das rotas locais.
    const requisicoes = [...rede.values()].map((r) =>
      r.status === null
        ? { ...r, status: servidas.find((x) => `${origem}${x.caminho}` === r.url)?.status ?? null }
        : r,
    );
    const problemas = validarResultado(resultado, requisicoes, origem);
    if (errosConsole.length) problemas.push(`exceções na página: ${errosConsole.join("; ")}`);
    return { chrome, origem, resultado, requisicoes, servidas, problemas };
  } finally {
    cdp?.fechar();
    processo.kill("SIGKILL");
    servidor.close();
    await rm(perfil, { recursive: true, force: true }).catch(() => {});
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  executarE2e()
    .then(({ chrome, resultado, requisicoes, problemas }) => {
      console.log(JSON.stringify({ chrome, resultado, requisicoes }, null, 2));
      if (problemas.length) {
        console.error(`E2E VTX-144 REPROVADO:\n- ${problemas.join("\n- ")}`);
        process.exitCode = 1;
      } else {
        console.log(
          "E2E VTX-144 OK: carregar/selecionar/navegar/renderizar no navegador, " +
            "WASM/Worker do próprio domínio e nenhuma requisição externa.",
        );
      }
    })
    .catch((erro) => {
      console.error(`E2E VTX-144 NÃO EXECUTADO: ${erro.message}`);
      process.exitCode = 1;
    });
}
