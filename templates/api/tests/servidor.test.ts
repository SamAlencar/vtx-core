// VTX-202: o servidor Node não cai com método que o Request recusa nem com erro inesperado.
import { createServer, request, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { afterEach, describe, expect, it } from "vitest";
import { criarAppPadrao } from "../src/app-padrao.ts";
import { criarHandlerNode, METODOS_ACEITOS } from "../src/http/node.ts";

const abertos: Server[] = [];

async function subir(app: { fetch(req: Request): Promise<Response> }): Promise<number> {
  const servidor = createServer(criarHandlerNode(app, () => {}));
  abertos.push(servidor);
  await new Promise<void>((ok) => servidor.listen(0, "127.0.0.1", ok));
  return (servidor.address() as AddressInfo).port;
}

function enviar(porta: number, method: string, path = "/v1/saude") {
  return new Promise<{ status: number; headers: Record<string, unknown>; corpo: string }>((ok, falha) => {
    const req = request({ host: "127.0.0.1", port: porta, method, path }, (res) => {
      let corpo = "";
      res.setEncoding("utf8");
      res.on("data", (c: string) => (corpo += c));
      res.on("end", () => ok({ status: res.statusCode ?? 0, headers: res.headers, corpo }));
    });
    req.on("error", falha);
    req.end();
  });
}

afterEach(async () => {
  await Promise.all(abertos.splice(0).map((s) => new Promise((ok) => s.close(ok))));
});

describe("servidor Node", () => {
  it("TRACE responde 405 com Allow e o servidor continua respondendo", async () => {
    const porta = await subir(criarAppPadrao({ autenticar: async () => { throw new Error("sem auth neste teste"); } }));
    const trace = await enviar(porta, "TRACE");
    expect(trace.status).toBe(405);
    expect(trace.headers["allow"]).toBe(METODOS_ACEITOS);
    expect(trace.headers["content-type"]).toMatch(/application\/problem\+json/);
    const depois = await enviar(porta, "GET");
    expect(depois.status).toBe(200);
  });

  it("erro inesperado vira 500 genérico com traceId, sem derrubar o processo", async () => {
    let chamadas = 0;
    const porta = await subir({
      async fetch() {
        chamadas += 1;
        if (chamadas === 1) throw new Error("detalhe interno");
        return new Response("ok");
      },
    });
    const r = await enviar(porta, "GET");
    expect(r.status).toBe(500);
    const corpo = JSON.parse(r.corpo) as { title: string; traceId: string };
    expect(corpo.title).toBe("Erro interno");
    expect(corpo.traceId).toMatch(/^[0-9a-f-]{36}$/);
    expect(r.corpo).not.toContain("detalhe interno");
    expect((await enviar(porta, "GET")).status).toBe(200);
  });
});
