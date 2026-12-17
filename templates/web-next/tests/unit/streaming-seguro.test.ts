import { describe, expect, it, vi } from "vitest";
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

  it("interrompe a espera por um próximo fragmento pendente e solicita return à fonte", async () => {
    const controlador = new AbortController();
    let chamadasNext = 0;
    const retorno = vi.fn(async () => ({ done: true as const, value: undefined }));
    const fonte: AsyncIterable<string> = {
      [Symbol.asyncIterator]: () => ({
        next: () => {
          chamadasNext += 1;
          if (chamadasNext === 1) {
            return Promise.resolve({ done: false as const, value: "parcial" });
          }
          return new Promise<IteratorResult<string>>(() => undefined);
        },
        return: retorno,
      }),
    };
    const fluxo = iterarTextoSeguro(fonte, controlador.signal);

    expect(await fluxo.next()).toEqual({ value: "parcial", done: false });
    const proximoPendente = fluxo.next();
    controlador.abort();

    await expect(proximoPendente).rejects.toMatchObject({
      name: "StreamingInterrompidoError",
      chunksEmitidos: 1,
    });
    expect(retorno).toHaveBeenCalledTimes(1);
  });

  it("rejeita valores que não sejam texto antes da primeira emissão", async () => {
    const fluxo = iterarTextoSeguro(fragmentos(42 as unknown as string));
    await expect(fluxo.next()).rejects.toThrow("somente fragmentos de texto");
  });

  it("fragmento não textual depois da emissão encerra como incompleta", async () => {
    const fonte = fragmentos("ok", 42 as unknown as string);
    const fluxo = iterarTextoSeguro(fonte);
    expect(await fluxo.next()).toEqual({ value: "ok", done: false });
    await expect(fluxo.next()).rejects.toMatchObject({
      name: "StreamingInterrompidoError",
      chunksEmitidos: 1,
    });
  });

  it("erro da fonte depois da emissão não vaza a mensagem e marca incompleta", async () => {
    async function* fonteComErro() {
      yield "parcial";
      throw new Error("detalhe interno sintético do provedor");
    }
    const fluxo = iterarTextoSeguro(fonteComErro());
    expect(await fluxo.next()).toEqual({ value: "parcial", done: false });
    const erro = await fluxo.next().catch((e: unknown) => e);
    expect(erro).toBeInstanceOf(StreamingInterrompidoError);
    expect(String(erro)).not.toContain("detalhe interno");
  });

  it("erro da fonte antes da emissão vira falha genérica sem eco", async () => {
    async function* fonteComErro() {
      throw new Error("detalhe interno sintético do provedor");
    }
    const erro = await iterarTextoSeguro(fonteComErro())
      .next()
      .catch((e: unknown) => e);
    expect(erro).toBeInstanceOf(Error);
    expect(String(erro)).toContain("Falha ao ler o fluxo de streaming");
    expect(String(erro)).not.toContain("detalhe interno");
  });

  it("done não booleano não encerra o fluxo como completo", async () => {
    const fonte = {
      [Symbol.asyncIterator]: () => ({
        next: async () => ({ done: "false", value: "não emitir" }),
      }),
    } as unknown as AsyncIterable<string>;
    await expect(iterarTextoSeguro(fonte).next()).rejects.toThrow(
      "resultado inválido",
    );
  });

  it("rejeita fonte e signal fora do contrato em runtime", async () => {
    await expect(
      iterarTextoSeguro(null as never).next(),
    ).rejects.toThrow("AsyncIterable válido");
    await expect(
      iterarTextoSeguro(fragmentos("a"), { aborted: "false" } as never).next(),
    ).rejects.toThrow("AbortSignal válido");
  });

  it("getter de done/value que lança depois da emissão não vaza a mensagem", async () => {
    const segredo = "detalhe interno sintético do provedor";
    for (const resultado of [
      { done: false, get value(): string { throw new Error(segredo); } },
      { get done(): boolean { throw new Error(segredo); } },
    ]) {
      let chamadas = 0;
      const fonte = {
        [Symbol.asyncIterator]: () => ({
          next: async () =>
            chamadas++ === 0 ? { done: false, value: "parcial" } : resultado,
        }),
      } as unknown as AsyncIterable<string>;
      const fluxo = iterarTextoSeguro(fonte);
      expect(await fluxo.next()).toEqual({ value: "parcial", done: false });
      const erro = await fluxo.next().catch((e: unknown) => e);
      expect(erro).toBeInstanceOf(StreamingInterrompidoError);
      expect(String(erro)).not.toContain("detalhe interno");
    }
  });

  it("signal falso cujo método lança falha fechado sem eco nem travar", async () => {
    const segredo = "detalhe interno sintético do provedor";
    const adicionaLancando = {
      aborted: false,
      addEventListener: () => { throw new Error(segredo); },
      removeEventListener: () => undefined,
    } as unknown as AbortSignal;
    const erro = await iterarTextoSeguro(fragmentos("a"), adicionaLancando)
      .next()
      .catch((e: unknown) => e);
    expect(String(erro)).toContain("AbortSignal válido");
    expect(String(erro)).not.toContain("detalhe interno");

    const removeLancando = {
      aborted: false,
      addEventListener: () => undefined,
      removeEventListener: () => { throw new Error(segredo); },
    } as unknown as AbortSignal;
    const recebido: string[] = [];
    for await (const parte of iterarTextoSeguro(fragmentos("A", "B"), removeLancando)) {
      recebido.push(parte);
    }
    expect(recebido).toEqual(["A", "B"]);

    const getterLancando = {
      get aborted(): boolean { throw new Error(segredo); },
      addEventListener: () => undefined,
      removeEventListener: () => undefined,
    } as unknown as AbortSignal;
    await expect(
      iterarTextoSeguro(fragmentos("a"), getterLancando).next(),
    ).rejects.toThrow("AbortSignal válido");
  });
});
