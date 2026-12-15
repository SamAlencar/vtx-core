/**
 * Contrato de transporte para texto progressivo destinado a leitura humana.
 * Aceita somente fragmentos textuais: não representa tool calls nem efeitos.
 * O cancelamento é observado em cada fronteira de fragmento; após qualquer
 * emissão, uma interrupção é sinalizada como incompleta e nunca reiniciada.
 */
export class StreamingInterrompidoError extends Error {
  readonly chunksEmitidos: number;

  constructor(chunksEmitidos: number) {
    super("O streaming foi interrompido; a resposta parcial está incompleta.");
    this.name = "StreamingInterrompidoError";
    this.chunksEmitidos = chunksEmitidos;
  }
}

/**
 * Filtra um fluxo assíncrono para fragmentos de texto e propaga cancelamento.
 * O consumidor deve tratar StreamingInterrompidoError como resposta incompleta;
 * não deve concatenar fallback/retry à resposta que já começou a ser emitida.
 */
export async function* iterarTextoSeguro(
  fonte: AsyncIterable<string>,
  signal?: AbortSignal,
): AsyncGenerator<string, void, void> {
  let chunksEmitidos = 0;

  for await (const fragmento of fonte) {
    if (signal?.aborted) {
      throw new StreamingInterrompidoError(chunksEmitidos);
    }
    if (typeof fragmento !== "string") {
      throw new TypeError("O fluxo de streaming aceita somente fragmentos de texto.");
    }
    if (fragmento.length === 0) continue;
    chunksEmitidos += 1;
    yield fragmento;
  }

  if (signal?.aborted) {
    throw new StreamingInterrompidoError(chunksEmitidos);
  }
}
