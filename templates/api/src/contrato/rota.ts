// Definição de rota: a mesma estrutura gera o OpenAPI e alimenta o roteador.
import type * as z from "zod";
import type { RepositorioItens } from "../itens/repositorio.ts";
import type { Usuario } from "../http/auth.ts";
import type { Resultado } from "../http/problema.ts";

export type Metodo = "get" | "post" | "put" | "patch" | "delete";

export type Contexto = {
  repositorio: RepositorioItens;
};

/** Contexto de uma requisição: usuário do JWT (null só em rota pública). */
export type ContextoRequisicao = Contexto & { usuario: Usuario | null };

/** Id do usuário dono dos dados; só chame em rota protegida. */
export function donoDe(ctx: ContextoRequisicao): string {
  if (!ctx.usuario) throw new Error("rota protegida executada sem usuário");
  return ctx.usuario.id;
}

export type RespostaDoc = {
  descricao: string;
  schema?: z.ZodType;
  headers?: z.ZodObject;
  tipo?: string; // padrão application/json
};

type Saida<T> = T extends z.ZodType ? z.output<T> : undefined;

export type DefinicaoRota<
  P extends z.ZodObject | undefined = undefined,
  Q extends z.ZodObject | undefined = undefined,
  H extends z.ZodObject | undefined = undefined,
  B extends z.ZodType | undefined = undefined,
> = {
  metodo: Metodo;
  caminho: string; // estilo OpenAPI: /v1/itens/{id}
  operationId: string;
  resumo: string;
  publica?: true; // padrão: exige JWT (401 sem token)
  aceitaAnonimo?: true; // padrão: sessão anônima do Supabase recebe 403
  entrada?: { path?: P; query?: Q; header?: H; corpo?: B };
  respostas: Record<string, RespostaDoc>;
  executar: (
    entrada: { path: Saida<P>; query: Saida<Q>; header: Saida<H>; corpo: Saida<B> },
    ctx: ContextoRequisicao,
  ) => Promise<Resultado> | Resultado;
};

export type Rota = Omit<DefinicaoRota, "entrada" | "executar"> & {
  entrada?: { path?: z.ZodObject; query?: z.ZodObject; header?: z.ZodObject; corpo?: z.ZodType };
  executar: (entrada: { path: unknown; query: unknown; header: unknown; corpo: unknown }, ctx: ContextoRequisicao) => Promise<Resultado> | Resultado;
};

/** Guarda os tipos inferidos dos schemas no handler e devolve a rota genérica. */
export function definirRota<
  P extends z.ZodObject | undefined = undefined,
  Q extends z.ZodObject | undefined = undefined,
  H extends z.ZodObject | undefined = undefined,
  B extends z.ZodType | undefined = undefined,
>(def: DefinicaoRota<P, Q, H, B>): Rota {
  return def as unknown as Rota;
}
