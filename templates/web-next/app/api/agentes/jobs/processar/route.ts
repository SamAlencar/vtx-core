import { criarPostProcessar } from "@/src/agentes/rotas/jobs";

// VTX-220: só o worker (Edge Function com JOBS_WORKER_TOKEN) chama esta rota.
export const POST = criarPostProcessar();
