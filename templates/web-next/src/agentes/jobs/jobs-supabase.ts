import type { SupabaseClient } from "@supabase/supabase-js";
import type { JobAgente, RepositorioJobs, StatusJob } from "./jobs";

type Linha = {
  id: string | null;
  usuario_id: string;
  agente: string;
  entrada: unknown;
  status: StatusJob;
  resultado?: unknown;
  erro?: string | null;
  tentativas: number;
  criado_em: string;
  iniciado_em?: string | null;
  concluido_em?: string | null;
};

/** O composto nulo do PostgREST chega como objeto com `id: null` (ver acaoDaRpc). */
export function jobDaLinha(data: unknown): JobAgente | null {
  if (!data || typeof data !== "object" || (data as Linha).id == null) {
    return null;
  }
  const l = data as Linha;
  return {
    id: l.id as string,
    usuario_id: l.usuario_id,
    agente: l.agente,
    entrada: l.entrada,
    status: l.status,
    tentativas: l.tentativas,
    criado_em: l.criado_em,
    ...(l.resultado != null ? { resultado: l.resultado } : {}),
    ...(l.erro ? { erro: l.erro } : {}),
    ...(l.iniciado_em ? { iniciado_em: l.iniciado_em } : {}),
    ...(l.concluido_em ? { concluido_em: l.concluido_em } : {}),
  };
}

const COLUNAS =
  "id, usuario_id, agente, entrada, status, resultado, erro, tentativas, criado_em, iniciado_em, concluido_em";

/** Cliente service_role (`lib/supabase-admin.ts`); lê filtrando o dono no código. */
export function repositorioJobsSupabase(
  cliente: SupabaseClient,
): RepositorioJobs {
  return {
    async criar(j) {
      const { data, error } = await cliente
        .from("jobs_agente")
        .insert(j)
        .select(COLUNAS)
        .single();
      if (error) {
        throw new Error(`criar job: ${error.message}`);
      }
      const job = jobDaLinha(data);
      if (!job) {
        throw new Error("criar job: resposta sem id");
      }
      return job;
    },
    async buscar(id, usuarioId) {
      const { data, error } = await cliente
        .from("jobs_agente")
        .select(COLUNAS)
        .eq("id", id)
        .eq("usuario_id", usuarioId)
        .maybeSingle();
      if (error) {
        throw new Error(`buscar job: ${error.message}`);
      }
      return jobDaLinha(data);
    },
    async reivindicar(em) {
      const { data, error } = await cliente.rpc("jobs_reivindicar", {
        p_em: em,
      });
      if (error) {
        throw new Error(`jobs_reivindicar: ${error.message}`);
      }
      return jobDaLinha(data);
    },
    async concluir(id, d) {
      const { data, error } = await cliente.rpc("jobs_concluir", {
        p_id: id,
        p_status: d.status,
        p_resultado: d.status === "concluido" ? d.resultado : null,
        p_erro: d.status === "falhou" ? d.erro : null,
      });
      if (error) {
        throw new Error(`jobs_concluir: ${error.message}`);
      }
      const job = jobDaLinha(data);
      if (!job) {
        throw new Error("jobs_concluir: resposta sem id");
      }
      return job;
    },
  };
}
