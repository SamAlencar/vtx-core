// VTX-226: rate limit por usuário em memória (janela fixa), igual ao do
// template de API (templates/api/src/http/limite.ts). Vale por instância do
// processo: com várias instâncias ou serverless, cada uma conta à parte.
export type OpcoesLimite = {
  maximo: number;
  janelaMs: number;
  agora?: () => number;
};

export type Limitador = (chave: string) => number;

export function criarLimitador(o: OpcoesLimite): Limitador {
  const agora = o.agora ?? Date.now;
  const janelas = new Map<string, { inicio: number; usadas: number }>();
  /** Devolve 0 se pode seguir; senão, os segundos até a janela renovar. */
  return (chave: string): number => {
    const t = agora();
    let j = janelas.get(chave);
    if (!j || t - j.inicio >= o.janelaMs) {
      if (janelas.size > 10_000) {
        for (const [k, v] of janelas) {
          if (t - v.inicio >= o.janelaMs) {
            janelas.delete(k);
          }
        }
      }
      j = { inicio: t, usadas: 0 };
      janelas.set(chave, j);
    }
    j.usadas += 1;
    return j.usadas > o.maximo
      ? Math.max(1, Math.ceil((j.inicio + o.janelaMs - t) / 1000))
      : 0;
  };
}
