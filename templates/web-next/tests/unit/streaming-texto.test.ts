import { describe, expect, it } from "vitest";
import {
  StreamingInterrompidoError,
  transmitirTextoAgente,
} from "@/src/agentes/harness";
import { modeloFalsoTextoStream } from "@/src/agentes/harness/modelo-falso";

async function coletar(fonte: AsyncIterable<string>): Promise<string[]> {
  const fragmentos: string[] = [];
  for await (const fragmento of fonte) fragmentos.push(fragmento);
  return fragmentos;
}

describe("transmitirTextoAgente", () => {
  it("entrega os fragmentos em ordem, sem tools nem efeitos", async () => {
    const fragmentos = await coletar(
      transmitirTextoAgente({
        objetivo: "resuma",
        modelo: modeloFalsoTextoStream(["Olá", ", ", "mundo", "!"]),
        timeoutMs: 2000,
      }),
    );
    expect(fragmentos).toEqual(["Olá", ", ", "mundo", "!"]);
  });

  it("falha no meio encerra como incompleta, sem reiniciar nem concatenar fallback", async () => {
    const recebidos: string[] = [];
    await expect(async () => {
      for await (const fragmento of transmitirTextoAgente({
        objetivo: "resuma",
        modelo: modeloFalsoTextoStream(["parcial"], { erroAposFragmentos: true }),
        timeoutMs: 2000,
      })) {
        recebidos.push(fragmento);
      }
    }).rejects.toBeInstanceOf(StreamingInterrompidoError);
    expect(recebidos).toEqual(["parcial"]);
  });

  it("cancelamento externo interrompe com a contagem emitida", async () => {
    const controlador = new AbortController();
    const iterador = transmitirTextoAgente({
      objetivo: "resuma",
      modelo: modeloFalsoTextoStream(["a", "b", "c"]),
      timeoutMs: 2000,
      signal: controlador.signal,
    })[Symbol.asyncIterator]();
    const primeiro = await iterador.next();
    expect(primeiro).toEqual({ done: false, value: "a" });
    controlador.abort();
    await expect(iterador.next()).rejects.toBeInstanceOf(
      StreamingInterrompidoError,
    );
  });

  it("aceita maxTokensSaida válido como teto de saída", async () => {
    const fragmentos = await coletar(
      transmitirTextoAgente({
        objetivo: "resuma",
        modelo: modeloFalsoTextoStream(["ok"]),
        timeoutMs: 2000,
        maxTokensSaida: 800,
      }),
    );
    expect(fragmentos).toEqual(["ok"]);
  });

  it.each([
    [{ timeoutMs: Number.NaN }, "timeoutMs"],
    [{ timeoutMs: Number.POSITIVE_INFINITY }, "timeoutMs"],
    [{ timeoutMs: 0 }, "timeoutMs"],
    [{ timeoutMs: 1.5 }, "timeoutMs"],
    [{ timeoutMs: 2_147_483_648 }, "timeoutMs"],
    [{ timeoutMs: "2000" }, "timeoutMs"],
    [{ maxTokensSaida: 0 }, "maxTokensSaida"],
    [{ maxTokensSaida: 1.5 }, "maxTokensSaida"],
    [{ objetivo: "   " }, "objetivo"],
    [{ objetivo: 42 }, "objetivo"],
    [{ sistema: 42 }, "sistema"],
    [{ modelo: undefined }, "modelo"],
    [{ signal: { aborted: "false" } }, "signal"],
  ] as const)("rejeita pedido fora do contrato antes de chamar o modelo", async (extra, campo) => {
    await expect(
      coletar(
        transmitirTextoAgente({
          objetivo: "resuma",
          modelo: modeloFalsoTextoStream(["não emitir"]),
          timeoutMs: 2000,
          ...extra,
        } as never),
      ),
    ).rejects.toMatchObject({ codigo: "PARAMETRO_INVALIDO", campo });
  });
});
