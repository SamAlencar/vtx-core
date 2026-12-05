/**
 * Memória de sessão do agente (VTX-216). Tabelas em
 * `supabase/migrations/20261204000000_memoria_sessao.sql`; repositórios em
 * `sessao.ts` (memória) e `sessao-supabase.ts` (service_role).
 */
export type MensagemAgente = {
  papel: "usuario" | "assistente";
  texto: string;
};

export type SessaoAgente = {
  id: string;
  agente?: string;
  mensagens: MensagemAgente[];
};

export function sessaoVazia(id: string): SessaoAgente {
  return { id, mensagens: [] };
}

export {
  LIMITE_MENSAGENS_PADRAO,
  ErroSessaoAlheia,
  repositorioSessoesEmMemoria,
  type RepositorioSessoes,
} from "./sessao";
export { repositorioSessoesSupabase } from "./sessao-supabase";
