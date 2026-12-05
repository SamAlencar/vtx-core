// Servidor Node (node:http) para o fetch handler. Uso: npm run dev | npm start.
import { createServer } from "node:http";
import { criarAppPadrao } from "./app-padrao.ts";
import { criarHandlerNode } from "./http/node.ts";

const app = criarAppPadrao();
const porta = Number(process.env.PORT ?? 3000);
const host = process.env.HOST ?? "127.0.0.1";

// O handler trata toda exceção (405 para TRACE/CONNECT, 500 com traceId).
const servidor = createServer(criarHandlerNode(app));

servidor.listen(porta, host, () => console.log(`API em http://${host}:${porta} (OpenAPI em /openapi.json)`));
process.on("SIGTERM", () => servidor.close());
