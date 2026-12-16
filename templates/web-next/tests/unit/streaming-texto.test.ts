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
});
