// Monta o app com as rotas do contrato. Testes e servidor usam esta função.
import { gerarDocumento } from "./contrato/openapi.ts";
import { rotas } from "./contrato/rotas.ts";
import { criarApp, type OpcoesApp } from "./http/app.ts";
import { RepositorioItensMemoria, type RepositorioItens } from "./itens/repositorio.ts";

export function criarAppPadrao(extra: { repositorio?: RepositorioItens; log?: OpcoesApp["log"] } = {}) {
  return criarApp({
    rotas,
    documento: gerarDocumento(rotas),
    contexto: { repositorio: extra.repositorio ?? new RepositorioItensMemoria() },
    ...(extra.log && { log: extra.log }),
  });
}
