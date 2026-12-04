/**
 * Jobs de agente (VTX-220): execução longa fora da requisição.
 * Tabela e RPCs em `supabase/migrations/20261204010000_jobs_agente.sql`.
 */
export type StatusJob = "pendente" | "processando" | "concluido" | "falhou";

export type JobAgente = {
  id: string;
  usuario_id: string;
  agente: string;
  entrada: unknown;
  status: StatusJob;
  resultado?: unknown;
  erro?: string;
  tentativas: number;
  criado_em: string;
  iniciado_em?: string;
  concluido_em?: string;
};

export type DesfechoJob =
  | { status: "concluido"; resultado: unknown }
  | { status: "falhou"; erro: string };

export interface RepositorioJobs {
  criar(job: {
    id: string;
    usuario_id: string;
    agente: string;
    entrada: unknown;
  }): Promise<JobAgente>;
  /** Só o job do próprio usuário; `null` se não existe ou é de outro. */
  buscar(id: string, usuarioId: string): Promise<JobAgente | null>;
  /** Job pendente mais antigo, já marcado `processando`; `null` se a fila está vazia. */
  reivindicar(em: string): Promise<JobAgente | null>;
  concluir(id: string, desfecho: DesfechoJob): Promise<JobAgente>;
}

/** Para testes e desenvolvimento sem Supabase; some com o processo. */
export function repositorioJobsEmMemoria(
  agora: () => Date = () => new Date(),
): RepositorioJobs {
  const jobs = new Map<string, JobAgente>();
  const copia = (j: JobAgente) => structuredClone(j);
  return {
    async criar(j) {
      const novo: JobAgente = {
        ...j,
        status: "pendente",
        tentativas: 0,
        criado_em: agora().toISOString(),
      };
      jobs.set(j.id, novo);
      return copia(novo);
    },
    async buscar(id, usuarioId) {
      const j = jobs.get(id);
      return j && j.usuario_id === usuarioId ? copia(j) : null;
    },
    async reivindicar(em) {
      const j = [...jobs.values()]
        .filter((x) => x.status === "pendente")
        .sort(
          (a, b) =>
            a.criado_em.localeCompare(b.criado_em) || a.id.localeCompare(b.id),
        )[0];
      if (!j) {
        return null;
      }
      j.status = "processando";
      j.iniciado_em = em;
      j.tentativas += 1;
      return copia(j);
    },
    async concluir(id, d) {
      const j = jobs.get(id);
      if (!j || j.status !== "processando") {
        throw new Error(`job ${id} não está em processando`);
      }
      j.status = d.status;
      if (d.status === "concluido") {
        j.resultado = d.resultado;
      } else {
        j.erro = d.erro;
      }
      j.concluido_em = agora().toISOString();
      return copia(j);
    },
  };
}
