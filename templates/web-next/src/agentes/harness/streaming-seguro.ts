/**
 * Contrato de transporte para texto progressivo destinado a leitura humana.
 * Aceita somente fragmentos textuais: não representa tool calls nem efeitos.
 * O cancelamento interrompe a espera do consumidor e solicita o encerramento
 * do iterador de origem; após emissão, a resposta permanece incompleta.
 *
 * Endurecimento de runtime (VTX-148): fonte, iterador, resultado de `next()`
 * e `AbortSignal` fora do contrato falham fechados com erro nomeado, sem
 * ecoar a mensagem da fonte. Em particular, `done` não booleano (por
 * exemplo, a string `"false"`, verdadeira em JavaScript) não encerra o fluxo
 * como se estivesse completo, e qualquer falha depois da primeira emissão —
 * erro da fonte ou fragmento não textual — vira
 * `StreamingInterrompidoError` com a contagem emitida, nunca sucesso nem
 * mensagem crua do provedor. As funções `next`/`return` são lidas uma única
 * vez, para não serem trocadas entre a validação e o uso.
 */
export class StreamingInterrompidoError extends Error {
  readonly chunksEmitidos: number;

  constructor(chunksEmitidos: number) {
    super("O streaming foi interrompido; a resposta parcial está incompleta.");
    this.name = "StreamingInterrompidoError";
    this.chunksEmitidos = chunksEmitidos;
  }
}

type ProximoFragmento =
  | { done: true }
  | { done: false; value: unknown };

export type IteradorTexto = {
  next: () => Promise<unknown>;
  return?: () => Promise<unknown>;
};

/**
 * Signal validado e fixado: `addEventListener`/`removeEventListener` são
 * lidos uma única vez e toda leitura/chamada posterior é protegida — um
 * signal falso cujo getter ou método lança falha fechado com erro nomeado,
 * sem ecoar a mensagem, e remover o ouvinte nunca mascara a causa original.
 */
export type SignalPreparado = {
  estaAbortado: () => boolean;
  motivo: () => unknown;
  adicionar: (aoAbortar: () => void) => void;
  remover: (aoAbortar: () => void) => void;
};

export function prepararSignal(
  signal: AbortSignal | undefined,
): SignalPreparado | undefined {
  if (signal === undefined) return undefined;
  const bruto = signal as unknown as Record<string, unknown> | null;
  if (!bruto || (typeof bruto !== "object" && typeof bruto !== "function")) {
    throw new TypeError("signal deve ser um AbortSignal válido.");
  }
  let aborted: unknown;
  let adicionarBruto: unknown;
  let removerBruto: unknown;
  try {
    aborted = bruto.aborted;
    adicionarBruto = bruto.addEventListener;
    removerBruto = bruto.removeEventListener;
  } catch {
    throw new TypeError("signal deve ser um AbortSignal válido.");
  }
  if (
    typeof aborted !== "boolean" ||
    typeof adicionarBruto !== "function" ||
    typeof removerBruto !== "function"
  ) {
    throw new TypeError("signal deve ser um AbortSignal válido.");
  }
  const adicionarFn = adicionarBruto as (
    tipo: string,
    ouvinte: () => void,
    opcoes: { once: boolean },
  ) => void;
  const removerFn = removerBruto as (
    tipo: string,
    ouvinte: () => void,
  ) => void;
  return {
    estaAbortado: () => {
      let atual: unknown;
      try {
        atual = bruto.aborted;
      } catch {
        throw new TypeError("signal deve ser um AbortSignal válido.");
      }
      if (typeof atual !== "boolean") {
        throw new TypeError("signal deve ser um AbortSignal válido.");
      }
      return atual;
    },
    motivo: () => {
      try {
        return bruto.reason;
      } catch {
        return undefined;
      }
    },
    adicionar: (aoAbortar) => {
      try {
        adicionarFn.call(bruto, "abort", aoAbortar, { once: true });
      } catch {
        throw new TypeError("signal deve ser um AbortSignal válido.");
      }
    },
    remover: (aoAbortar) => {
      try {
        removerFn.call(bruto, "abort", aoAbortar);
      } catch {
        // Remover o ouvinte é limpeza: nunca substitui a causa original.
      }
    },
  };
}

/** Valida a forma de um `AbortSignal` vindo de chamador sem tipos. */
export function validarSignal(signal: AbortSignal | undefined): void {
  prepararSignal(signal);
}

function abortadoOuFalha(
  signal: SignalPreparado,
  chunksEmitidos: number,
): boolean {
  try {
    return signal.estaAbortado();
  } catch {
    if (chunksEmitidos > 0) {
      throw new StreamingInterrompidoError(chunksEmitidos);
    }
    throw new TypeError("signal deve ser um AbortSignal válido.");
  }
}

/**
 * Obtém e valida o iterador da fonte, fixando `next`/`return` lidos uma
 * única vez. Fonte fora do contrato é erro nomeado, sem eco de conteúdo.
 */
