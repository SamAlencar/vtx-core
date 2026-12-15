import { describe, expect, it } from "vitest";
import {
  iterarTextoSeguro,
  StreamingInterrompidoError,
} from "@/src/agentes/harness/streaming-seguro";

async function* fragmentos(...valores: string[]) {
  for (const valor of valores) yield valor;
}

describe("iterarTextoSeguro", () => {
  it("emite somente fragmentos textuais não vazios, preservando a ordem", async () => {
    const recebido: string[] = [];
    for await (const parte of iterarTextoSeguro(fragmentos("A", "", "B"))) {
      recebido.push(parte);
    }
    expect(recebido).toEqual(["A", "B"]);
  });

  it("marca como incompleta a resposta cancelada depois da primeira emissão", async () => {
    const controlador = new AbortController();
    const fluxo = iterarTextoSeguro(fragmentos("parcial", "não deve sair"), controlador.signal);
    expect(await fluxo.next()).toEqual({ value: "parcial", done: false });
    controlador.abort();
    await expect(fluxo.next()).rejects.toMatchObject({
      name: "StreamingInterrompidoError",
      chunksEmitidos: 1,
    });
  });

  it("não reinicia nem concatena conteúdo depois de cancelamento anterior à primeira emissão", async () => {
    const controlador = new AbortController();
    controlador.abort();
    const fluxo = iterarTextoSeguro(fragmentos("não emitir"), controlador.signal);
    await expect(fluxo.next()).rejects.toBeInstanceOf(StreamingInterrompidoError);
  });

  it("rejeita valores que não sejam texto em tempo de execução", async () => {
    const fonte = fragmentos("ok", 42 as unknown as string);
    const fluxo = iterarTextoSeguro(fonte);
    expect(await fluxo.next()).toEqual({ value: "ok", done: false });
    await expect(fluxo.next()).rejects.toThrow("somente fragmentos de texto");
  });
});
