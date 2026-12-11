import { criarPost } from "@/src/agentes/rotas/agente";

// VTX-226: exige usuário autenticado e limita por usuário antes de usar o modelo.
export const POST = criarPost();
