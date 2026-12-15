import {
  iterarTextoSeguro,
  StreamingInterrompidoError,
} from "./streaming-seguro";

const encoder = new TextEncoder();
const HEARTBEAT_PADRAO_MS = 15_000;

function evento(evento: string, dados: unknown): Uint8Array {
  return encoder.encode(`event: ${evento}\\ndata: ${JSON.stringify(dados)}\\n\\n`);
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
 */
export function criarRespostaSseTexto(
  fonte: AsyncIterable<string>,
  signalExterno?: AbortSignal,
  opcoes: { intervaloHeartbeatMs?: number } = {},
): Response {
  const intervaloHeartbeatMs = opcoes.intervaloHeartbeatMs ?? HEARTBEAT_PADRAO_MS;
  if (!Number.isFinite(intervaloHeartbeatMs) || intervaloHeartbeatMs <= 0) {
    throw new RangeError("O intervalo de heartbeat deve ser um número positivo.");
  }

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
  let proximoPendente: Promise<IteratorResult<string, void>> | null = null;

  const finalizar = () => {
    if (finalizado) return;
    finalizado = true;
    signalExterno?.removeEventListener("abort", abortarExternamente);
  };

  const corpo = new ReadableStream<Uint8Array>({
    async pull(controller) {
      if (cancelado || finalizado) return;
      proximoPendente ??= iterador.next();

      let timer: ReturnType<typeof setTimeout> | undefined;
      try {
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

        if (cancelado) return;
        if (resultado.tipo === "heartbeat") {
          controller.enqueue(encoder.encode(": keep-alive\\n\\n"));
          return;
        }

        proximoPendente = null;
        if (resultado.proximo.done) {
          finalizar();
          controller.close();
          return;
        }
        controller.enqueue(encoder.encode(`data: ${JSON.stringify(resultado.proximo.value)}\\n\\n`));
      } catch (erro) {
        if (cancelado) return;
        if (erro instanceof StreamingInterrompidoError) {
          controller.enqueue(evento("interrompido", { chunksEmitidos: erro.chunksEmitidos }));
        } else {
          controller.enqueue(evento("erro", { codigo: "ERRO_STREAMING" }));
        }
        finalizar();
        controller.close();
      } finally {
        if (timer !== undefined) clearTimeout(timer);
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
