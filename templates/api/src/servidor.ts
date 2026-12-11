// Servidor Node (node:http) para o fetch handler. Uso: npm run dev | npm start.
import { createServer } from "node:http";
import { criarAppPadrao } from "./app-padrao.ts";
import { ErroConfig, lerConfig, type Config } from "./config.ts";
import { criarHandlerNode } from "./http/node.ts";
import { RepositorioItensPostgres } from "./itens/repositorio-postgres.ts";
import { criarLogger, logPino } from "./log.ts";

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

const { autenticar, cors, limite, porta, host, databaseUrl } = config;
const log = logPino(criarLogger(process.env));
const repositorio = databaseUrl ? RepositorioItensPostgres.conectar(databaseUrl, log) : undefined;
if (!repositorio) log({ nivel: "info", msg: "DATABASE_URL ausente: itens ficam em memória e somem ao reiniciar" });
const app = criarAppPadrao({ autenticar, limite, log, ...(cors && { cors }), ...(repositorio && { repositorio }) });

// O handler trata toda exceção (405 para TRACE/CONNECT, 500 com traceId).
const servidor = createServer(criarHandlerNode(app, log));

servidor.listen(porta, host, () => log({ nivel: "info", msg: `API em http://${host}:${porta} (OpenAPI em /openapi.json)` }));
process.on("SIGTERM", () => servidor.close(() => void repositorio?.fechar()));
