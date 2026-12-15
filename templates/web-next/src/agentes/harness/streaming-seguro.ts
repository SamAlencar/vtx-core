/**
 * Contrato de transporte para texto progressivo destinado a leitura humana.
 * Aceita somente fragmentos textuais: não representa tool calls nem efeitos.
 * O cancelamento interrompe a espera do consumidor e solicita o encerramento
 * do iterador de origem; após emissão, a resposta permanece incompleta.
 */
export class StreamingInterrompidoError extends Error {
  readonly chunksEmitidos: number;

  constructor(chunksEmitidos: number) {
    super("O streaming foi interrompido; a resposta parcial está incompleta.");
    this.name = "StreamingInterrompidoError";
    this.chunksEmitidos = chunksEmitidos;
  }
}

type ProximoFragmento = IteratorResult<string, void>;

function solicitarEncerramento(
  iterador: AsyncIterator<string, void, unknown>,
): void {
  try {
    const encerramento = iterador.return?.();
    if (encerramento) {
      void Promise.resolve(encerramento).catch(() => undefined);
    }
  } catch {
    // O erro de encerramento não substitui a causa original da interrupção.
  }
}

function lerProximo(
  iterador: AsyncIterator<string, void, unknown>,
  signal: AbortSignal | undefined,
  chunksEmitidos: number,
  encerrar: () => void,
): Promise<ProximoFragmento> {
  if (!signal) return Promise.resolve(iterador.next());
  if (signal.aborted) {
    encerrar();
    return Promise.reject(new StreamingInterrompidoError(chunksEmitidos));
  }

  return new Promise((resolve, reject) => {
    let finalizado = false;
    const limpar = () => signal.removeEventListener("abort", aoAbortar);
    const aoAbortar = () => {
      if (finalizado) return;
      finalizado = true;
      limpar();
      encerrar();
      reject(new StreamingInterrompidoError(chunksEmitidos));
    };

    signal.addEventListener("abort", aoAbortar, { once: true });
    if (signal.aborted) {
      aoAbortar();
      return;
    }

    Promise.resolve()
      .then(() => iterador.next())
      .then(
        (resultado) => {
          if (finalizado) return;
          finalizado = true;
          limpar();
          resolve(resultado);
        },
        (erro: unknown) => {
          if (finalizado) return;
          finalizado = true;
          limpar();
          reject(erro);
        },
      );
  });
}

/**
 * Filtra um fluxo assíncrono para fragmentos de texto e propaga cancelamento.
 * Em cancelamento, a espera pendente termina sem aguardar outro fragmento e
 * iterador.return() é solicitado sem bloquear a resposta ao consumidor.
 * A fonte precisa implementar return() para receber o pedido de encerramento;
 * uma operação interna que ignore esse contrato não pode ser forçada a parar.
 * O consumidor não deve concatenar fallback/retry à resposta iniciada.
 */
export async function* iterarTextoSeguro(
  fonte: AsyncIterable<string>,
  signal?: AbortSignal,
): AsyncGenerator<string, void, void> {
  const iterador = fonte[Symbol.asyncIterator]();
  let chunksEmitidos = 0;
  let fonteConcluida = false;
  let encerramentoSolicitado = false;
  const encerrar = () => {
    if (fonteConcluida || encerramentoSolicitado) return;
    encerramentoSolicitado = true;
    solicitarEncerramento(iterador);
  };

  try {
    while (true) {
      const proximo = await lerProximo(iterador, signal, chunksEmitidos, encerrar);
      if (proximo.done) {
        fonteConcluida = true;
        break;
      }

      const fragmento: unknown = proximo.value;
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
  } finally {
    encerrar();
  }
}