export function obterIteradorTexto(
  fonte: AsyncIterable<string>,
): IteradorTexto {
  const bruto = fonte as unknown as Record<symbol, unknown> | null;
  if (!bruto || (typeof bruto !== "object" && typeof bruto !== "function")) {
    throw new TypeError("A fonte de streaming deve ser um AsyncIterable válido.");
  }
  let obterBruto: unknown;
  try {
    obterBruto = bruto[Symbol.asyncIterator];
  } catch {
    throw new TypeError("A fonte de streaming deve ser um AsyncIterable válido.");
  }
  if (typeof obterBruto !== "function") {
    throw new TypeError("A fonte de streaming deve ser um AsyncIterable válido.");
  }
  const obter = obterBruto as () => unknown;
  let iteradorBruto: unknown;
  try {
    iteradorBruto = obter.call(fonte);
  } catch {
    throw new TypeError("A fonte de streaming deve ser um AsyncIterable válido.");
  }
  if (
    !iteradorBruto ||
    (typeof iteradorBruto !== "object" && typeof iteradorBruto !== "function")
  ) {
    throw new TypeError("A fonte de streaming deve ser um AsyncIterable válido.");
  }
  const iterador = iteradorBruto as Record<string, unknown>;
  let next: unknown;
  let retorno: unknown;
  try {
    next = iterador.next;
    retorno = iterador.return;
  } catch {
    throw new TypeError("O iterador de streaming deve ter next() válido.");
  }
  if (typeof next !== "function") {
    throw new TypeError("O iterador de streaming deve ter next() válido.");
  }
  if (retorno !== undefined && typeof retorno !== "function") {
    throw new TypeError("O iterador de streaming deve ter return() válido.");
  }
  return {
    next: () => (next as () => Promise<unknown>).call(iteradorBruto),
    ...(retorno
      ? {
          return: () =>
            (retorno as () => Promise<unknown>).call(iteradorBruto),
        }
      : {}),
  };
}

function solicitarEncerramento(iterador: IteradorTexto): void {
  try {
    const encerramento = iterador.return?.();
    if (encerramento) {
      void Promise.resolve(encerramento).catch(() => undefined);
    }
  } catch {
    // O erro de encerramento não substitui a causa original da interrupção.
  }
}

function normalizarResultado(
  resultado: unknown,
  chunksEmitidos: number,
): ProximoFragmento {
  if (
    !resultado ||
    (typeof resultado !== "object" && typeof resultado !== "function")
  ) {
    if (chunksEmitidos > 0) {
      throw new StreamingInterrompidoError(chunksEmitidos);
    }
    throw new TypeError("O iterador de streaming retornou resultado inválido.");
  }
  const bruto = resultado as Record<string, unknown>;
  // Getter de done/value que lança é resultado inválido, sem eco: depois da
  // emissão, a resposta parcial está incompleta.
  let done: unknown;
  let value: unknown;
  try {
    done = bruto.done;
    if (done === false) value = bruto.value;
  } catch {
    if (chunksEmitidos > 0) {
      throw new StreamingInterrompidoError(chunksEmitidos);
    }
    throw new TypeError("O iterador de streaming retornou resultado inválido.");
  }
  if (typeof done !== "boolean") {
    if (chunksEmitidos > 0) {
      throw new StreamingInterrompidoError(chunksEmitidos);
    }
    throw new TypeError("O iterador de streaming retornou resultado inválido.");
  }
  if (done) return { done: true };
  return { done: false, value };
}

function falhaDaFonte(chunksEmitidos: number): Error {
  // Nunca propagar a mensagem da fonte: ela pode carregar detalhe do
  // provedor. Depois da emissão, a resposta parcial está incompleta.
  if (chunksEmitidos > 0) {
    return new StreamingInterrompidoError(chunksEmitidos);
  }
  return new Error("Falha ao ler o fluxo de streaming.");
}

function lerProximo(
  iterador: IteradorTexto,
  signal: SignalPreparado | undefined,
  chunksEmitidos: number,
  encerrar: () => void,
): Promise<ProximoFragmento> {
  if (!signal) {
    return Promise.resolve()
      .then(() => iterador.next())
      .then(
        (resultado) => normalizarResultado(resultado, chunksEmitidos),
        () => {
          throw falhaDaFonte(chunksEmitidos);
        },
      );
  }
  if (abortadoOuFalha(signal, chunksEmitidos)) {
    encerrar();
    return Promise.reject(new StreamingInterrompidoError(chunksEmitidos));
  }

  return new Promise((resolve, reject) => {
    let finalizado = false;
    const limpar = () => signal.remover(aoAbortar);
    const aoAbortar = () => {
      if (finalizado) return;
      finalizado = true;
      limpar();
      encerrar();
      reject(new StreamingInterrompidoError(chunksEmitidos));
    };

    try {
      signal.adicionar(aoAbortar);
    } catch {
      finalizado = true;
      encerrar();
      reject(
        chunksEmitidos > 0
          ? new StreamingInterrompidoError(chunksEmitidos)
          : new TypeError("signal deve ser um AbortSignal válido."),
      );
      return;
    }
    let abortado: boolean;
    try {
      abortado = abortadoOuFalha(signal, chunksEmitidos);
    } catch (erro) {
      finalizado = true;
      limpar();
      encerrar();
      reject(erro);
      return;
    }
    if (abortado) {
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
          try {
            resolve(normalizarResultado(resultado, chunksEmitidos));
          } catch (erro) {
            reject(erro);
          }
        },
        () => {
          if (finalizado) return;
          finalizado = true;
          limpar();
          reject(falhaDaFonte(chunksEmitidos));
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
  const signalPreparado = prepararSignal(signal);
  const iterador = obterIteradorTexto(fonte);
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
      const proximo = await lerProximo(iterador, signalPreparado, chunksEmitidos, encerrar);
      if (proximo.done) {
        fonteConcluida = true;
        break;
      }

      const fragmento: unknown = proximo.value;
      if (typeof fragmento !== "string") {
        if (chunksEmitidos > 0) {
          throw new StreamingInterrompidoError(chunksEmitidos);
        }
        throw new TypeError("O fluxo de streaming aceita somente fragmentos de texto.");
      }
      if (fragmento.length === 0) continue;
      chunksEmitidos += 1;
      yield fragmento;
    }

    if (signalPreparado && abortadoOuFalha(signalPreparado, chunksEmitidos)) {
      throw new StreamingInterrompidoError(chunksEmitidos);
    }
  } finally {
    encerrar();
  }
}
