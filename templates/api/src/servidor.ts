// Servidor Node (node:http) para o fetch handler. Uso: npm run dev | npm start.
import { createServer } from "node:http";
import { criarAppPadrao } from "./app-padrao.ts";
import { autenticadorDesativado, criarAutenticadorSupabase, type Autenticador } from "./http/auth.ts";
import { criarHandlerNode } from "./http/node.ts";

function autenticadorDoAmbiente(): Autenticador {
  const url = process.env.SUPABASE_URL;
  if (url) return criarAutenticadorSupabase(url);
  if (process.env.AUTH_DESATIVADA === "1" && process.env.NODE_ENV !== "production") {
    console.warn("AVISO: AUTH_DESATIVADA=1, todo Bearer vira o usuário de desenvolvimento. Nunca use fora da máquina local.");
    return autenticadorDesativado;
  }
  // Falha fechada: sem emissor configurado, a API não sobe.
  console.error("Defina SUPABASE_URL (ou AUTH_DESATIVADA=1 só em desenvolvimento). Veja .env.example.");
  process.exit(1);
}

const origens = (process.env.CORS_ORIGENS ?? "").split(",").map((o) => o.trim()).filter(Boolean);
const app = criarAppPadrao({
  autenticar: autenticadorDoAmbiente(),
  ...(origens.length > 0 && { cors: { origens } }),
  limite: { maximo: Number(process.env.LIMITE_POR_MINUTO ?? 120), janelaMs: 60_000 },
});
const porta = Number(process.env.PORT ?? 3000);
const host = process.env.HOST ?? "127.0.0.1";

// O handler trata toda exceção (405 para TRACE/CONNECT, 500 com traceId).
const servidor = createServer(criarHandlerNode(app));

servidor.listen(porta, host, () => console.log(`API em http://${host}:${porta} (OpenAPI em /openapi.json)`));
process.on("SIGTERM", () => servidor.close());
