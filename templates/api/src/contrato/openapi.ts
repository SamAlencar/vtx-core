// Gera o documento OpenAPI 3.1 a partir da tabela de rotas.
import { createDocument, type ZodOpenApiObject, type ZodOpenApiOperationObject, type ZodOpenApiPathsObject } from "zod-openapi";
import { TIPO_PROBLEMA } from "../http/problema.ts";
import type { RespostaDoc, Rota } from "./rota.ts";
import { rotas as rotasPadrao } from "./rotas.ts";
import { Problema } from "./schemas.ts";

export const INFO = { title: "__NOME_DO_PROJETO__", version: "0.1.0" };

const erro = (descricao: string): RespostaDoc => ({ descricao, schema: Problema, tipo: TIPO_PROBLEMA });

/** Respostas de erro que o roteador produz sozinho, conforme a entrada da rota. */
function errosAutomaticos(rota: Rota): Record<string, RespostaDoc> {
  const e = rota.entrada ?? {};
  return {
    ...(e.corpo
      ? {
          "400": erro("Corpo não é JSON válido."),
          "413": erro("Corpo acima do limite."),
          "415": erro("Content-Type diferente de application/json."),
        }
      : {}),
    ...(e.path || e.query || e.header || e.corpo ? { "422": erro("Falhou na validação; errors[] por campo.") } : {}),
    ...(rota.publica
      ? {}
      : {
          "401": erro("Sem token, token expirado ou de outro projeto (WWW-Authenticate: Bearer)."),
          ...(rota.aceitaAnonimo ? {} : { "403": erro("Sessão anônima do Supabase (is_anonymous).") }),
          "429": erro("Limite de requisições do usuário; veja Retry-After."),
        }),
    "500": erro("Erro inesperado; traceId para o suporte."),
  };
}

function operacao(rota: Rota): ZodOpenApiOperationObject {
  const respostas = { ...errosAutomaticos(rota), ...rota.respostas };
  const e = rota.entrada ?? {};
  return {
    operationId: rota.operationId,
    summary: rota.resumo,
    security: rota.publica ? [] : [{ bearerAuth: [] }],
    ...(e.path || e.query || e.header
      ? { requestParams: { ...(e.path && { path: e.path }), ...(e.query && { query: e.query }), ...(e.header && { header: e.header }) } }
      : {}),
    ...(e.corpo ? { requestBody: { required: true, content: { "application/json": { schema: e.corpo } } } } : {}),
    responses: Object.fromEntries(
      Object.entries(respostas)
        .sort(([a], [b]) => a.localeCompare(b))
        .map(([status, r]) => [
          status,
          {
            description: r.descricao,
            ...(r.headers ? { headers: r.headers } : {}),
            ...(r.schema ? { content: { [r.tipo ?? "application/json"]: { schema: r.schema } } } : {}),
          },
        ]),
    ),
  };
}

export function gerarDocumento(rotas: Rota[] = rotasPadrao) {
  const paths: ZodOpenApiPathsObject = {};
  for (const rota of rotas) {
    paths[rota.caminho] = { ...paths[rota.caminho], [rota.metodo]: operacao(rota) };
  }
  const doc: ZodOpenApiObject = {
    openapi: "3.1.0",
    info: INFO,
    paths,
    components: {
      securitySchemes: {
        bearerAuth: { type: "http", scheme: "bearer", bearerFormat: "JWT", description: "Access token do Supabase Auth (aud authenticated)." },
      },
    },
  };
  return createDocument(doc);
}
