// VTX-202 recorte 3: uma linha de log JSON (pino) por requisição, com trace_id,
// sem Authorization, corpo nem query string.
import { Writable } from "node:stream";
import { beforeAll, describe, expect, it } from "vitest";
import { criarAppPadrao } from "../src/app-padrao.ts";
import { criarLogger, logPino } from "../src/log.ts";
import { autenticado, criarEmissor, USUARIO_A } from "./apoio-auth.ts";

const BASE = "http://api.teste";

function capturar() {
  const linhas: string[] = [];
  const destino = new Writable({
    write(pedaco, _enc, cb) {
      linhas.push(String(pedaco));
      cb();
    },
  });
  return { linhas, log: logPino(criarLogger({ LOG_LEVEL: "info", NOME_DO_PROJETO: "teste" }, destino)), registros: () => linhas.map((l) => JSON.parse(l)) };
}

let emissor: Awaited<ReturnType<typeof criarEmissor>>;
let tokenA: Record<string, string>;
beforeAll(async () => {
  emissor = await criarEmissor();
  tokenA = await emissor.bearer(USUARIO_A);
});

describe("logs pino", () => {
  it("registra uma linha JSON por requisição com trace_id, status e user_ref", async () => {
    const c = capturar();
    const app = autenticado(criarAppPadrao({ autenticar: emissor.autenticar, log: c.log }), tokenA);
    const r = await app.fetch(new Request(`${BASE}/v1/itens?cursor=nao-deve-ir-ao-log`));
    // cursor inválido → 422; a query não vai ao log
    expect(r.status).toBe(422);
    const regs = c.registros();
    expect(regs).toHaveLength(1);
    const linha = regs[0];
    expect(linha).toMatchObject({ level: "info", msg: "requisicao", metodo: "GET", caminho: "/v1/itens", status: 422, service: "teste", user_ref: USUARIO_A });
    expect(linha.trace_id).toBe(r.headers.get("x-trace-id"));
    expect(typeof linha.duracao_ms).toBe("number");
    expect(linha.ts).toMatch(/^\d{4}-\d{2}-\d{2}T/);
    const tudo = c.linhas.join("");
    expect(tudo).not.toContain("nao-deve-ir-ao-log");
    expect(tudo).not.toContain(tokenA.authorization!.slice(7));
    expect(tudo.toLowerCase()).not.toContain("bearer");
  });

  it("500: a linha de erro leva o mesmo traceId da resposta e não o corpo", async () => {
    const c = capturar();
    const app = autenticado(
      criarAppPadrao({
        autenticar: emissor.autenticar,
        log: c.log,
        repositorio: {
          criar: async () => {
            throw new Error("falha no banco");
          },
          obter: async () => undefined,
          listar: async () => ({ itens: [], proximoCursor: null }),
        },
      }),
      tokenA,
    );
    const r = await app.fetch(
      new Request(`${BASE}/v1/itens`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ nome: "Corpo sigiloso" }) }),
    );
    expect(r.status).toBe(500);
    const p = await r.json();
    const regs = c.registros();
    expect(regs).toHaveLength(1);
    expect(regs[0]).toMatchObject({ level: "error", traceId: p.traceId, trace_id: p.traceId, status: 500, erro: "falha no banco" });
    expect(c.linhas.join("")).not.toContain("Corpo sigiloso");
  });

  it("reaproveita o trace-id do traceparent válido e ignora o inválido", async () => {
    const c = capturar();
    const app = criarAppPadrao({ autenticar: emissor.autenticar, log: c.log });
    const id = "4bf92f3577b34da6a3ce929d0e0e4736";
    const r = await app.fetch(new Request(`${BASE}/v1/saude`, { headers: { traceparent: `00-${id}-00f067aa0ba902b7-01` } }));
    expect(r.headers.get("x-trace-id")).toBe(id);
    const ruim = await app.fetch(new Request(`${BASE}/v1/saude`, { headers: { traceparent: "00-xyz-00f067aa0ba902b7-01" } }));
    expect(ruim.headers.get("x-trace-id")).toMatch(/^[0-9a-f-]{36}$/);
  });

  it("redige campos sensíveis, um nível abaixo e na raiz", () => {
    const c = capturar();
    c.log({ nivel: "info", msg: "x", req: { authorization: "Bearer abc", cookie: "s=1" }, usuario: { email: "a@b.c", cpf: "1" } });
    c.log({ nivel: "info", msg: "y", email: "raiz@b.c", cpf: "999", token: "tok-raiz", password: "pw-raiz" });
    const registros = c.registros();
    expect(registros).toHaveLength(2);
    expect(registros[0]).toMatchObject({
      req: { authorization: "[redigido]", cookie: "[redigido]" },
      usuario: { email: "[redigido]", cpf: "[redigido]" },
    });
    expect(registros[1]).toMatchObject({
      email: "[redigido]",
      cpf: "[redigido]",
      token: "[redigido]",
      password: "[redigido]",
    });
  });
});
