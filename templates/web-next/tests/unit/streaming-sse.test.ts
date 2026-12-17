import { describe, expect, it, vi } from "vitest";
import { criarRespostaSseTexto } from "@/src/agentes/harness/streaming-sse";

async function* fragmentos(...valores: string[]) {
  for (const valor of valores) yield valor;
}

describe("criarRespostaSseTexto", () => {
  it("serializa fragmentos como eventos SSE sem alterar texto ou ordem", async () => {
    const resposta = criarRespostaSseTexto(fragmentos("A", "", "linha\ncom quebra", "B"));

    expect(resposta.status).toBe(200);
    expect(resposta.headers.get("content-type")).toBe("text/event-stream; charset=utf-8");
    expect(resposta.headers.get("cache-control")).toBe("no-cache, no-transform");
    expect(await resposta.text()).toBe(
      'data: "A"\n\ndata: "linha\\ncom quebra"\n\ndata: "B"\n\n',
    );
  });

  it("envia heartbeat periódico enquanto a fonte aguarda novos fragmentos", async () => {
    const fonte: AsyncIterable<string> = {
      [Symbol.asyncIterator]: () => ({
        next: () => new Promise<IteratorResult<string>>(() => undefined),
        return: vi.fn(async () => ({ done: true as const, value: undefined })),
      }),
    };
    const resposta = criarRespostaSseTexto(fonte, undefined, { intervaloHeartbeatMs: 5 });
    const leitor = resposta.body!.getReader();
    const decodificador = new TextDecoder();

    expect(decodificador.decode((await leitor.read()).value)).toBe(": keep-alive\n\n");
    expect(decodificador.decode((await leitor.read()).value)).toBe(": keep-alive\n\n");
    await leitor.cancel();
  });

  it("emite evento de interrupção com a contagem já enviada", async () => {
    const externo = new AbortController();
    let chamadasNext = 0;
    const fonte: AsyncIterable<string> = {
      [Symbol.asyncIterator]: () => ({
        next: () => {
          chamadasNext += 1;
          if (chamadasNext === 1) {
            return Promise.resolve({ done: false as const, value: "parcial" });
          }
          return new Promise<IteratorResult<string>>(() => undefined);
        },
        return: vi.fn(async () => ({ done: true as const, value: undefined })),
      }),
    };
    const resposta = criarRespostaSseTexto(fonte, externo.signal);
    const leitor = resposta.body!.getReader();
    const decodificador = new TextDecoder();

    expect(decodificador.decode((await leitor.read()).value)).toBe('data: "parcial"\n\n');
    const proximaLeitura = leitor.read();
    externo.abort();
    const interrupcao = await proximaLeitura;

    expect(decodificador.decode(interrupcao.value)).toBe(
      'event: interrompido\ndata: {"chunksEmitidos":1}\n\n',
    );
    expect(await leitor.read()).toMatchObject({ done: true });
  });

  it("encerra sem esperar next() pendente quando o cliente desconecta", async () => {
    let notificarNext!: () => void;
    const nextIniciado = new Promise<void>((resolve) => {
      notificarNext = resolve;
    });
    const proximo = vi.fn(() => {
      notificarNext();
      return new Promise<IteratorResult<string>>(() => undefined);
    });
    const retorno = vi.fn(() => new Promise<IteratorResult<string>>(() => undefined));
    const fonte: AsyncIterable<string> = {
      [Symbol.asyncIterator]: () => ({
        next: proximo,
        return: retorno,
      }),
    };
    const resposta = criarRespostaSseTexto(fonte, undefined, { intervaloHeartbeatMs: 60_000 });
    const leitor = resposta.body!.getReader();
    const leituraPendente = leitor.read();
    await nextIniciado;

    expect(proximo).toHaveBeenCalledTimes(1);
    await leitor.cancel("cliente desconectou");

    expect(retorno).toHaveBeenCalledTimes(1);
    await expect(leituraPendente).resolves.toMatchObject({ done: true });
  });

  it("converte falha da fonte em evento genérico sem expor a mensagem interna", async () => {
    async function* fonteComErro() {
      throw new Error("segredo interno que não pode chegar ao cliente");
    }
    const resposta = criarRespostaSseTexto(fonteComErro());
    const leitor = resposta.body!.getReader();
    const decodificador = new TextDecoder();

    expect(decodificador.decode((await leitor.read()).value)).toBe(
      'event: erro\ndata: {"codigo":"ERRO_STREAMING"}\n\n',
    );
    expect(await leitor.read()).toMatchObject({ done: true });
  });

  it("interrompe antes da primeira leitura quando o signal já chegou abortado", async () => {
    const externo = new AbortController();
    externo.abort("motivo interno");
    const proximo = vi.fn(async () => ({ done: false as const, value: "não emitir" }));
    const retorno = vi.fn(async () => ({ done: true as const, value: undefined }));
    const fonte: AsyncIterable<string> = {
      [Symbol.asyncIterator]: () => ({ next: proximo, return: retorno }),
    };
    const resposta = criarRespostaSseTexto(fonte, externo.signal);
    const leitor = resposta.body!.getReader();
    const decodificador = new TextDecoder();

    expect(decodificador.decode((await leitor.read()).value)).toBe(
      'event: interrompido\ndata: {"chunksEmitidos":0}\n\n',
    );
    expect(proximo).not.toHaveBeenCalled();
    expect(retorno).toHaveBeenCalledTimes(1);
    expect(await leitor.read()).toMatchObject({ done: true });
  });

  it.each([0, -1, 1.5, 2_147_483_648, Number.NaN, Number.POSITIVE_INFINITY])(
    "rejeita intervalo de heartbeat inválido (%s)",
    (intervaloHeartbeatMs) => {
      expect(() =>
        criarRespostaSseTexto(fragmentos("A"), undefined, { intervaloHeartbeatMs }),
      ).toThrow(RangeError);
    },
  );

  it("rejeita fonte, signal e opções fora do contrato em runtime", () => {
    expect(() => criarRespostaSseTexto(null as never)).toThrow(
      "AsyncIterable válido",
    );
    expect(() =>
      criarRespostaSseTexto(fragmentos("A"), { aborted: "false" } as never),
    ).toThrow("AbortSignal válido");
    expect(() =>
      criarRespostaSseTexto(fragmentos("A"), undefined, null as never),
    ).toThrow("opcoes deve ser um objeto");
  });

  it("signal falso cujo removeEventListener lança não trava o encerramento", async () => {
    const signal = {
      aborted: false,
      addEventListener: () => undefined,
      removeEventListener: () => {
        throw new Error("detalhe interno sintético");
      },
    } as unknown as AbortSignal;
    const resposta = criarRespostaSseTexto(fragmentos("A"), signal);
    await expect(resposta.text()).resolves.toContain('data: "A"');
  });
});
