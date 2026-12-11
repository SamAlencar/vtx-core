import { createHash, timingSafeEqual } from "node:crypto";
import { NextResponse } from "next/server";
import { z } from "zod";
import { usuarioDaRequisicao, type Usuario } from "@/lib/auth";
import { problema } from "@/lib/http/problema";
import { entradaAssistente } from "@/src/agentes/contrato";
import { lerTimeoutMs } from "@/src/agentes/harness";
import {
  processarProximo,
  type ExecutorJob,
  type JobAgente,
  type RepositorioJobs,
} from "@/src/agentes/jobs";
import { TETO_JOBS_ABERTOS_POR_USUARIO } from "@/src/agentes/jobs/jobs";
import { repositorioJobsPadrao } from "@/src/agentes/jobs/jobs-padrao";

export type DepsRotasJobs = {
  autenticar?: (req: Request) => Promise<Usuario | null>;
  repositorio?: RepositorioJobs;
  executores?: Record<string, ExecutorJob>;
  /** Token do worker; o padrão é JOBS_WORKER_TOKEN (só no servidor). */
  tokenWorker?: string;
  /** Orçamento de tempo de uma chamada do worker (padrão ORCAMENTO_WORKER_MS). */
  orcamentoMs?: number;
  /** Prazo de um job; o padrão é AGENT_TIMEOUT_MS (harness). */
  timeoutJobMs?: number;
  /** Relógio em ms (testes). */
  agoraMs?: () => number;
  /** Teto de jobs em aberto por usuário no POST (padrão TETO_JOBS_ABERTOS_POR_USUARIO). */
  tetoAbertos?: number;
};

const entradaJob = entradaAssistente.extend({ agente: z.enum(["exemplo"]) });
const idJob = z.object({ id: z.string().uuid() });

export const saidaJob = z.object({
  job_id: z.string().uuid(),
  status: z.enum(["pendente", "processando", "concluido", "falhou"]),
  resultado: z.unknown().optional(),
  erro: z.string().optional(),
});

function corpo(j: JobAgente) {
  return saidaJob.parse({
    job_id: j.id,
    status: j.status,
    resultado: j.resultado,
    erro: j.erro,
  });
}

const naoAutenticado = () =>
  NextResponse.json(
    problema(
      401,
      "Não autenticado",
      "Envie Authorization: Bearer com a sessão do usuário.",
    ),
    {
      status: 401,
    },
  );

/** POST /api/agentes/jobs: enfileira e responde 202 com o job_id para a UI consultar. */
export function criarPostJob(deps: DepsRotasJobs = {}) {
  const autenticar = deps.autenticar ?? usuarioDaRequisicao;
  const repositorio = deps.repositorio ?? repositorioJobsPadrao;
  return async function POST(req: Request): Promise<Response> {
    const usuario = await autenticar(req);
    if (!usuario) {
      return naoAutenticado();
    }
    let bruto: unknown;
    try {
      bruto = await req.json();
    } catch {
      return NextResponse.json(
        problema(400, "JSON inválido", "O corpo precisa ser um JSON válido."),
        { status: 400 },
      );
    }
    const lido = entradaJob.safeParse(bruto);
    if (!lido.success) {
      return NextResponse.json(
        problema(422, "Entrada inválida", z.prettifyError(lido.error)),
        { status: 422 },
      );
    }
    // VTX-235: teto de jobs em aberto (pendente + processando) por usuário.
    const teto = deps.tetoAbertos ?? TETO_JOBS_ABERTOS_POR_USUARIO;
    if ((await repositorio.contarAbertos(usuario.id)) >= teto) {
      return NextResponse.json(
        problema(
          429,
          "Muitos jobs em aberto",
          `Você já tem ${teto} jobs pendentes ou em processamento. Aguarde algum terminar.`,
          "about:blank",
          { codigo: "LIMITE_JOBS_PENDENTES" },
        ),
        { status: 429 },
      );
    }
    const job = await repositorio.criar({
      id: crypto.randomUUID(),
      usuario_id: usuario.id,
      agente: lido.data.agente,
      entrada: { objetivo: lido.data.objetivo },
    });
    return NextResponse.json(corpo(job), { status: 202 });
  };
}

