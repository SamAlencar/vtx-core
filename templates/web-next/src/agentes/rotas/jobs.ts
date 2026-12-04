import { createHash, timingSafeEqual } from "node:crypto";
import { NextResponse } from "next/server";
import { z } from "zod";
import { usuarioDaRequisicao, type Usuario } from "@/lib/auth";
import { problema } from "@/lib/http/problema";
import { entradaAssistente } from "@/src/agentes/contrato";
import {
  processarProximo,
  type ExecutorJob,
  type JobAgente,
  type RepositorioJobs,
} from "@/src/agentes/jobs";
import { repositorioJobsPadrao } from "@/src/agentes/jobs/jobs-padrao";

export type DepsRotasJobs = {
  autenticar?: (req: Request) => Promise<Usuario | null>;
  repositorio?: RepositorioJobs;
  executores?: Record<string, ExecutorJob>;
  /** Token do worker; o padrão é JOBS_WORKER_TOKEN (só no servidor). */
  tokenWorker?: string;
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
 * POST /api/agentes/jobs/processar: chamado pela Edge Function
 * `disparar-worker-agente` (Supabase Cron). Processa até 5 jobs por chamada.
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
    const processados: Array<{ job_id: string; status: string }> = [];
    for (let i = 0; i < MAX_POR_CHAMADA; i += 1) {
      const job = await processarProximo({
        repositorio,
        executores: deps.executores,
      });
      if (!job) {
        break;
      }
      processados.push({ job_id: job.id, status: job.status });
    }
    return NextResponse.json({ processados });
  };
}
