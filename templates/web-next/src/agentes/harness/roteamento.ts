/**
 * Política determinística de seleção de classe de modelo.
 * Não importa SDK nem chama provedor: recebe modelos já configurados e devolve
 * a referência selecionada. Fallback, autorização, região e retenção continuam
 * decisões explícitas do chamador.
 *
 * A validação é também de runtime (VTX-148): pedido/configuração vindos de
 * JSON ou de outro chamador sem tipos não podem rebaixar a rota por coerção
 * (por exemplo, `estruturado: "false"`), selecionar modelo ausente nem
 * inverter o orçamento entre as classes. Cada campo é lido uma única vez,
 * para um getter não trocar o valor entre a validação e a decisão.
 */
export type PedidoRoteamento = Readonly<{
  tools: number;
  caracteres: number;
  estruturado: boolean;
  contextoLongo?: boolean;
  raciocinioMultietapas?: boolean;
  saidaComplexa?: boolean;
}>;

export type ModelosRoteamento<Modelo> = Readonly<{ pequeno: Modelo; grande: Modelo }>;

export type ConfigRoteamento = Readonly<{
  limiarCaracteres?: number;
  tokensPequeno?: number;
  tokensGrande?: number;
}>;

export type RotaRoteamento<Modelo> = Readonly<{
  classe: "pequeno" | "grande";
  modelo: Modelo;
  maxTokens: number;
  motivo:
    | "pedido-estruturado-curto"
    | "pedido-nao-estruturado"
    | "multiplas-tools"
    | "contexto-longo"
    | "raciocinio-multietapas"
    | "saida-complexa"
    | "fora-do-limiar";
}>;

function objeto(valor: unknown, campo: string): Record<string, unknown> {
  if (!valor || typeof valor !== "object" || Array.isArray(valor)) {
    throw new TypeError(campo + " deve ser um objeto.");
  }
  return valor as Record<string, unknown>;
}

function inteiroPositivo(valor: unknown, campo: string): number {
  if (typeof valor !== "number" || !Number.isSafeInteger(valor) || valor <= 0) {
    throw new RangeError(campo + " deve ser um inteiro positivo.");
  }
  return valor;
}

function inteiroNaoNegativo(valor: unknown, campo: string): number {
  if (typeof valor !== "number" || !Number.isSafeInteger(valor) || valor < 0) {
    throw new RangeError(campo + " deve ser um inteiro não negativo.");
  }
  return valor;
}

function booleano(valor: unknown, campo: string): boolean {
  if (typeof valor !== "boolean") {
    throw new TypeError(campo + " deve ser booleano.");
  }
  return valor;
}

function booleanoOpcional(valor: unknown, campo: string): boolean {
  if (valor === undefined) return false;
  return booleano(valor, campo);
}

function lerCampo(
  objetoBruto: Record<string, unknown>,
  campo: string,
): unknown {
  try {
    return objetoBruto[campo];
  } catch {
    // Getter que lança é campo fora do contrato, sem ecoar a mensagem.
    throw new TypeError(campo + " deve ser um valor válido.");
  }
}

function modeloPresente<Modelo>(valor: unknown, campo: string): Modelo {
  // Modelo é referência textual ou objeto/função do provedor configurado;
  // ausência disfarçada (false/0/lista/String vazia) não seleciona rota.
  const textual =
    typeof valor === "string" ||
    (typeof valor === "object" &&
      valor !== null &&
      Object.prototype.toString.call(valor) === "[object String]");
  if (textual && String(valor).trim().length === 0) {
    throw new TypeError(campo + " deve ser informado.");
  }
  if (
    !textual &&
    typeof valor !== "function" &&
    (typeof valor !== "object" || valor === null || Array.isArray(valor))
  ) {
    throw new TypeError(campo + " deve ser informado.");
  }
  return valor as Modelo;
}

/** Roteia somente pedidos inequivocamente simples para a classe pequena. */
export function rotearModelo<Modelo>(
  pedido: PedidoRoteamento,
  modelos: ModelosRoteamento<Modelo>,
  config: ConfigRoteamento = {},
): RotaRoteamento<Modelo> {
  const pedidoBruto = objeto(pedido, "pedido");
  const modelosBrutos = objeto(modelos, "modelos");
  const configBruta = objeto(config, "config");

  // Leitura única de cada campo: a decisão usa exatamente o que foi validado.
  const tools = inteiroNaoNegativo(lerCampo(pedidoBruto, "tools"), "tools");
  const caracteres = inteiroNaoNegativo(lerCampo(pedidoBruto, "caracteres"), "caracteres");
  const estruturado = booleano(lerCampo(pedidoBruto, "estruturado"), "estruturado");
  const contextoLongo = booleanoOpcional(lerCampo(pedidoBruto, "contextoLongo"), "contextoLongo");
  const raciocinioMultietapas = booleanoOpcional(
    lerCampo(pedidoBruto, "raciocinioMultietapas"),
    "raciocinioMultietapas",
  );
  const saidaComplexa = booleanoOpcional(lerCampo(pedidoBruto, "saidaComplexa"), "saidaComplexa");
  const modeloPequeno = modeloPresente<Modelo>(lerCampo(modelosBrutos, "pequeno"), "modelos.pequeno");
  const modeloGrande = modeloPresente<Modelo>(lerCampo(modelosBrutos, "grande"), "modelos.grande");
  const limiarBruto = lerCampo(configBruta, "limiarCaracteres");
  const tokensPequenoBruto = lerCampo(configBruta, "tokensPequeno");
  const tokensGrandeBruto = lerCampo(configBruta, "tokensGrande");
  const limiar = inteiroPositivo(
    limiarBruto === undefined ? 4_000 : limiarBruto,
    "limiarCaracteres",
  );
  const tokensPequeno = inteiroPositivo(
    tokensPequenoBruto === undefined ? 800 : tokensPequenoBruto,
    "tokensPequeno",
  );
  const tokensGrande = inteiroPositivo(
    tokensGrandeBruto === undefined ? 4_000 : tokensGrandeBruto,
    "tokensGrande",
  );
  if (tokensPequeno > tokensGrande) {
    throw new RangeError(
      "tokensPequeno deve ser menor ou igual a tokensGrande.",
    );
  }

  let motivo: RotaRoteamento<Modelo>["motivo"] = "pedido-estruturado-curto";
  if (!estruturado) motivo = "pedido-nao-estruturado";
  else if (raciocinioMultietapas) motivo = "raciocinio-multietapas";
  else if (contextoLongo) motivo = "contexto-longo";
  else if (saidaComplexa) motivo = "saida-complexa";
  else if (tools > 1) motivo = "multiplas-tools";
  else if (caracteres >= limiar) motivo = "fora-do-limiar";

  const classe = motivo === "pedido-estruturado-curto" ? "pequeno" : "grande";
  return Object.freeze({
    classe,
    modelo: classe === "pequeno" ? modeloPequeno : modeloGrande,
    maxTokens: classe === "pequeno" ? tokensPequeno : tokensGrande,
    motivo,
  });
}
