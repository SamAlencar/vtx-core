import { z } from "zod";
import { entradaAssistente, saidaAssistente } from "@/src/agentes/contrato";
import { ErroAgente, type ResultadoAgente } from "@/src/agentes/harness";
import { executarExemplo } from "@/src/agentes/servicos/exemplo";
import type { JobAgente, RepositorioJobs } from "./jobs";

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
 * Reivindica o job pendente mais antigo, executa o agente e grava o desfecho.
 * Devolve o job concluído ou que falhou; `null` se a fila estava vazia.
 */
export async function processarProximo(
  p: PedidoWorker,
): Promise<JobAgente | null> {
  const agora = p.agora ?? (() => new Date());
  const executores = p.executores ?? executoresPadrao;
  const saida = p.saida ?? saidaAssistente;

  const job = await p.repositorio.reivindicar(agora().toISOString());
  if (!job) {
    return null;
  }
  const executar = executores[job.agente];
  if (!executar) {
    return p.repositorio.concluir(job.id, {
      status: "falhou",
      erro: `FUNCAO_DESCONHECIDA: agente ${job.agente}`,
    });
  }
  try {
    const r = await executar(job.entrada);
    if (r.status === "PENDENTE_APROVACAO") {
      return p.repositorio.concluir(job.id, {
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
      return p.repositorio.concluir(job.id, {
        status: "falhou",
        erro: "REGRA_VIOLADA: resultado fora do schema",
      });
    }
    return p.repositorio.concluir(job.id, {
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
    return p.repositorio.concluir(job.id, {
      status: "falhou",
      erro: mensagemDeErro(erro),
    });
  }
}
