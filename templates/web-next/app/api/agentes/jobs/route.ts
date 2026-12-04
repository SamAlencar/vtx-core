import { criarPostJob } from "@/src/agentes/rotas/jobs";

// VTX-220: enfileira um job de agente; a UI consulta GET /api/agentes/jobs/[id].
export const POST = criarPostJob();