type ContextoId = { params: Promise<{ id: string }> };

/** GET /api/agentes/jobs/[id]: status do próprio job (404 para o de outro usuário). */
export function criarGetJob(deps: DepsRotasJobs = {}) {
  const autenticar = deps.autenticar ?? usuarioDaRequisicao;
  const repositorio = deps.repositorio ?? repositorioJobsPadrao;
  return async function GET(req: Request, ctx: ContextoId): Promise<Response> {
    const usuario = await autenticar(req);
    if (!usuario) {
      return naoAutenticado();
    }
    const lido = idJob.safeParse(await ctx.params);
    if (!lido.success) {
      return NextResponse.json(
        problema(422, "Entrada inválida", z.prettifyError(lido.error)),
        { status: 422 },
      );
    }
    const job = await repositorio.buscar(lido.data.id, usuario.id);
    if (!job) {
      return NextResponse.json(problema(404, "Job não encontrado"), {
        status: 404,
      });
    }
    return NextResponse.json(corpo(job));
  };
}

function tokenConfere(recebido: string, esperado: string): boolean {
  const h = (s: string) => createHash("sha256").update(s).digest();
  return timingSafeEqual(h(recebido), h(esperado));
}

const MAX_POR_CHAMADA = 5;

/**
 * Orçamento de uma chamada do worker. A Edge Function corta em 55 s e a rota
 * exporta `maxDuration = 60`: só reivindica job novo se ainda couber um job
 * inteiro (AGENT_TIMEOUT_MS) dentro de 45 s. Com o timeout padrão de 30 s isso
 * dá 1 job por chamada (2 só se o primeiro terminar em até 15 s), e a função
 * nunca é encerrada com job em `processando`.
 */
export const ORCAMENTO_WORKER_MS = 45_000;

/**
 * POST /api/agentes/jobs/processar: chamado pela Edge Function
 * `disparar-worker-agente` (Supabase Cron). Processa até 5 jobs por chamada,
 * dentro do orçamento de tempo (ORCAMENTO_WORKER_MS).
 */
export function criarPostProcessar(deps: DepsRotasJobs = {}) {
  const repositorio = deps.repositorio ?? repositorioJobsPadrao;
  return async function POST(req: Request): Promise<Response> {
    const esperado = deps.tokenWorker ?? process.env.JOBS_WORKER_TOKEN;
    if (!esperado) {
      return NextResponse.json(
        problema(
          503,
          "Worker desligado",
          "Defina JOBS_WORKER_TOKEN no servidor.",
        ),
        {
          status: 503,
        },
      );
    }
    const m = (req.headers.get("authorization") ?? "").match(
      /^Bearer\s+(.+)$/i,
    );
    if (!m || !tokenConfere(m[1], esperado)) {
      return NextResponse.json(
        problema(401, "Não autorizado", "Token do worker inválido."),
        { status: 401 },
      );
    }
    const orcamento = deps.orcamentoMs ?? ORCAMENTO_WORKER_MS;
    const timeoutJob = deps.timeoutJobMs ?? lerTimeoutMs();
    const agoraMs = deps.agoraMs ?? Date.now;
    if (timeoutJob > orcamento) {
      return NextResponse.json(
        problema(
          503,
          "Worker mal configurado",
          `AGENT_TIMEOUT_MS (${timeoutJob} ms) maior que o orçamento do worker (${orcamento} ms).`,
        ),
        { status: 503 },
      );
    }
    const inicio = agoraMs();
    const processados: Array<{ job_id: string; status: string }> = [];
    for (let i = 0; i < MAX_POR_CHAMADA; i += 1) {
      // Não reivindica job que talvez não termine antes do corte da função.
      if (agoraMs() - inicio + timeoutJob > orcamento) {
        break;
      }
      const job = await processarProximo({
        repositorio,
        executores: deps.executores,
        timeoutJobMs: timeoutJob,
      });
      if (!job) {
        break;
      }
      processados.push({ job_id: job.id, status: job.status });
    }
    return NextResponse.json({ processados });
  };
}
