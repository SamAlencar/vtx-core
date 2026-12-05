import type { SupabaseClient } from "@supabase/supabase-js";
import type { MensagemAgente } from "./index";
import { ErroSessaoAlheia, LIMITE_MENSAGENS_PADRAO, type RepositorioSessoes } from "./sessao";

/**
 * Repositório Supabase com o cliente service_role (`lib/supabase-admin.ts`).
 * Escreve só pela RPC `memoria_anexar` (security definer, ordem atômica) e
 * lê filtrando o dono no código, já que o service_role ignora o RLS.
 */
export function repositorioSessoesSupabase(cliente: SupabaseClient): RepositorioSessoes {
  return {
    async anexar(sessaoId, usuarioId, agente, mensagens) {
      const { data, error } = await cliente.rpc("memoria_anexar", {
        p_execucao_id: sessaoId,
        p_usuario_id: usuarioId,
        p_agente: agente,
        p_mensagens: mensagens.map((m) => ({ papel: m.papel, texto: m.texto })),
      });
      if (error) {
        if (/não pertence/.test(error.message)) {
          throw new ErroSessaoAlheia(sessaoId);
        }
        throw new Error(`memoria_anexar: ${error.message}`);
      }
      if (typeof data !== "number") {
        throw new Error("memoria_anexar: resposta sem ordem");
      }
      return data;
    },

    async carregar(sessaoId, usuarioId, limite = LIMITE_MENSAGENS_PADRAO) {
      const sessao = await cliente
        .from("execucoes_agente")
        .select("id, agente")
        .eq("id", sessaoId)
        .eq("usuario_id", usuarioId)
        .maybeSingle();
      if (sessao.error) {
        throw new Error(`carregar sessão: ${sessao.error.message}`);
      }
      if (!sessao.data) {
        return null;
      }
      const msgs = await cliente
        .from("mensagens_agente")
        .select("ordem, papel, texto")
        .eq("execucao_id", sessaoId)
        .eq("usuario_id", usuarioId)
        .order("ordem", { ascending: false })
        .limit(Math.max(1, limite));
      if (msgs.error) {
        throw new Error(`carregar mensagens: ${msgs.error.message}`);
      }
      const linhas = (msgs.data ?? []) as Array<MensagemAgente & { ordem: number }>;
      return {
        id: sessaoId,
        agente: (sessao.data as { agente: string }).agente,
        mensagens: linhas
          .slice()
          .reverse()
          .map((l) => ({ papel: l.papel, texto: l.texto })),
      };
    },
  };
}
