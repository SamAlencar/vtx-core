import { criarPostProcessar } from "@/src/agentes/rotas/jobs";

// VTX-220: só o worker (Edge Function com JOBS_WORKER_TOKEN) chama esta rota.
// 60 s cobre o orçamento do laço (ORCAMENTO_WORKER_MS = 45 s) com folga e fica
// acima do corte de 55 s da Edge Function. Literal: o Next lê na análise estática.
export const maxDuration = 60;

export const POST = criarPostProcessar();
