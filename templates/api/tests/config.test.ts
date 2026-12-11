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

// VTX-202 recorte 3: DATABASE_URL e LOG_LEVEL.
describe("configuração do banco e do log (recorte 3)", () => {
  it("DATABASE_URL postgres é aceita; ausente = memória", () => {
    expect(lerConfig({ ...URL_OK, DATABASE_URL: "postgresql://api_app@localhost:5432/app" }).databaseUrl).toBe("postgresql://api_app@localhost:5432/app");
    expect(lerConfig(URL_OK).databaseUrl).toBeUndefined();
  });

  it.each(["mysql://u:senha@h/db", "nao-e-url"])("DATABASE_URL=%j: recusa sem repetir a URL", (valor) => {
    expect(() => lerConfig({ ...URL_OK, DATABASE_URL: valor })).toThrow(/DATABASE_URL/);
    try {
      lerConfig({ ...URL_OK, DATABASE_URL: valor });
    } catch (e) {
      expect((e as Error).message).not.toContain("senha");
    }
  });

  it("LOG_LEVEL válido passa; inválido recusa", () => {
    expect(lerConfig({ ...URL_OK, LOG_LEVEL: "debug" }).logLevel).toBe("debug");
    expect(() => lerConfig({ ...URL_OK, LOG_LEVEL: "verbose" })).toThrow(/LOG_LEVEL/);
  });
});
