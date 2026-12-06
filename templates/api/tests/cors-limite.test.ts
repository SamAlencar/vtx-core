// VTX-202 recorte 2: CORS só para origens permitidas e rate limit por usuário.
import { beforeAll, describe, expect, it } from "vitest";
import { criarAppPadrao } from "../src/app-padrao.ts";
import { criarEmissor, USUARIO_A, USUARIO_B } from "./apoio-auth.ts";

const BASE = "http://api.teste";
const PERMITIDA = "https://app.cliente.com.br";
let emissor: Awaited<ReturnType<typeof criarEmissor>>;
beforeAll(async () => {
  emissor = await criarEmissor();
});

const preflight = (origem: string) =>
  new Request(`${BASE}/v1/itens`, {
    method: "OPTIONS",
    headers: { origin: origem, "access-control-request-method": "POST", "access-control-request-headers": "authorization, content-type" },
  });

describe("CORS", () => {
  it("preflight de origem permitida: 204 com eco exato, métodos, cabeçalhos e Vary", async () => {
    const app = criarAppPadrao({ autenticar: emissor.autenticar, cors: { origens: [PERMITIDA] } });
    const r = await app.fetch(preflight(PERMITIDA));
    expect(r.status).toBe(204);
    expect(r.headers.get("access-control-allow-origin")).toBe(PERMITIDA);
    expect(r.headers.get("access-control-allow-methods")).toContain("POST");
    expect(r.headers.get("access-control-allow-headers")).toContain("authorization");
    expect(r.headers.get("vary")).toContain("Origin");
  });

  it("preflight de origem fora da lista: 403 sem Access-Control-Allow-Origin", async () => {
    const app = criarAppPadrao({ autenticar: emissor.autenticar, cors: { origens: [PERMITIDA] } });
    const r = await app.fetch(preflight("https://malicioso.example"));
    expect(r.status).toBe(403);
    expect(r.headers.get("access-control-allow-origin")).toBeNull();
  });

  it("resposta comum leva o eco só para origem permitida, inclusive em erro", async () => {
    const app = criarAppPadrao({ autenticar: emissor.autenticar, cors: { origens: [PERMITIDA] } });
    const ok = await app.fetch(new Request(`${BASE}/v1/saude`, { headers: { origin: PERMITIDA } }));
    expect(ok.headers.get("access-control-allow-origin")).toBe(PERMITIDA);
    expect(ok.headers.get("vary")).toContain("Origin");
    const erro = await app.fetch(new Request(`${BASE}/v1/itens`, { headers: { origin: PERMITIDA } }));
    expect(erro.status).toBe(401);
    expect(erro.headers.get("access-control-allow-origin")).toBe(PERMITIDA);
    const outra = await app.fetch(new Request(`${BASE}/v1/saude`, { headers: { origin: "https://outro.example" } }));
    expect(outra.headers.get("access-control-allow-origin")).toBeNull();
  });
});

describe("rate limit", () => {
  it("429 com Retry-After para quem estourou; outro usuário segue; a janela renova", async () => {
    let agora = 1_000_000;
    const app = criarAppPadrao({ autenticar: emissor.autenticar, limite: { maximo: 2, janelaMs: 60_000, agora: () => agora } });
    const a = await emissor.bearer(USUARIO_A);
    const ler = (h: Record<string, string>) => app.fetch(new Request(`${BASE}/v1/itens`, { headers: h }));
    expect((await ler(a)).status).toBe(200);
    expect((await ler(a)).status).toBe(200);
    const estourou = await ler(a);
    expect(estourou.status).toBe(429);
    expect(Number(estourou.headers.get("retry-after"))).toBeGreaterThan(0);
    expect(estourou.headers.get("content-type")).toBe("application/problem+json");
    expect((await ler(await emissor.bearer(USUARIO_B))).status).toBe(200);
    agora += 60_000;
    expect((await ler(a)).status).toBe(200);
  });
});
