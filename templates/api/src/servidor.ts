// Servidor Node (node:http) para o fetch handler. Uso: npm run dev | npm start.
import { createServer } from "node:http";
import { criarAppPadrao } from "./app-padrao.ts";
import { ErroConfig, lerConfig, type Config } from "./config.ts";
import { criarHandlerNode } from "./http/node.ts";

let config: Config;
try {
  config = lerConfig(process.env);
} catch (err) {
  if (!(err instanceof ErroConfig)) throw err;
  console.error(err.message);
  process.exit(1);
}
if (config.authDesativada) {
  console.warn("AVISO: AUTH_DESATIVADA=1, todo Bearer vira o usuário de desenvolvimento. Nunca use fora da máquina local.");
}

const { autenticar, cors, limite, porta, host } = config;
const app = criarAppPadrao({ autenticar, limite, ...(cors && { cors }) });

// O handler trata toda exceção (405 para TRACE/CONNECT, 500 com traceId).
const servidor = createServer(criarHandlerNode(app));

servidor.listen(porta, host, () => console.log(`API em http://${host}:${porta} (OpenAPI em /openapi.json)`));
process.on("SIGTERM", () => servidor.close());
