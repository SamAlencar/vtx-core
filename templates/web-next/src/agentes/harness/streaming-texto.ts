import { streamText } from "ai";
import { ErroAgente } from "./erros";
import { lerTimeoutMs, type ModeloAgente } from "./executar";
import {
  iterarTextoSeguro,
  prepararSignal,
  StreamingInterrompidoError,
  type SignalPreparado,
} from "./streaming-seguro";

export type PedidoTextoStream = {
  objetivo: string;
  /** Prompt de sistema, enviado em `instructions` — nunca concatenado ao objetivo. */
  sistema?: string;
  modelo: ModeloAgente;
  /** Prazo total da transmissão; padrão `AGENT_TIMEOUT_MS`. */
  timeoutMs?: number;
  /** Teto de tokens de saída (orçamento da rota, VTX-148). */
  maxTokensSaida?: number;
  /** Cancelamento externo (por exemplo, desconexão do cliente). */
  signal?: AbortSignal;
};

/**
 * Maior atraso aceito por `setTimeout` sem transbordar para ~1 ms: prazo
 * acima disso (ou `NaN`/`Infinity`/fracionário vindo de configuração sem
 * tipos) é recusado em vez de virar timeout imediato ou inexistente.
 */
const TIMEOUT_MAX_MS = 2_147_483_647;

function parametroInvalido(campo: string, mensagem: string): ErroAgente {
  return new ErroAgente("PARAMETRO_INVALIDO", mensagem, campo);
}

function lerCampo(
  bruto: Record<string, unknown>,
  campo: string,
): unknown {
  try {
    return bruto[campo];
  } catch {
    throw parametroInvalido(campo, campo + " deve ser um valor válido.");
  }
}

function textoObrigatorio(valor: unknown, campo: string): string {
  if (typeof valor !== "string" || valor.trim().length === 0) {
    throw parametroInvalido(campo, campo + " deve ser um texto não vazio.");
  }
  return valor;
}

function inteiroPositivo(valor: unknown, campo: string): number {
  if (typeof valor !== "number" || !Number.isSafeInteger(valor) || valor <= 0) {
    throw parametroInvalido(campo, campo + " deve ser um inteiro positivo.");
  }
  return valor;
}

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
 *
 * O pedido é validado em runtime e cada campo é lido uma única vez:
 * objetivo/sistema não textuais, modelo ausente, `timeoutMs` fora de
 * 1..2.147.483.647 ms inteiro, `maxTokensSaida` não inteiro positivo e
 * `signal` fora do contrato são recusados antes de qualquer chamada.
 */
export async function* transmitirTextoAgente(
  pedido: PedidoTextoStream,
): AsyncGenerator<string, void, void> {
  const bruto = pedido as unknown as Record<string, unknown> | null;
  if (!bruto || typeof bruto !== "object" || Array.isArray(bruto)) {
    throw parametroInvalido("pedido", "pedido deve ser um objeto.");
  }
  const objetivo = textoObrigatorio(lerCampo(bruto, "objetivo"), "objetivo");
  const sistemaBruto: unknown = lerCampo(bruto, "sistema");
  const sistema =
    sistemaBruto === undefined
      ? undefined
      : textoObrigatorio(sistemaBruto, "sistema");
  const modeloBruto: unknown = lerCampo(bruto, "modelo");
  if (
    modeloBruto === undefined ||
    modeloBruto === null ||
    (typeof modeloBruto === "string" && modeloBruto.trim().length === 0) ||
    Array.isArray(modeloBruto) ||
    (typeof modeloBruto !== "string" &&
      typeof modeloBruto !== "object" &&
      typeof modeloBruto !== "function")
  ) {
    throw parametroInvalido("modelo", "modelo deve ser informado.");
  }
  const modelo = modeloBruto as ModeloAgente;
  const timeoutBruto: unknown = lerCampo(bruto, "timeoutMs");
  const timeoutMs = inteiroPositivo(
    timeoutBruto === undefined ? lerTimeoutMs() : timeoutBruto,
    "timeoutMs",
  );
  if (timeoutMs > TIMEOUT_MAX_MS) {
    throw parametroInvalido(
      "timeoutMs",
      "timeoutMs deve ser um inteiro positivo de até 2147483647 ms.",
    );
  }
  const maxTokensBruto: unknown = lerCampo(bruto, "maxTokensSaida");
  const maxTokensSaida =
    maxTokensBruto === undefined
      ? undefined
      : inteiroPositivo(maxTokensBruto, "maxTokensSaida");
  const signalBruto: unknown = lerCampo(bruto, "signal");
  let signal: SignalPreparado | undefined;
  try {
    signal = prepararSignal(signalBruto as AbortSignal | undefined);
  } catch {
    throw parametroInvalido("signal", "signal deve ser um AbortSignal válido.");
  }

  const controlador = new AbortController();
  const temporizador = setTimeout(() => controlador.abort(), timeoutMs);
  const aoAbortarExterno = () => controlador.abort(signal?.motivo());
  try {
    if (signal?.estaAbortado()) {
      aoAbortarExterno();
    } else {
      signal?.adicionar(aoAbortarExterno);
    }
  } catch {
    clearTimeout(temporizador);
    throw parametroInvalido("signal", "signal deve ser um AbortSignal válido.");
  }

  let emitidos = 0;
  let erroModeloRegistrado = false;
  try {
    const resultado = streamText({
      model: modelo,
      ...(sistema ? { instructions: sistema } : {}),
      prompt: objetivo,
      ...(maxTokensSaida ? { maxOutputTokens: maxTokensSaida } : {}),
      abortSignal: controlador.signal,
      maxRetries: 0,
      // O textStream encerra sem rejeitar quando o modelo emite erro no
      // meio da transmissão; registramos aqui, sem log com conteúdo, e
      // encerramos como incompleta logo após o consumo.
      onError: () => {
        erroModeloRegistrado = true;
      },
    });
    for await (const fragmento of iterarTextoSeguro(
      resultado.textStream,
      controlador.signal,
    )) {
      emitidos += 1;
      yield fragmento;
    }
    if (erroModeloRegistrado) {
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
    signal?.remover(aoAbortarExterno);
    controlador.abort();
  }
}
