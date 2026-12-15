/**
 * Contabilidade de tokens e política de franquia, sem dependência de provedor.
 * Persistência concorrente deve implementar as operações como transações atômicas.
 */
export type UsoTokens = Readonly<{
  tokensEntrada: number;
  tokensSaida: number;
  tokensEntradaCache?: number;
}>;

export type RegistroUso = Readonly<{
  execucaoId: string;
  usuarioRef: string;
  projetoRef: string;
  modeloRef: string;
  tokensEntrada: number;
  tokensSaida: number;
  tokensEntradaCache: number;
  tokensTotais: number;
  registradoEm: string;
}>;

export type EstadoFranquia = Readonly<{
  limiteTokens: number;
  consumidosTokens: number;
  reservadosTokens: number;
}>;

export type ResultadoReserva =
  | { status: "reservada"; estado: EstadoFranquia; tokensReservados: number }
  | { status: "pausada"; estado: EstadoFranquia; motivo: "franquia_insuficiente" };

function inteiroNaoNegativo(valor: number, campo: string): number {
  if (!Number.isSafeInteger(valor) || valor < 0) {
    throw new RangeError(campo + " deve ser um inteiro não negativo.");
  }
  return valor;
}

function textoObrigatorio(valor: string, campo: string): string {
  if (typeof valor !== "string" || valor.trim().length === 0) {
    throw new TypeError(campo + " é obrigatório.");
  }
  return valor.trim();
}

export function totalizarTokens(uso: UsoTokens): number {
  const entrada = inteiroNaoNegativo(uso.tokensEntrada, "tokensEntrada");
  const saida = inteiroNaoNegativo(uso.tokensSaida, "tokensSaida");
  const cache = inteiroNaoNegativo(uso.tokensEntradaCache ?? 0, "tokensEntradaCache");
  if (cache > entrada) {
    throw new RangeError("tokensEntradaCache não pode superar tokensEntrada.");
  }
  const total = entrada + saida;
  if (!Number.isSafeInteger(total)) {
    throw new RangeError("total de tokens excede o inteiro seguro.");
  }
  return total;
}

/** Cria um registro mínimo: nunca recebe prompt, resposta, chave ou dado pessoal. */
export function criarRegistroUso(
  entrada: Omit<RegistroUso, "tokensTotais">,
): RegistroUso {
  const tokensTotais = totalizarTokens({
    tokensEntrada: entrada.tokensEntrada,
    tokensSaida: entrada.tokensSaida,
    tokensEntradaCache: entrada.tokensEntradaCache,
  });
  return {
    execucaoId: textoObrigatorio(entrada.execucaoId, "execucaoId"),
    usuarioRef: textoObrigatorio(entrada.usuarioRef, "usuarioRef"),
    projetoRef: textoObrigatorio(entrada.projetoRef, "projetoRef"),
    modeloRef: textoObrigatorio(entrada.modeloRef, "modeloRef"),
    tokensEntrada: entrada.tokensEntrada,
    tokensSaida: entrada.tokensSaida,
    tokensEntradaCache: entrada.tokensEntradaCache,
    tokensTotais,
    registradoEm: textoObrigatorio(entrada.registradoEm, "registradoEm"),
  };
}

/**
 * Reserva antes da chamada ao modelo. A persistência deve serializar por
 * usuário/projeto (ou usar UPDATE condicional) para impedir oversubscription.
 */
export function reservarFranquia(
  estado: EstadoFranquia,
  estimativaTokens: number,
): ResultadoReserva {
  const limiteTokens = inteiroNaoNegativo(estado.limiteTokens, "limiteTokens");
  const consumidosTokens = inteiroNaoNegativo(estado.consumidosTokens, "consumidosTokens");
  const reservadosTokens = inteiroNaoNegativo(estado.reservadosTokens, "reservadosTokens");
  const estimativa = inteiroNaoNegativo(estimativaTokens, "estimativaTokens");
  const atual = { limiteTokens, consumidosTokens, reservadosTokens };
  const comprometido = consumidosTokens + reservadosTokens + estimativa;
  if (!Number.isSafeInteger(comprometido)) {
    throw new RangeError("compromisso de tokens excede o inteiro seguro.");
  }
  if (comprometido > limiteTokens || (comprometido === limiteTokens && estimativa === 0)) {
    return { status: "pausada", estado: atual, motivo: "franquia_insuficiente" };
  }
  return {
    status: "reservada",
    estado: { ...atual, reservadosTokens: reservadosTokens + estimativa },
    tokensReservados: estimativa,
  };
}

/** Fecha a reserva mesmo em falha; só uso real é debitado da franquia. */
export function concluirReserva(
  estado: EstadoFranquia,
  tokensReservados: number,
  usoRealTokens: number,
): { estado: EstadoFranquia; pausada: boolean; excedeuReserva: boolean } {
  const limiteTokens = inteiroNaoNegativo(estado.limiteTokens, "limiteTokens");
  const consumidosTokens = inteiroNaoNegativo(estado.consumidosTokens, "consumidosTokens");
  const reservadosTokens = inteiroNaoNegativo(estado.reservadosTokens, "reservadosTokens");
  const reserva = inteiroNaoNegativo(tokensReservados, "tokensReservados");
  const uso = inteiroNaoNegativo(usoRealTokens, "usoRealTokens");
  if (reserva > reservadosTokens) {
    throw new RangeError("tokensReservados excede a reserva em aberto.");
  }
  const novoConsumo = consumidosTokens + uso;
  if (!Number.isSafeInteger(novoConsumo)) {
    throw new RangeError("consumo de tokens excede o inteiro seguro.");
  }
  const novoEstado = {
    limiteTokens,
    consumidosTokens: novoConsumo,
    reservadosTokens: reservadosTokens - reserva,
  };
  return {
    estado: novoEstado,
    pausada: novoEstado.consumidosTokens + novoEstado.reservadosTokens >= limiteTokens,
    excedeuReserva: uso > reserva,
  };
}

/** O BYOK é restrito ao plano Premium; a autorização deve vir do servidor. */
export function permiteByok(plano: "free" | "premium"): boolean {
  return plano === "premium";
}
