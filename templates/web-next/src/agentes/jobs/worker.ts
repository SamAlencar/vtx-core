import { z } from "zod";
import { entradaAssistente, saidaAssistente } from "@/src/agentes/contrato";
import {
  ErroAgente,
  lerTimeoutMs,
  type ResultadoAgente,
} from "@/src/agentes/harness";
import { executarExemplo } from "@/src/agentes/servicos/exemplo";
import {
  MAX_TENTATIVAS_JOB,
  prazoAbandonoMs,
  type DesfechoJob,
  type JobAgente,
  type RepositorioJobs,
} from "./jobs";

export type ExecutorJob = (
  entrada: unknown,
) => Promise<ResultadoAgente<unknown>>;

/** Agentes que aceitam job. A entrada é validada de novo aqui (veio do banco). */
export const executoresPadrao: Record<string, ExecutorJob> = {
  exemplo: (entrada) =>
    executarExemplo({ objetivo: entradaAssistente.parse(entrada).objetivo }),
};

export type PedidoWorker = {
  repositorio: RepositorioJobs;
  executores?: Record<string, ExecutorJob>;
  /** Schema do resultado gravado; o padrão é o contrato do assistente. */
  saida?: z.ZodType;
  agora?: () => Date;
  /** Prazo de um job; o padrão é AGENT_TIMEOUT_MS. Abandono = 2 × este valor. */
  timeoutJobMs?: number;
};

function mensagemDeErro(erro: unknown): string {
  // ERRO_INTERNO pode trazer mensagem de tool ou do zod: fica só no log.
  if (erro instanceof ErroAgente && erro.codigo !== "ERRO_INTERNO") {
    return `${erro.codigo}: ${erro.message}`;
  }
  if (erro instanceof z.ZodError) {
    return "PARAMETRO_INVALIDO: entrada do job fora do contrato";
  }
  // Não grava detalhe interno no job (a UI do usuário lê este campo).
  return "ERRO_INTERNO: falha ao executar o job";
}

/**
 * Conclui só se o job ainda está na tentativa que este worker pegou (VTX-235).
 * Se o job foi retomado por outro worker, a conclusão atrasada é descartada e
 * o worker devolve o job como está no repositório.
 */
async function concluir(
  repositorio: RepositorioJobs,
  job: JobAgente,
  desfecho: DesfechoJob,
): Promise<JobAgente> {
  try {
    return await repositorio.concluir(job.id, desfecho, job.tentativas);
  } catch (erro) {
    const atual = await repositorio.buscar(job.id, job.usuario_id);
    if (atual && atual.tentativas !== job.tentativas) {
      console.warn(
        JSON.stringify({
          nivel: "warn",
          origem: "worker-jobs",
          job_id: job.id,
          mensagem: `conclusão da tentativa ${job.tentativas} descartada; job retomado (tentativa ${atual.tentativas})`,
        }),
      );
      return atual;
    }
    throw erro;
  }
}

/**
 * Reivindica o job pendente mais antigo, executa o agente e grava o desfecho.
 * Devolve o job concluído ou que falhou; `null` se a fila estava vazia.
 */
export async function processarProximo(
  p: PedidoWorker,
): Promise<JobAgente | null> {
  const agora = p.agora ?? (() => new Date());
  const executores = p.executores ?? executoresPadrao;
  const saida = p.saida ?? saidaAssistente;

  const em = agora();
  const timeoutJobMs = p.timeoutJobMs ?? lerTimeoutMs();
  const job = await p.repositorio.reivindicar(em.toISOString(), {
    abandonadoAntes: new Date(
      em.getTime() - prazoAbandonoMs(timeoutJobMs),
    ).toISOString(),
    maxTentativas: MAX_TENTATIVAS_JOB,
  });
  if (!job) {
    return null;
  }
  const executar = executores[job.agente];
  if (!executar) {
    return concluir(p.repositorio, job, {
      status: "falhou",
      erro: `FUNCAO_DESCONHECIDA: agente ${job.agente}`,
    });
  }
  try {
    const r = await executar(job.entrada);
    if (r.status === "PENDENTE_APROVACAO") {
      return concluir(p.repositorio, job, {
        status: "falhou",
        erro: "REGRA_VIOLADA: tool crítica exige aprovação; use a rota síncrona",
      });
    }
    const lido = saida.safeParse({
      texto: r.texto,
      trace_id: r.trace_id,
      passos: r.passos,
      toolsChamadas: r.toolsChamadas,
      dados: r.dados,
    });
    if (!lido.success) {
      return concluir(p.repositorio, job, {
        status: "falhou",
        erro: "REGRA_VIOLADA: resultado fora do schema",
      });
    }
    return concluir(p.repositorio, job, {
      status: "concluido",
      resultado: lido.data,
    });
  } catch (erro) {
    console.error(
      JSON.stringify({
        nivel: "error",
        origem: "worker-jobs",
        job_id: job.id,
        mensagem: erro instanceof Error ? erro.message : String(erro),
      }),
    );
    return concluir(p.repositorio, job, {
      status: "falhou",
      erro: mensagemDeErro(erro),
    });
  }
}
