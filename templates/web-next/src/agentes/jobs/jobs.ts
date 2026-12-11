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

/** VTX-235: retomada de job preso em `processando`. */
export type OpcoesReivindicar = {
  /** `processando` com `iniciado_em` anterior a isto é considerado abandonado. */
  abandonadoAntes: string;
  /** Tentativas máximas; abandonado com `tentativas` neste teto vira `falhou`. */
  maxTentativas: number;
};

/** Prazo de abandono = 2 × AGENT_TIMEOUT_MS (acima do orçamento de 45 s do worker). */
export const FATOR_PRAZO_ABANDONO = 2;
export const MAX_TENTATIVAS_JOB = 3;
export const ERRO_JOB_ABANDONADO = "TIMEOUT: job abandonado";
/** Jobs `pendente` + `processando` por usuário aceitos por POST /api/agentes/jobs. */
export const TETO_JOBS_ABERTOS_POR_USUARIO = 5;

export function prazoAbandonoMs(timeoutJobMs: number): number {
  return FATOR_PRAZO_ABANDONO * timeoutJobMs;
}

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
  /**
   * Job pendente mais antigo, já marcado `processando`; `null` se a fila está vazia.
   * Com `opcoes` (VTX-235), antes marca `falhou` os abandonados no teto de tentativas
   * e também pode retomar um abandonado abaixo do teto.
   */
  reivindicar(
    em: string,
    opcoes?: OpcoesReivindicar,
  ): Promise<JobAgente | null>;
  /** Com `tentativas`, só conclui se o job ainda está nessa tentativa (cerca). */
  concluir(
    id: string,
    desfecho: DesfechoJob,
    tentativas?: number,
  ): Promise<JobAgente>;
  /** Jobs `pendente` ou `processando` do usuário (teto de jobs em aberto). */
  contarAbertos(usuarioId: string): Promise<number>;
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
    async reivindicar(em, opcoes) {
      const abandonado = (x: JobAgente) =>
        opcoes !== undefined &&
        x.status === "processando" &&
        x.iniciado_em !== undefined &&
        Date.parse(x.iniciado_em) < Date.parse(opcoes.abandonadoAntes);
      if (opcoes) {
        for (const x of jobs.values()) {
          if (abandonado(x) && x.tentativas >= opcoes.maxTentativas) {
            x.status = "falhou";
            delete x.resultado;
            x.erro = ERRO_JOB_ABANDONADO;
            x.concluido_em = agora().toISOString();
          }
        }
      }
      const j = [...jobs.values()]
        .filter(
          (x) =>
            x.status === "pendente" ||
            (opcoes !== undefined &&
              abandonado(x) &&
              x.tentativas < opcoes.maxTentativas),
        )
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
    async contarAbertos(usuarioId) {
      return [...jobs.values()].filter(
        (x) =>
          x.usuario_id === usuarioId &&
          (x.status === "pendente" || x.status === "processando"),
      ).length;
    },
    async concluir(id, d, tentativas) {
      const j = jobs.get(id);
      if (
        !j ||
        j.status !== "processando" ||
        (tentativas !== undefined && j.tentativas !== tentativas)
      ) {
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
