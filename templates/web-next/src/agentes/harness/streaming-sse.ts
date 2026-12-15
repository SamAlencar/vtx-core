import {
  iterarTextoSeguro,
  StreamingInterrompidoError,
} from "./streaming-seguro";

const encoder = new TextEncoder();

function evento(evento: string, dados: unknown): Uint8Array {
  return encoder.encode(`event: ${evento}\ndata: ${JSON.stringify(dados)}\n\n`);
}

/**
 * Adapta um AsyncIterable textual a uma resposta HTTP Server-Sent Events.
 * Cada fragmento é serializado como JSON em um evento data; nenhum conteúdo
 * é interpretado como campo SSE. O signal externo e o cancelamento do reader
 * encerram a iteração, sem fallback ou reinício após emissão parcial.
 */
export function criarRespostaSseTexto(
  fonte: AsyncIterable<string>,
  signalExterno?: AbortSignal,
): Response {
  const abortador = new AbortController();
  const abortarExternamente = () => abortador.abort(signalExterno?.reason);
  if (signalExterno?.aborted) {
    abortarExternamente();
  } else {
    signalExterno?.addEventListener("abort", abortarExternamente, { once: true });
  }

  const iterador = iterarTextoSeguro(fonte, abortador.signal)[Symbol.asyncIterator]();
  let cancelado = false;
  let finalizado = false;

  const finalizar = () => {
    if (finalizado) return;
    finalizado = true;
    signalExterno?.removeEventListener("abort", abortarExternamente);
  };

  const corpo = new ReadableStream<Uint8Array>({
    async pull(controller) {
      if (cancelado || finalizado) return;
      try {
        const proximo = await iterador.next();
        if (cancelado) return;
        if (proximo.done) {
          finalizar();
          controller.close();
          return;
        }
        controller.enqueue(encoder.encode(`data: ${JSON.stringify(proximo.value)}\n\n`));
      } catch (erro) {
        if (cancelado) return;
        if (erro instanceof StreamingInterrompidoError) {
          controller.enqueue(evento("interrompido", { chunksEmitidos: erro.chunksEmitidos }));
        } else {
          controller.enqueue(evento("erro", { codigo: "ERRO_STREAMING" }));
        }
        finalizar();
        controller.close();
      }
    },
    async cancel() {
      cancelado = true;
      finalizar();
      abortador.abort();
      try {
        await iterador.return?.();
      } catch {
        // Cancelamento do transporte não deve expor erro interno ao cliente.
      }
    },
  });

  return new Response(corpo, {
    status: 200,
    headers: {
      "content-type": "text/event-stream; charset=utf-8",
      "cache-control": "no-cache, no-transform",
      "x-accel-buffering": "no",
    },
  });
}
