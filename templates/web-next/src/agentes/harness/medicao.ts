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
  // Normaliza -0: o registro persistido nunca carrega zero negativo.
  return valor === 0 ? 0 : valor;
}

function exigirObjeto(valor: unknown, rotulo: string): Record<string, unknown> {
  let ehArray = false;
  try {
    ehArray = Array.isArray(valor);
  } catch {
    throw new TypeError(rotulo + " é obrigatório.");
  }
  if (!valor || typeof valor !== "object" || ehArray) {
    throw new TypeError(rotulo + " é obrigatório.");
  }
  return valor as Record<string, unknown>;
}

/**
 * Lê um campo uma única vez sem ecoar erro de getter/proxy, cuja mensagem
 * pode carregar o próprio dado colado por engano.
 */
export function lerCampo(objeto: object, campo: string, rotulo: string): unknown {
  try {
    return (objeto as Record<string, unknown>)[campo];
  } catch {
    throw new TypeError(rotulo + " contém campo ilegível.");
  }
}

/**
 * Recusa campo fora do contrato, inclusive não enumerável ou símbolo, sem
 * ecoar o nome do campo (que pode ser o próprio dado colado por engano).
 * Ignorar em silêncio faria o chamador supor que o campo foi persistido ou
 * que vincula o registro/envelope.
 */
export function recusarCamposExtras(
  objeto: object,
  permitidos: readonly string[],
  rotulo: string,
): void {
  try {
    // Toda a cadeia de protótipos conta, inclusive campo herdado não
    // enumerável ou símbolo (Object.create com prompt ou chave em claro
    // ao lado do contrato não passa por não ser próprio/enumerável).
    let atual: object | null = objeto;
    while (atual !== null && atual !== Object.prototype) {
      if (Object.getOwnPropertySymbols(atual).length > 0) {
        throw new TypeError(rotulo + " contém campo não suportado.");
      }
      for (const nome of Object.getOwnPropertyNames(atual)) {
        if (!permitidos.includes(nome)) {
          throw new TypeError(rotulo + " contém campo não suportado.");
        }
      }
      atual = Object.getPrototypeOf(atual) as object | null;
    }
  } catch (erro) {
    // Erro de proxy ao enumerar também não ecoa a causa interna.
    if (erro instanceof TypeError && erro.message === rotulo + " contém campo não suportado.") {
      throw erro;
    }
    throw new TypeError(rotulo + " contém campo não suportado.");
  }
}

