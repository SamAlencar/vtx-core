import {
  iterarTextoSeguro,
  obterIteradorTexto,
  prepararSignal,
  StreamingInterrompidoError,
} from "./streaming-seguro";

const encoder = new TextEncoder();
const HEARTBEAT_PADRAO_MS = 15_000;
/** Acima disso `setTimeout` transborda para ~1 ms (heartbeat em rajada). */
const HEARTBEAT_MAX_MS = 2_147_483_647;

function evento(evento: string, dados: unknown): Uint8Array {
  return encoder.encode(`event: ${evento}\ndata: ${JSON.stringify(dados)}\n\n`);
}

type ResultadoPull =
  | { tipo: "heartbeat" }
  | { tipo: "fragmento"; proximo: IteratorResult<string, void> };

/**
 * Adapta um AsyncIterable textual a uma resposta HTTP Server-Sent Events.
 * Cada fragmento é serializado como JSON em um evento data; nenhum conteúdo
 * é interpretado como campo SSE. Comentários periódicos mantêm a conexão
 * ativa durante períodos sem fragmentos. O signal externo e o cancelamento
 * do reader encerram a iteração, sem fallback ou reinício após emissão parcial.
 * Opções, signal e fonte fora do contrato em runtime (VTX-148) falham
 * fechados com erro nomeado antes de a resposta ser criada: o intervalo de
 * heartbeat precisa ser inteiro de 1 a 2.147.483.647 ms.
 */
export function criarRespostaSseTexto(
  fonte: AsyncIterable<string>,
  signalExterno?: AbortSignal,
  opcoes: { intervaloHeartbeatMs?: number } = {},
): Response {
  const opcoesBrutas = opcoes as unknown as Record<string, unknown> | null;
  if (!opcoesBrutas || typeof opcoesBrutas !== "object" || Array.isArray(opcoesBrutas)) {
    throw new TypeError("opcoes deve ser um objeto.");
  }
  let intervaloBruto: unknown;
  try {
    intervaloBruto = opcoesBrutas.intervaloHeartbeatMs;
  } catch {
    throw new TypeError("opcoes deve ser um objeto válido.");
  }
  const intervaloHeartbeatMs =
    intervaloBruto === undefined ? HEARTBEAT_PADRAO_MS : intervaloBruto;
  if (
    typeof intervaloHeartbeatMs !== "number" ||
    !Number.isSafeInteger(intervaloHeartbeatMs) ||
    intervaloHeartbeatMs <= 0 ||
    intervaloHeartbeatMs > HEARTBEAT_MAX_MS
  ) {
    throw new RangeError(
      "O intervalo de heartbeat deve ser um inteiro positivo de até 2147483647 ms.",
    );
  }
  const signal = prepararSignal(signalExterno);

  const abortador = new AbortController();
  const abortarExternamente = () => abortador.abort(signal?.motivo());
  if (signal?.estaAbortado()) {
    abortarExternamente();
  } else {
    signal?.adicionar(abortarExternamente);
  }

  const iteradorFonte = obterIteradorTexto(fonte);
  let retornoFonteSolicitado = false;
  const solicitarRetornoFonte = () => {
    if (retornoFonteSolicitado) return;
    retornoFonteSolicitado = true;
    try {
      const encerramento = iteradorFonte.return?.();
      if (encerramento) void Promise.resolve(encerramento).catch(() => undefined);
    } catch {
      // O encerramento da fonte não deve expor erro interno ao cliente.
    }
  };
  const fonteAdaptada: AsyncIterable<string> = {
    [Symbol.asyncIterator]: () => ({
      next: () =>
        iteradorFonte.next() as Promise<IteratorResult<string, void>>,
      return: async () => {
        solicitarRetornoFonte();
        return { done: true, value: undefined };
      },
    }),
  };
  const iterador = iterarTextoSeguro(fonteAdaptada, abortador.signal)[Symbol.asyncIterator]();
  let cancelado = false;
  let finalizado = false;
  let puxando = false;
  let proximoPendente: Promise<IteratorResult<string, void>> | null = null;

  const finalizar = () => {
    if (finalizado) return;
    finalizado = true;
    signal?.remover(abortarExternamente);
  };

  const executarPull = async (controller: ReadableStreamDefaultController<Uint8Array>) => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    try {
      proximoPendente ??= iterador.next();
      const timeoutHeartbeat = new Promise<ResultadoPull>((resolve) => {
        timer = setTimeout(
          () => resolve({ tipo: "heartbeat" }),
          intervaloHeartbeatMs,
        );
      });
      const resultado = await Promise.race([
        proximoPendente.then((proximo): ResultadoPull => ({
          tipo: "fragmento",
          proximo,
        })),
        timeoutHeartbeat,
      ]);

      if (cancelado || finalizado) return;
      if (resultado.tipo === "heartbeat") {
        controller.enqueue(encoder.encode(": keep-alive\n\n"));
        return;
      }

      proximoPendente = null;
      if (resultado.proximo.done) {
        finalizar();
        controller.close();
        return;
      }
      controller.enqueue(encoder.encode(`data: ${JSON.stringify(resultado.proximo.value)}\n\n`));
    } catch (erro) {
      if (cancelado || finalizado) return;
      if (erro instanceof StreamingInterrompidoError) {
        controller.enqueue(evento("interrompido", { chunksEmitidos: erro.chunksEmitidos }));
      } else {
        controller.enqueue(evento("erro", { codigo: "ERRO_STREAMING" }));
      }
      finalizar();
      controller.close();
    } finally {
      if (timer !== undefined) clearTimeout(timer);
      puxando = false;
    }
  };

  const corpo = new ReadableStream<Uint8Array>({
    pull(controller) {
      // Não devolver a Promise de executarPull: um pull pendente bloquearia
      // a chamada ao cancel() do stream até a fonte resolver next().
      if (cancelado || finalizado || puxando) return;
      puxando = true;
      void executarPull(controller);
    },
    cancel() {
      cancelado = true;
      finalizar();
      abortador.abort();
      // Solicitar diretamente também cobre cancelamento antes do primeiro pull,
      // quando o gerador intermediário ainda não iniciou seu corpo/finally.
      solicitarRetornoFonte();
      // Não aguardar o gerador intermediário: next() pode nunca se resolver.
      try {
        const encerramento = iterador.return?.();
        if (encerramento) void Promise.resolve(encerramento).catch(() => undefined);
      } catch {
        // Cancelamento do transporte não deve expor erro interno ao cliente.
      }
    },
  }, { highWaterMark: 0 });

  return new Response(corpo, {
    status: 200,
    headers: {
      "content-type": "text/event-stream; charset=utf-8",
      "cache-control": "no-cache, no-transform",
      "x-accel-buffering": "no",
    },
  });
}
