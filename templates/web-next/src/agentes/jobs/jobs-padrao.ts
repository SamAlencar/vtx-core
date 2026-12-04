import { supabaseAdmin } from "@/lib/supabase-admin";
import { repositorioJobsEmMemoria, type RepositorioJobs } from "./jobs";
import { repositorioJobsSupabase } from "./jobs-supabase";

/** Supabase com service_role quando a chave existe; senão memória por processo (dev e testes). */
export function criarRepositorioJobsPadrao(
  admin: ReturnType<typeof supabaseAdmin> = supabaseAdmin(),
): RepositorioJobs {
  return admin ? repositorioJobsSupabase(admin) : repositorioJobsEmMemoria();
}

export const repositorioJobsPadrao: RepositorioJobs =
  criarRepositorioJobsPadrao();
