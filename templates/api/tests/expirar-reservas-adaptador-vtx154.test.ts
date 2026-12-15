import { describe, expect, it, vi } from "vitest";
import {
  expirarReservasLote,
  LIMITE_MAXIMO_EXPIRACAO_RESERVAS,
  LIMITE_PADRAO_EXPIRACAO_RESERVAS,
  type DependenciasExpiracaoReservas,
} from "../src/armazenamento/expirar-reservas.ts";

function dependencias(data: unknown = 3, error: unknown | null = null): DependenciasExpiracaoReservas {
  return {
    rpc: vi.fn(async () => ({ data, error })),
  };
}

describe("adaptador server-side de expiração VTX-154", () => {
  it("usa o lote padrão e chama somente a RPC limitada", async () => {
    const deps = dependencias(7);
    await expect(expirarReservasLote(deps)).resolves.toBe(7);
    expect(deps.rpc).toHaveBeenCalledWith("vtx_storage_expirar_reservas_lote", {
      p_limite: LIMITE_PADRAO_EXPIRACAO_RESERVAS,
    });
  });

  it("aceita os limites mínimo e máximo e retorna zero sem tratar como erro", async () => {
    const minimo = dependencias(0);
    await expect(expirarReservasLote(minimo, 1)).resolves.toBe(0);
    const maximo = dependencias(LIMITE_MAXIMO_EXPIRACAO_RESERVAS);
    await expect(expirarReservasLote(maximo, LIMITE_MAXIMO_EXPIRACAO_RESERVAS))
      .resolves.toBe(LIMITE_MAXIMO_EXPIRACAO_RESERVAS);
  });

  it.each([0, -1, 1.5, Number.NaN, Number.POSITIVE_INFINITY, 1_001])(
    "recusa limite inválido (%s) antes de chamar a dependência",
    async (limite) => {
      const deps = dependencias();
      await expect(expirarReservasLote(deps, limite)).rejects.toThrow("inteiro entre 1 e 1000");
      expect(deps.rpc).not.toHaveBeenCalled();
    },
  );

  it.each([null, "resposta inesperada", 42, []])(
    "rejeita envelope RPC malformado (%s) com erro controlado",
    async (resposta) => {
      const deps = dependencias();
      vi.mocked(deps.rpc).mockResolvedValue(resposta as never);

      await expect(expirarReservasLote(deps)).rejects.toThrow("resposta inválida da RPC de expiração de reservas");
      expect(deps.rpc).toHaveBeenCalledTimes(1);
    },
  );

  it.each(["error", "data"] as const)(
    "normaliza falha ao ler a propriedade RPC %s",
    async (propriedade) => {
      const deps = dependencias();
      const resposta = Object.defineProperty({}, propriedade, {
        get() {
          throw new Error("detalhe interno simulado");
        },
      });
      vi.mocked(deps.rpc).mockResolvedValue(resposta as never);

      const erro = await expirarReservasLote(deps).catch((rejeicao: unknown) => rejeicao);
      expect(erro).toBeInstanceOf(Error);
      expect((erro as Error).message).toBe("resposta inválida da RPC de expiração de reservas");
      expect((erro as Error).message).not.toContain("detalhe interno simulado");
      expect(deps.rpc).toHaveBeenCalledTimes(1);
    },
  );

  it("normaliza erro retornado pela RPC sem expor detalhes do provedor", async () => {
    const deps = dependencias(null, { message: "detalhe interno simulado" });
    await expect(expirarReservasLote(deps)).rejects.toThrow("RPC de expiração de reservas indisponível");
  });

  it("normaliza rejeição da Promise da RPC sem expor a mensagem original", async () => {
    const deps = dependencias();
    vi.mocked(deps.rpc).mockRejectedValue(new Error("segredo interno do transporte"));
    const erro = await expirarReservasLote(deps).catch((rejeicao: unknown) => rejeicao);

    expect(erro).toBeInstanceOf(Error);
    expect((erro as Error).message).toBe("RPC de expiração de reservas indisponível");
    expect((erro as Error).message).not.toContain("segredo interno do transporte");
    expect(deps.rpc).toHaveBeenCalledTimes(1);
  });

  it.each([null, "2", -1, 1.2, 251, Number.MAX_SAFE_INTEGER])(
    "rejeita contagem inválida ou acima do limite (%s)",
    async (data) => {
      const deps = dependencias(data);
      await expect(expirarReservasLote(deps, 250)).rejects.toThrow("resposta inválida");
    },
  );

  it("não tenta novamente nem executa scheduler implicitamente", async () => {
    const deps = dependencias(1);
    await expirarReservasLote(deps);
    expect(deps.rpc).toHaveBeenCalledTimes(1);
  });
});
