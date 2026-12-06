// VTX-202 recorte 2: JWT do Supabase (401/403) e isolamento por usuário.
import { beforeAll, describe, expect, it } from "vitest";
import { criarAppPadrao } from "../src/app-padrao.ts";
import { criarEmissor, USUARIO_A, USUARIO_B } from "./apoio-auth.ts";

const BASE = "http://api.teste";
let emissor: Awaited<ReturnType<typeof criarEmissor>>;
beforeAll(async () => {
  emissor = await criarEmissor();
});

const app = () => criarAppPadrao({ autenticar: emissor.autenticar });
const get = (a: ReturnType<typeof app>, caminho: string, headers: Record<string, string> = {}) =>
  a.fetch(new Request(`${BASE}${caminho}`, { headers }));
const post = (a: ReturnType<typeof app>, corpo: unknown, headers: Record<string, string>) =>
  a.fetch(new Request(`${BASE}/v1/itens`, { method: "POST", headers: { "content-type": "application/json", ...headers }, body: JSON.stringify(corpo) }));

describe("autenticação", () => {
  it("rotas públicas respondem sem token", async () => {
    const a = app();
    expect((await get(a, "/v1/saude")).status).toBe(200);
    expect((await get(a, "/openapi.json")).status).toBe(200);
  });

  it("sem token: 401 com WWW-Authenticate Bearer e Problem Details", async () => {
    const r = await get(app(), "/v1/itens");
    expect(r.status).toBe(401);
    expect(r.headers.get("www-authenticate")).toMatch(/^Bearer /);
    expect(r.headers.get("content-type")).toBe("application/problem+json");
  });

  it.each([
    ["sem o prefixo Bearer", async () => ({ authorization: await emissor.token(USUARIO_A) })],
    ["Bearer vazio", async () => ({ authorization: "Bearer " })],
    ["lixo no lugar do JWT", async () => ({ authorization: "Bearer nao.e.jwt" })],
    ["expirado", async () => emissor.bearer(USUARIO_A, { expiraEm: "-1m" })],
    ["de outro emissor", async () => emissor.bearer(USUARIO_A, { emissor: "https://outro.supabase.co/auth/v1" })],
    ["de outra audiência", async () => emissor.bearer(USUARIO_A, { audiencia: "anon" })],
    ["assinado por outra chave", async () => emissor.bearer(USUARIO_A, { outraChave: true })],
  ])("token %s: 401 invalid_token, nunca 500", async (_nome, headers) => {
    const r = await get(app(), "/v1/itens", await headers());
    expect(r.status).toBe(401);
    expect(r.headers.get("www-authenticate") ?? "").toMatch(/^Bearer /);
  });

  it("esquema em minúsculas (bearer) também vale", async () => {
    const token = await emissor.token(USUARIO_A);
    expect((await get(app(), "/v1/itens", { authorization: `bearer ${token}` })).status).toBe(200);
  });

  it("sessão anônima do Supabase (is_anonymous) recebe 403", async () => {
    const r = await get(app(), "/v1/itens", await emissor.bearer(USUARIO_A, { anonimo: true }));
    expect(r.status).toBe(403);
  });

  it("A não vê os itens de B: lista só os seus e GET do id de B dá 404", async () => {
    const a = app();
    const deA = await (await post(a, { nome: "Item de A" }, await emissor.bearer(USUARIO_A))).json();
    const deB = await (await post(a, { nome: "Item de B" }, await emissor.bearer(USUARIO_B))).json();
    const listaA = await (await get(a, "/v1/itens", await emissor.bearer(USUARIO_A))).json();
    expect(listaA.itens.map((i: { id: string }) => i.id)).toEqual([deA.id]);
    expect((await get(a, `/v1/itens/${deB.id}`, await emissor.bearer(USUARIO_A))).status).toBe(404);
    expect((await get(a, `/v1/itens/${deB.id}`, await emissor.bearer(USUARIO_B))).status).toBe(200);
  });

  it("a mesma Idempotency-Key de usuários diferentes não colide", async () => {
    const a = app();
    const chave = { "idempotency-key": "k-compartilhada" };
    expect((await post(a, { nome: "Pedido A" }, { ...chave, ...(await emissor.bearer(USUARIO_A)) })).status).toBe(201);
    expect((await post(a, { nome: "Pedido B" }, { ...chave, ...(await emissor.bearer(USUARIO_B)) })).status).toBe(201);
  });
});