function documentoComDigitoValido(digitos: string): boolean {
  // Sequência repetida é documento de fachada clássico, nunca referência.
  if (/^(\d)\1+$/.test(digitos)) {
    return true;
  }
  const numeros = digitos.split("").map(Number);
  const digito = (base: number[], pesos: number[]): number => {
    const soma = base.reduce((total, valor, indice) => total + valor * pesos[indice], 0);
    const resto = soma % 11;
    return resto < 2 ? 0 : 11 - resto;
  };
  if (digitos.length === 11) {
    // CPF: pesos 10..2 e depois 11..2, com a regra (soma * 10) % 11.
    const primeiro = (numeros.slice(0, 9).reduce((t, v, i) => t + v * (10 - i), 0) * 10) % 11;
    const segundo = (numeros.slice(0, 10).reduce((t, v, i) => t + v * (11 - i), 0) * 10) % 11;
    return (
      numeros[9] === (primeiro === 10 ? 0 : primeiro) &&
      numeros[10] === (segundo === 10 ? 0 : segundo)
    );
  }
  // CNPJ: pesos 5..2,9..2 e depois 6..2,9..2.
  return (
    numeros[12] === digito(numeros.slice(0, 12), [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]) &&
    numeros[13] === digito(numeros.slice(0, 13), [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
  );
}

/**
 * Referência opaca (UUID/código de configuração): só letras, dígitos e
 * `._:/+-`, até 128 caracteres, aparada nas pontas. Espaço interno, `@`
 * (e-mail), documento com dígito verificador válido, controle, bidi e
 * invisível indicam dado pessoal ou texto livre colado por engano, que
 * nunca entra no registro mínimo nem no AAD do envelope BYOK — em
 * particular, NUL tornaria a junção do AAD ambígua entre contextos.
 */
export function referenciaOpaca(valor: string, campo: string): string {
  if (typeof valor !== "string" || valor.trim().length === 0) {
    throw new TypeError(campo + " é obrigatório.");
  }
  const texto = valor.trim();
  if (
    texto.length > 128 ||
    texto.includes("://") ||
    // URL sem esquema (host com pontos seguido de caminho, ou www.) também
    // é endereço, não referência opaca; "provedor/modelo.v2" segue válido.
    /^[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\//.test(texto) ||
    /^www\./i.test(texto) ||
    !/^[A-Za-z0-9][A-Za-z0-9._:/+-]*$/.test(texto)
  ) {
    throw new TypeError(campo + " deve ser uma referência opaca sem espaços.");
  }
  // Documento em qualquer grafia com os separadores permitidos (inclusive
  // `:`, `_` e `+`) ou embutido com prefixo/sufixo ("ref-<documento>"):
  // cada segmento de dígitos/separadores com 11 ou 14 dígitos e dígito
  // verificador válido é documento, não referência opaca.
  for (const segmento of texto.match(/[0-9]+(?:[._:/+-][0-9]+)*/g) ?? []) {
    const digitos = segmento.replace(/\D/g, "");
    if (
      (digitos.length === 11 || digitos.length === 14) &&
      documentoComDigitoValido(digitos)
    ) {
      throw new TypeError(campo + " deve ser uma referência opaca, não um documento.");
    }
  }
  return texto;
}

/** Exige timestamp ISO 8601 em UTC (sufixo Z) de uma data que existe. */
function timestampUtc(valor: string, campo: string): string {
  const texto = typeof valor === "string" ? valor.trim() : "";
  const partes = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(\.\d{1,3})?Z$/.exec(texto);
  if (!partes) {
    throw new TypeError(campo + " deve ser um timestamp ISO 8601 em UTC (sufixo Z).");
  }
  const [ano, mes, dia, hora, minuto, segundo] = partes.slice(1, 7).map(Number);
  // Date.UTC mapeia anos 0..99 para 1900..1999; setUTCFullYear atômico
  // confere a data no ano literal, inclusive 29/02 de ano bissexto antigo.
  const data = new Date(0);
  data.setUTCHours(hora, minuto, segundo, 0);
  data.setUTCFullYear(ano, mes - 1, dia);
  const existe =
    data.getUTCFullYear() === ano &&
    data.getUTCMonth() === mes - 1 &&
    data.getUTCDate() === dia &&
    data.getUTCHours() === hora &&
    data.getUTCMinutes() === minuto &&
    data.getUTCSeconds() === segundo;
  if (!existe) {
    throw new TypeError(campo + " deve ser um timestamp ISO 8601 em UTC (sufixo Z).");
  }
  return texto;
}

const CAMPOS_USO = ["tokensEntrada", "tokensSaida", "tokensEntradaCache"] as const;
const CAMPOS_ESTADO = ["limiteTokens", "consumidosTokens", "reservadosTokens"] as const;

export function totalizarTokens(uso: UsoTokens): number {
  exigirObjeto(uso, "uso de tokens");
  recusarCamposExtras(uso, CAMPOS_USO, "uso de tokens");
  const entrada = inteiroNaoNegativo(
    lerCampo(uso, "tokensEntrada", "uso de tokens") as number,
    "tokensEntrada",
  );
  const saida = inteiroNaoNegativo(
    lerCampo(uso, "tokensSaida", "uso de tokens") as number,
    "tokensSaida",
  );
  // Cache omitido (undefined) é zero; null é defeito do chamador, não omissão.
  // Leitura única: getter não troca o valor entre a checagem e a validação.
  const cacheBruto = lerCampo(uso, "tokensEntradaCache", "uso de tokens");
  const cache = inteiroNaoNegativo(
    cacheBruto === undefined ? 0 : (cacheBruto as number),
    "tokensEntradaCache",
  );
  if (cache > entrada) {
    throw new RangeError("tokensEntradaCache não pode superar tokensEntrada.");
  }
  const total = entrada + saida;
  if (!Number.isSafeInteger(total)) {
    throw new RangeError("total de tokens excede o inteiro seguro.");
  }
  return total;
}

const CAMPOS_REGISTRO = [
  "execucaoId",
  "usuarioRef",
  "projetoRef",
  "modeloRef",
  "tokensEntrada",
  "tokensSaida",
  "tokensEntradaCache",
  "registradoEm",
] as const;

/** Cria um registro mínimo: nunca recebe prompt, resposta, chave ou dado pessoal. */
export function criarRegistroUso(
  entrada: Omit<RegistroUso, "tokensTotais">,
): RegistroUso {
  exigirObjeto(entrada, "registro de uso");
  // Prompt/resposta/chave em campo extra é recusado, não ignorado em
  // silêncio: quem colou o conteúdo precisa saber que ele não entra.
  recusarCamposExtras(entrada, CAMPOS_REGISTRO, "registro de uso");
  // Cada campo é lido uma única vez: getter que muda entre a validação e
  // a montagem não gera registro inconsistente com o total validado.
  const execucaoId = lerCampo(entrada, "execucaoId", "registro de uso") as string;
  const usuarioRef = lerCampo(entrada, "usuarioRef", "registro de uso") as string;
  const projetoRef = lerCampo(entrada, "projetoRef", "registro de uso") as string;
  const modeloRef = lerCampo(entrada, "modeloRef", "registro de uso") as string;
  const tokensEntrada = inteiroNaoNegativo(
    lerCampo(entrada, "tokensEntrada", "registro de uso") as number,
    "tokensEntrada",
  );
  const tokensSaida = inteiroNaoNegativo(
    lerCampo(entrada, "tokensSaida", "registro de uso") as number,
    "tokensSaida",
  );
  // Chamador JavaScript pode omitir o cache apesar do tipo: normaliza para
  // zero em vez de persistir undefined; null é recusado como defeito.
  const cacheBruto = lerCampo(entrada, "tokensEntradaCache", "registro de uso");
  const tokensEntradaCache = inteiroNaoNegativo(
    cacheBruto === undefined ? 0 : (cacheBruto as number),
    "tokensEntradaCache",
  );
  const registradoEm = lerCampo(entrada, "registradoEm", "registro de uso") as string;
  const tokensTotais = totalizarTokens({
    tokensEntrada,
    tokensSaida,
    tokensEntradaCache,
  });
  return {
    execucaoId: referenciaOpaca(execucaoId, "execucaoId"),
    usuarioRef: referenciaOpaca(usuarioRef, "usuarioRef"),
    projetoRef: referenciaOpaca(projetoRef, "projetoRef"),
    modeloRef: referenciaOpaca(modeloRef, "modeloRef"),
    tokensEntrada,
    tokensSaida,
    tokensEntradaCache,
    tokensTotais,
    registradoEm: timestampUtc(registradoEm, "registradoEm"),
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
  exigirObjeto(estado, "estado da franquia");
  recusarCamposExtras(estado, CAMPOS_ESTADO, "estado da franquia");
  const limiteTokens = inteiroNaoNegativo(
    lerCampo(estado, "limiteTokens", "estado da franquia") as number,
    "limiteTokens",
  );
  const consumidosTokens = inteiroNaoNegativo(
    lerCampo(estado, "consumidosTokens", "estado da franquia") as number,
    "consumidosTokens",
  );
  const reservadosTokens = inteiroNaoNegativo(
    lerCampo(estado, "reservadosTokens", "estado da franquia") as number,
    "reservadosTokens",
  );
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
  exigirObjeto(estado, "estado da franquia");
  recusarCamposExtras(estado, CAMPOS_ESTADO, "estado da franquia");
  const limiteTokens = inteiroNaoNegativo(
    lerCampo(estado, "limiteTokens", "estado da franquia") as number,
    "limiteTokens",
  );
  const consumidosTokens = inteiroNaoNegativo(
    lerCampo(estado, "consumidosTokens", "estado da franquia") as number,
    "consumidosTokens",
  );
  const reservadosTokens = inteiroNaoNegativo(
    lerCampo(estado, "reservadosTokens", "estado da franquia") as number,
    "reservadosTokens",
  );
  const reserva = inteiroNaoNegativo(tokensReservados, "tokensReservados");
  const uso = inteiroNaoNegativo(usoRealTokens, "usoRealTokens");
  if (reserva > reservadosTokens) {
    throw new RangeError("tokensReservados excede a reserva em aberto.");
  }
  const novoConsumo = consumidosTokens + uso;
  if (!Number.isSafeInteger(novoConsumo)) {
    throw new RangeError("consumo de tokens excede o inteiro seguro.");
  }
  const restantes = reservadosTokens - reserva;
  const novoEstado = {
    limiteTokens,
    consumidosTokens: novoConsumo,
    reservadosTokens: restantes,
  };
  return {
    estado: novoEstado,
    // Forma algébrica exata de consumidos + restantes >= limite, sem soma
    // que possa passar do inteiro seguro perto do teto.
    pausada: novoConsumo >= limiteTokens - restantes,
    excedeuReserva: uso > reserva,
  };
}

/** O BYOK é restrito ao plano Premium; a autorização deve vir do servidor. */
export function permiteByok(plano: "free" | "premium"): boolean {
  return plano === "premium";
}
