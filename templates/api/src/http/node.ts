// Adaptador node:http -> fetch handler. Nenhuma falha aqui pode derrubar o
// processo: método que o `Request` recusa (TRACE, CONNECT, TRACK) vira 405 e
// qualquer outra exceção (inclusive cliente que desconecta no meio) vira 500
// genérico com traceId. Rejeição não tratada no callback do createServer
// encerraria o Node.
import { randomUUID } from "node:crypto";
import type { IncomingMessage, ServerResponse } from "node:http";
import { Readable } from "node:stream";
import { paraResponse, problema, TIPO_PROBLEMA } from "./problema.ts";

type AppFetch = { fetch(req: Request): Promise<Response> };
type Log = (registro: Record<string, unknown>) => void;

/** Métodos que o fetch handler aceita; vão no Allow do 405. */
export const METODOS_ACEITOS = "GET, HEAD, POST, PUT, PATCH, DELETE, OPTIONS";

async function enviar(res: ServerResponse, resposta: Response): Promise<void> {
  const corpo = Buffer.from(await resposta.arrayBuffer());
  res.writeHead(resposta.status, Object.fromEntries(resposta.headers));
  res.end(corpo);
}

function montarRequest(req: IncomingMessage): Request {
  const headers = new Headers();
  for (let i = 0; i < req.rawHeaders.length; i += 2) headers.append(req.rawHeaders[i] ?? "", req.rawHeaders[i + 1] ?? "");
  const temCorpo = req.method !== "GET" && req.method !== "HEAD";
  // Base fixa: o Host do cliente não entra na URL (só o caminho importa).
  return new Request(new URL(req.url ?? "/", "http://localhost"), {
    method: req.method ?? "GET",
    headers,
    ...(temCorpo && { body: Readable.toWeb(req) as ReadableStream, duplex: "half" }),
  });
}

export function criarHandlerNode(app: AppFetch, log: Log = (r) => console.error(JSON.stringify(r))) {
  return async (req: IncomingMessage, res: ServerResponse): Promise<void> => {
    try {
      let request: Request;
      try {
        request = montarRequest(req);
      } catch (err) {
        if (err instanceof TypeError && /method/i.test(err.message)) {
          req.resume(); // descarta o corpo, se houver
          const r = problema(405, "Método não permitido");
          await enviar(res, paraResponse({ ...r, headers: { "content-type": TIPO_PROBLEMA, allow: METODOS_ACEITOS } }));
          return;
        }
        throw err;
      }
      await enviar(res, await app.fetch(request));
    } catch (err) {
      const traceId = randomUUID();
      // Só a mensagem e o traceId; nunca o corpo da requisição.
      log({ nivel: "erro", msg: "erro no servidor", origem: "servidor", trace_id: traceId, traceId, metodo: req.method, erro: err instanceof Error ? err.message : String(err) });
      try {
        if (!res.headersSent) {
          await enviar(res, paraResponse(problema(500, "Erro interno", { traceId })));
        } else {
          res.destroy();
        }
      } catch {
        res.destroy();
      }
    }
  };
}
