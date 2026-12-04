import type { MensagemAgente, SessaoAgente } from "./index";

/** Quantas mensagens recentes `carregar` devolve por padrão (economia de contexto). */
export const LIMITE_MENSAGENS_PADRAO = 50;

/** A sessão existe e é de outro usuário. A rota responde 404, sem vazar a existência. */
export class ErroSessaoAlheia extends Error {
  constructor(sessaoId: string) {
    super(`sessão ${sessaoId} não pertence ao usuário`);
    this.name = "ErroSessaoAlheia";
  }
}

/**
 * Estado de sessão do agente. Escrita só no servidor (service_role ou RPC
 * `memoria_anexar`); o RLS do papel `authenticated` protege só a leitura.
 */
export interface RepositorioSessoes {
  /** Abre a sessão se preciso e anexa em ordem. Devolve a última ordem. Lança `ErroSessaoAlheia`. */
  anexar(
    sessaoId: string,
    usuarioId: string,
    agente: string,
    mensagens: MensagemAgente[],
  ): Promise<number>;
  /** Últimas `limite` mensagens, em ordem. `null` se não existe ou é de outro usuário. */
  carregar(sessaoId: string, usuarioId: string, limite?: number): Promise<SessaoAgente | null>;
}

type Linha = { usuarioId: string; agente: string; mensagens: MensagemAgente[] };

/** Para testes e desenvolvimento sem Supabase; some com o processo. */
export function repositorioSessoesEmMemoria(): RepositorioSessoes {
  const sessoes = new Map<string, Linha>();
  return {
    async anexar(sessaoId, usuarioId, agente, mensagens) {
      let s = sessoes.get(sessaoId);
      if (!s) {
        s = { usuarioId, agente, mensagens: [] };
        sessoes.set(sessaoId, s);
      }
      if (s.usuarioId !== usuarioId) {
        throw new ErroSessaoAlheia(sessaoId);
      }
      s.mensagens.push(...mensagens.map((m) => ({ ...m })));
      return s.mensagens.length;
    },
    async carregar(sessaoId, usuarioId, limite = LIMITE_MENSAGENS_PADRAO) {
      const s = sessoes.get(sessaoId);
      if (!s || s.usuarioId !== usuarioId) {
        return null;
      }
      return {
        id: sessaoId,
        agente: s.agente,
        mensagens: s.mensagens.slice(-Math.max(1, limite)).map((m) => ({ ...m })),
      };
    },
  };
}
