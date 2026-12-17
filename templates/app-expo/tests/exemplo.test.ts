import { describe, expect, it } from "vitest";

import { proximoContador, saudacao } from "../src/exemplo";

describe("exemplo sintético do template", () => {
  it("monta a saudação e trata nome vazio", () => {
    expect(saudacao(" Ana ")).toBe("Olá, Ana!");
    expect(saudacao("   ")).toBe("Olá!");
  });

  it("avança o contador e volta a zero no limite", () => {
    expect(proximoContador(0, 5)).toBe(1);
    expect(proximoContador(5, 5)).toBe(0);
  });

  it("recusa contador ou limite inválido", () => {
    expect(() => proximoContador(0.5, 5)).toThrow(RangeError);
    expect(() => proximoContador(0, -1)).toThrow(RangeError);
  });
});
