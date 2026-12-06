// Monta o app com as rotas do contrato. Testes e servidor usam esta função.
import { gerarDocumento } from "./contrato/openapi.ts";
import { rotas } from "./contrato/rotas.ts";
import { criarApp, type OpcoesApp } from "./http/app.ts";
import { RepositorioItensMemoria, type RepositorioItens } from "./itens/repositorio.ts";

export type ExtraAppPadrao = Pick<OpcoesApp, "autenticar"> &
  Partial<Pick<OpcoesApp, "cors" | "limite" | "log">> & { repositorio?: RepositorioItens };

export function criarAppPadrao({ repositorio, ...resto }: ExtraAppPadrao) {
  return criarApp({
    rotas,
    documento: gerarDocumento(rotas),
    contexto: { repositorio: repositorio ?? new RepositorioItensMemoria() },
    ...resto,
  });
}
