import { describe, expect, it } from "vitest";
import { rotearModelo } from "@/src/agentes/harness/roteamento";

const modelos = { pequeno: "modelo-pequeno", grande: "modelo-grande" };

describe("rotearModelo", () => {
  it("seleciona modelo pequeno para pedido estruturado curto com até uma tool", () => {
    expect(rotearModelo({ estruturado: true, tools: 1, caracteres: 3999 }, modelos)).toEqual({
      classe: "pequeno", modelo: "modelo-pequeno", maxTokens: 800, motivo: "pedido-estruturado-curto",
    });
  });

  it("usa o limite de caracteres como fronteira exclusiva", () => {
    expect(rotearModelo({ estruturado: true, tools: 0, caracteres: 4000 }, modelos).classe).toBe("grande");
  });

  it.each([
    [{ estruturado: false, tools: 0, caracteres: 20 }, "pedido-nao-estruturado"],
    [{ estruturado: true, tools: 2, caracteres: 20 }, "multiplas-tools"],
    [{ estruturado: true, tools: 0, caracteres: 20, contextoLongo: true }, "contexto-longo"],
    [{ estruturado: true, tools: 0, caracteres: 20, raciocinioMultietapas: true }, "raciocinio-multietapas"],
    [{ estruturado: true, tools: 0, caracteres: 20, saidaComplexa: true }, "saida-complexa"],
  ] as const)("usa classe grande em pedidos complexos", (pedido, motivo) => {
    expect(rotearModelo(pedido, modelos)).toMatchObject({ classe: "grande", modelo: "modelo-grande", motivo });
  });

  it("aceita limiares e orçamentos configuráveis", () => {
    expect(rotearModelo({ estruturado: true, tools: 0, caracteres: 500 }, modelos, { limiarCaracteres: 600, tokensPequeno: 300, tokensGrande: 2500 })).toMatchObject({ modelo: "modelo-pequeno", maxTokens: 300 });
    expect(rotearModelo({ estruturado: true, tools: 0, caracteres: 600 }, modelos, { limiarCaracteres: 600, tokensGrande: 2500 })).toMatchObject({ modelo: "modelo-grande", maxTokens: 2500 });
  });

  it.each([
    [{ estruturado: true, tools: -1, caracteres: 0 }, {}, "tools"],
    [{ estruturado: true, tools: 0, caracteres: 1.5 }, {}, "caracteres"],
    [{ estruturado: true, tools: 0, caracteres: 0 }, { limiarCaracteres: 0 }, "limiarCaracteres"],
    [{ estruturado: true, tools: 0, caracteres: 0 }, { tokensPequeno: -1 }, "tokensPequeno"],
  ] as const)("rejeita métricas/configuração inválidas", (pedido, config, campo) => {
    expect(() => rotearModelo(pedido, modelos, config)).toThrow(campo + " deve ser");
  });
});
