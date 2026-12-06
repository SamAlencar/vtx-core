import { beforeAll, describe, expect, it } from "vitest";
import { criarAppPadrao, type ExtraAppPadrao } from "../src/app-padrao.ts";
import { autenticado, criarEmissor, USUARIO_A } from "./apoio-auth.ts";

const BASE = "http://api.teste";

// Todas as chamadas como o usuário A (a autenticação tem testes próprios em auth.test.ts).
let emissor: Awaited<ReturnType<typeof criarEmissor>>;
let tokenA: Record<string, string>;
beforeAll(async () => {
  emissor = await criarEmissor();
  tokenA = await emissor.bearer(USUARIO_A);
});
const appA = (extra: Partial<ExtraAppPadrao> = {}) => autenticado(criarAppPadrao({ autenticar: emissor.autenticar, ...extra }), tokenA);

function postItem(app: ReturnType<typeof appA>, corpo: unknown, headers: Record<string, string> = {}) {
  return app.fetch(
    new Request(`${BASE}/v1/itens`, {
      method: "POST",
      headers: { "content-type": "application/json", ...headers },
      body: typeof corpo === "string" ? corpo : JSON.stringify(corpo),
    }),
  );
}

describe("itens", () => {
  it("cria com 201 e Location, aparando o nome", async () => {
    const app = appA();
    const r = await postItem(app, { nome: "  Pedido de teste  ", extra: "ignorado" });
    expect(r.status).toBe(201);
    const item = await r.json();
    expect(item.nome).toBe("Pedido de teste");
    expect(item).not.toHaveProperty("extra");
    expect(r.headers.get("location")).toBe(`/v1/itens/${item.id}`);
    const lido = await app.fetch(new Request(`${BASE}/v1/itens/${item.id}`));
    expect(lido.status).toBe(200);
    expect(await lido.json()).toEqual(item);
  });

  it("422 em Problem Details com erro por campo", async () => {
    const r = await postItem(appA(), { nome: "ab" });
    expect(r.status).toBe(422);
    expect(r.headers.get("content-type")).toBe("application/problem+json");
    const p = await r.json();
    expect(p.status).toBe(422);
    expect(p.errors).toContainEqual(expect.objectContaining({ local: "corpo", campo: "nome" }));
    expect(JSON.stringify(p)).not.toMatch(/at .*\.ts/);
  });

  it("400 para JSON malformado, 415 sem JSON e 413 acima do limite", async () => {
    const app = appA();
    expect((await postItem(app, "{nome:")).status).toBe(400);
    const semTipo = await app.fetch(new Request(`${BASE}/v1/itens`, { method: "POST", body: "nome=x" }));
    expect(semTipo.status).toBe(415);
    const grande = await postItem(app, { nome: "x".repeat(70 * 1024) });
    expect(grande.status).toBe(413);
  });

  it("404 para id inexistente e id mal formado vira 422", async () => {
    const app = appA();
    expect((await app.fetch(new Request(`${BASE}/v1/itens/0b1c2d3e-0000-4000-8000-000000000000`))).status).toBe(404);
    expect((await app.fetch(new Request(`${BASE}/v1/itens/nao-e-uuid`))).status).toBe(422);
  });

  it("404 para rota inexistente e 405 com Allow para método errado", async () => {
    const app = appA();
    expect((await app.fetch(new Request(`${BASE}/v1/nada`))).status).toBe(404);
    const r = await app.fetch(new Request(`${BASE}/v1/saude`, { method: "DELETE" }));
    expect(r.status).toBe(405);
    expect(r.headers.get("allow")).toBe("GET");
  });

  it("Idempotency-Key: repetição devolve o mesmo item; corpo diferente dá 409", async () => {
    const app = appA();
    const chave = { "idempotency-key": "pedido-123" };
    const a = await postItem(app, { nome: "Primeiro" }, chave);
    const b = await postItem(app, { nome: "Primeiro" }, chave);
    expect(a.status).toBe(201);
    expect(b.status).toBe(200);
    expect((await b.json()).id).toBe((await a.json()).id);
    expect((await postItem(app, { nome: "Outro nome" }, chave)).status).toBe(409);
    const lista = await (await app.fetch(new Request(`${BASE}/v1/itens`))).json();
    expect(lista.itens).toHaveLength(1);
  });

  it("lista paginada por cursor com limite máximo", async () => {
    const app = appA();
    for (const n of ["Item um", "Item dois", "Item três"]) await postItem(app, { nome: n });
    const p1 = await (await app.fetch(new Request(`${BASE}/v1/itens?limite=2`))).json();
    expect(p1.itens.map((i: { nome: string }) => i.nome)).toEqual(["Item um", "Item dois"]);
    expect(p1.proximoCursor).toEqual(expect.any(String));
    const p2 = await (await app.fetch(new Request(`${BASE}/v1/itens?limite=2&cursor=${p1.proximoCursor}`))).json();
    expect(p2.itens.map((i: { nome: string }) => i.nome)).toEqual(["Item três"]);
    expect(p2.proximoCursor).toBeNull();
    expect((await app.fetch(new Request(`${BASE}/v1/itens?limite=101`))).status).toBe(422);
    expect((await app.fetch(new Request(`${BASE}/v1/itens?cursor=lixo`))).status).toBe(422);
  });

  it("500 genérico com traceId, sem detalhe interno", async () => {
    const logs: unknown[] = [];
    const app = appA({
      log: (r) => logs.push(r),
      repositorio: {
        criar: async () => { throw new Error("segredo do banco"); },
        obter: async () => undefined,
        listar: async () => ({ itens: [], proximoCursor: null }),
      },
    });
    const r = await postItem(app, { nome: "Qualquer" });
    expect(r.status).toBe(500);
    const p = await r.json();
    expect(JSON.stringify(p)).not.toContain("segredo");
    expect(p.traceId).toEqual(expect.any(String));
    expect(logs).toContainEqual(expect.objectContaining({ traceId: p.traceId }));
  });
});
