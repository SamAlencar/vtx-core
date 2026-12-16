import { streamText } from "ai";
import { ErroAgente } from "./erros";
import { lerTimeoutMs, type ModeloAgente } from "./executar";
import {
  iterarTextoSeguro,
  StreamingInterrompidoError,
} from "./streaming-seguro";

export type PedidoTextoStream = {
  objetivo: string;
  /** Prompt de sistema, enviado em `instructions` — nunca concatenado ao objetivo. */
  sistema?: string;
  modelo: ModeloAgente;
  /** Prazo total da transmissão; padrão `AGENT_TIMEOUT_MS`. */
  timeoutMs?: number;
  /** Cancelamento externo (por exemplo, desconexão do cliente). */
  signal?: AbortSignal;
};

/**
 * Streaming textual do harness (VTX-148): texto para leitura humana, sem
 * tools e sem efeitos — saída estruturada que controla ação continua no
 * `executarAgente`, validada integralmente antes de qualquer efeito.
 *
 * Não há fallback nem retry aqui: depois do primeiro fragmento emitido,
 * falha, timeout ou cancelamento encerram a resposta como incompleta
 * (`StreamingInterrompidoError` com a contagem emitida) e exigem nova
 * tentativa explícita de quem chama. Erro do modelo antes da primeira
 * emissão vira `ErroAgente` genérico, sem propagar mensagem do provedor.
 * O retry do SDK fica desligado (`maxRetries: 0`), como no caminho completo.
 */
export async function* transmitirTextoAgente(
  pedido: PedidoTextoStream,
): AsyncGenerator<string, void, void> {
  const timeoutMs = pedido.timeoutMs ?? lerTimeoutMs();
  const controlador = new AbortController();
  const temporizador = setTimeout(() => controlador.abort(), timeoutMs);
  const aoAbortarExterno = () => controlador.abort(pedido.signal?.reason);
  if (pedido.signal?.aborted) {
    aoAbortarExterno();
  } else {
    pedido.signal?.addEventListener("abort", aoAbortarExterno, { once: true });
  }

  let emitidos = 0;
  let erroModelo: unknown;
  try {
    const resultado = streamText({
      model: pedido.modelo,
      ...(pedido.sistema ? { instructions: pedido.sistema } : {}),
      prompt: pedido.objetivo,
      abortSignal: controlador.signal,
      maxRetries: 0,
      // O textStream encerra sem rejeitar quando o modelo emite erro no
      // meio da transmissão; capturamos aqui, sem log com conteúdo, e
      // encerramos como incompleta logo após o consumo.
      onError: ({ error }) => {
        erroModelo = error;
      },
    });
    for await (const fragmento of iterarTextoSeguro(
      resultado.textStream,
      controlador.signal,
    )) {
      emitidos += 1;
      yield fragmento;
    }
    if (erroModelo !== undefined) {
      // Já houve emissão: a resposta parcial está incompleta e não pode ser
      // completada por fallback/retry concatenados.
      if (emitidos > 0) throw new StreamingInterrompidoError(emitidos);
      throw new ErroAgente(
        "ERRO_INTERNO",
        "Falha ao transmitir o texto do modelo.",
      );
    }
  } catch (erro) {
    if (erro instanceof StreamingInterrompidoError) {
      throw erro;
    }
    if (controlador.signal.aborted || emitidos > 0) {
      throw new StreamingInterrompidoError(emitidos);
    }
    if (erro instanceof ErroAgente) throw erro;
    throw new ErroAgente("ERRO_INTERNO", "Falha ao transmitir o texto do modelo.");
  } finally {
    clearTimeout(temporizador);
    pedido.signal?.removeEventListener("abort", aoAbortarExterno);
    controlador.abort();
  }
}
