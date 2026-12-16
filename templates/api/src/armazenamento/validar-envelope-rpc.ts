/** Valida a estrutura externa do envelope RPC sem propagar falhas de introspecção. */
export function ehEnvelopeRpcValido(resposta: unknown): boolean {
  try {
    return resposta !== null && typeof resposta === "object" && !Array.isArray(resposta);
  } catch {
    // Array.isArray pode lançar TypeError ao receber um Proxy revogado.
    return false;
  }
}
