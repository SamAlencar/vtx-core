// Servidor Node (node:http) para o fetch handler. Uso: npm run dev | npm start.
import { createServer } from "node:http";
import { Readable } from "node:stream";
import { criarAppPadrao } from "./app-padrao.ts";

const app = criarAppPadrao();
const porta = Number(process.env.PORT ?? 3000);
const host = process.env.HOST ?? "127.0.0.1";

const servidor = createServer(async (req, res) => {
  const headers = new Headers();
  for (let i = 0; i < req.rawHeaders.length; i += 2) headers.append(req.rawHeaders[i] ?? "", req.rawHeaders[i + 1] ?? "");
  const temCorpo = req.method !== "GET" && req.method !== "HEAD";
  // Base fixa: o Host do cliente não entra na URL (só o caminho importa).
  const request = new Request(new URL(req.url ?? "/", "http://localhost"), {
    method: req.method ?? "GET",
    headers,
    ...(temCorpo && { body: Readable.toWeb(req) as ReadableStream, duplex: "half" }),
  });
  const resposta = await app.fetch(request);
  res.writeHead(resposta.status, Object.fromEntries(resposta.headers));
  res.end(Buffer.from(await resposta.arrayBuffer()));
});

servidor.listen(porta, host, () => console.log(`API em http://${host}:${porta} (OpenAPI em /openapi.json)`));
process.on("SIGTERM", () => servidor.close());
