export const LIMITE_PADRAO_EXPIRACAO_RESERVAS = 250;
export const LIMITE_MAXIMO_EXPIRACAO_RESERVAS = 1_000;

type RespostaRpc = {
  data: unknown;
  error: unknown | null;
};

export type DependenciasExpiracaoReservas = {
  /** Deve ser fornecido exclusivamente pelo backend com service_role. */
  rpc(
    nome: "vtx_storage_expirar_reservas_lote",
    argumentos: { p_limite: number },
  ): Promise<RespostaRpc>;
};

/**
 * Adaptador server-side para a RPC de expiração em lote.
 *
 * Não agenda execuções, não cria cliente Supabase, não lê ambiente e não
 * registra dados. O chamador injeta um cliente confiável já configurado.
 */
export async function expirarReservasLote(
  deps: DependenciasExpiracaoReservas,
  limite = LIMITE_PADRAO_EXPIRACAO_RESERVAS,
): Promise<number> {
  if (
    !Number.isSafeInteger(limite) ||
    limite < 1 ||
    limite > LIMITE_MAXIMO_EXPIRACAO_RESERVAS
  ) {
    throw new Error("limite de expiração deve ser um inteiro entre 1 e 1000");
  }

  let rpc: DependenciasExpiracaoReservas["rpc"];
  try {
    if (deps === null || typeof deps !== "object" || Array.isArray(deps)) {
      throw new Error("dependência inválida");
    }
    rpc = deps.rpc;
    if (typeof rpc !== "function") {
      throw new Error("dependência inválida");
    }
  } catch {
    throw new Error("dependência RPC de expiração inválida");
  }

  let resposta: RespostaRpc;
  try {
    resposta = await rpc.call(deps, "vtx_storage_expirar_reservas_lote", {
      p_limite: limite,
    });
  } catch {
    throw new Error("RPC de expiração de reservas indisponível");
  }

  let envelopeValido: boolean;
  try {
    // Array.isArray pode lançar TypeError ao receber um Proxy revogado.
    envelopeValido =
      resposta !== null && typeof resposta === "object" && !Array.isArray(resposta);
  } catch {
    throw new Error("resposta inválida da RPC de expiração de reservas");
  }
  if (!envelopeValido) {
    throw new Error("resposta inválida da RPC de expiração de reservas");
  }

  let erroRpc: unknown;
  let dadosRpc: unknown;
  try {
    // Respostas injetadas podem ser objetos não-JSON (ex.: getters/proxies).
    // Falhas ao ler propriedades também são tratadas como envelope inválido.
    erroRpc = resposta.error;
    dadosRpc = resposta.data;
  } catch {
    throw new Error("resposta inválida da RPC de expiração de reservas");
  }

  if (erroRpc !== null && erroRpc !== undefined) {
    throw new Error("RPC de expiração de reservas indisponível");
  }
  if (
    typeof dadosRpc !== "number" ||
    !Number.isSafeInteger(dadosRpc) ||
    dadosRpc < 0 ||
    dadosRpc > limite
  ) {
    throw new Error("resposta inválida da RPC de expiração de reservas");
  }
  return dadosRpc;
}
