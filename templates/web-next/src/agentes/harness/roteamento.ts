/**
 * Política determinística de seleção de classe de modelo.
 * Não importa SDK nem chama provedor: recebe modelos já configurados e devolve
 * a referência selecionada. Fallback, autorização, região e retenção continuam
 * decisões explícitas do chamador.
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

function inteiroPositivo(valor: number, campo: string): number {
  if (!Number.isSafeInteger(valor) || valor <= 0) {
    throw new RangeError(campo + " deve ser um inteiro positivo.");
  }
  return valor;
}

function inteiroNaoNegativo(valor: number, campo: string): number {
  if (!Number.isSafeInteger(valor) || valor < 0) {
    throw new RangeError(campo + " deve ser um inteiro não negativo.");
  }
  return valor;
}

/** Roteia somente pedidos inequivocamente simples para a classe pequena. */
export function rotearModelo<Modelo>(
  pedido: PedidoRoteamento,
  modelos: ModelosRoteamento<Modelo>,
  config: ConfigRoteamento = {},
): RotaRoteamento<Modelo> {
  const tools = inteiroNaoNegativo(pedido.tools, "tools");
  const caracteres = inteiroNaoNegativo(pedido.caracteres, "caracteres");
  const limiar = inteiroPositivo(config.limiarCaracteres ?? 4_000, "limiarCaracteres");
  const tokensPequeno = inteiroPositivo(config.tokensPequeno ?? 800, "tokensPequeno");
  const tokensGrande = inteiroPositivo(config.tokensGrande ?? 4_000, "tokensGrande");

  let motivo: RotaRoteamento<Modelo>["motivo"] = "pedido-estruturado-curto";
  if (!pedido.estruturado) motivo = "pedido-nao-estruturado";
  else if (pedido.raciocinioMultietapas) motivo = "raciocinio-multietapas";
  else if (pedido.contextoLongo) motivo = "contexto-longo";
  else if (pedido.saidaComplexa) motivo = "saida-complexa";
  else if (tools > 1) motivo = "multiplas-tools";
  else if (caracteres >= limiar) motivo = "fora-do-limiar";

  const classe = motivo === "pedido-estruturado-curto" ? "pequeno" : "grande";
  return {
    classe,
    modelo: modelos[classe],
    maxTokens: classe === "pequeno" ? tokensPequeno : tokensGrande,
    motivo,
  };
}
