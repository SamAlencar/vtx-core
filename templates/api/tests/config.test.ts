// VTX-202 recorte 2: o servidor não sobe com configuração que abriria a API.
import { describe, expect, it } from "vitest";
import { ErroConfig, lerConfig } from "../src/config.ts";

const URL_OK = { SUPABASE_URL: "https://projeto-teste.supabase.co" };

describe("configuração do servidor", () => {
  it("com SUPABASE_URL: auth ligada, limite padrão 120 por minuto", () => {
    const c = lerConfig(URL_OK);
    expect(c.authDesativada).toBe(false);
    expect(c.limite).toEqual({ maximo: 120, janelaMs: 60_000 });
    expect(c.cors).toBeUndefined();
  });

  it("sem SUPABASE_URL nem AUTH_DESATIVADA: recusa", () => {
    expect(() => lerConfig({})).toThrow(ErroConfig);
  });

  it.each(["abc", "0", "-5", "1.5", "10 "])("LIMITE_POR_MINUTO=%j: recusa em vez de desligar o limite", (valor) => {
    expect(() => lerConfig({ ...URL_OK, LIMITE_POR_MINUTO: valor })).toThrow(/LIMITE_POR_MINUTO/);
  });

  it("AUTH_DESATIVADA=1 só em loopback e fora de produção", () => {
    expect(lerConfig({ AUTH_DESATIVADA: "1" }).authDesativada).toBe(true);
    expect(lerConfig({ AUTH_DESATIVADA: "1", HOST: "::1" }).authDesativada).toBe(true);
    expect(() => lerConfig({ AUTH_DESATIVADA: "1", HOST: "0.0.0.0" })).toThrow(ErroConfig);
    expect(() => lerConfig({ AUTH_DESATIVADA: "1", NODE_ENV: "production" })).toThrow(ErroConfig);
  });

  it("CORS_ORIGENS separado por vírgula", () => {
    expect(lerConfig({ ...URL_OK, CORS_ORIGENS: "https://a.com, https://b.com," }).cors).toEqual({ origens: ["https://a.com", "https://b.com"] });
  });
});
