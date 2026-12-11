// Roteador mínimo sobre a tabela de rotas. Fetch handler padrão Web:
// (Request) => Promise<Response>. Serve Node (servidor.ts), Route Handler
// do Next (`export const GET = app.fetch`) ou Edge Function (`Deno.serve(app.fetch)`).
import { randomUUID } from "node:crypto";
import type * as z from "zod";
import type { ErroCampo } from "../contrato/schemas.ts";
import type { Contexto, Rota } from "../contrato/rota.ts";
import { tokenDe, TokenInvalido, type Autenticador, type Usuario } from "./auth.ts";
import { aplicarCors, responderPreflight, type OpcoesCors } from "./cors.ts";
import { criarLimitador, type OpcoesLimite } from "./limite.ts";
import { paraResponse, problema, TIPO_PROBLEMA, type Resultado } from "./problema.ts";

export const TAMANHO_MAX_CORPO = 64 * 1024; // bytes

export type OpcoesApp = {
  rotas: Rota[];
  contexto: Contexto;
  autenticar: Autenticador; // obrigatório: rota sem `publica` exige JWT
  cors?: OpcoesCors; // sem isto, nenhuma origem de navegador é liberada
  limite?: OpcoesLimite; // rate limit por usuário autenticado
  documento?: unknown; // servido em GET /openapi.json
  tamanhoMaxCorpo?: number;
  log?: (registro: Record<string, unknown>) => void;
};

type InfoRequisicao = { usuarioId?: string; erro?: string };

const TRACEPARENT = /^[0-9a-f]{2}-([0-9a-f]{32})-[0-9a-f]{16}-[0-9a-f]{2}$/;

/** trace_id da requisição: o do traceparent (W3C) recebido, se válido; senão um UUID novo. */
export function traceIdDe(req: Request): string {
  const m = TRACEPARENT.exec(req.headers.get("traceparent") ?? "");
  const id = m?.[1];
  return id && !/^0+$/.test(id) ? id : randomUUID();
}

type Compilada = { rota: Rota; regex: RegExp; nomes: string[] };

function compilar(rota: Rota): Compilada {
  const nomes: string[] = [];
  const padrao = rota.caminho
    .split("/")
    .map((parte) => {
      const m = /^\{(\w+)\}$/.exec(parte);
      if (!m?.[1]) return parte.replace(/[.*+?^$()|[\]\\]/g, "\\$&");
      nomes.push(m[1]);
      return "([^/]+)";
    })
    .join("/");
  return { rota, regex: new RegExp(`^${padrao}$`), nomes };
}

function errosDe(local: ErroCampo["local"], erro: z.ZodError): ErroCampo[] {
  return erro.issues.map((i) => ({ local, campo: i.path.map(String).join(".") || "(raiz)", mensagem: i.message }));
}

class CorpoGrande extends Error {}

async function lerTexto(req: Request, limite: number): Promise<string> {
  const declarado = Number(req.headers.get("content-length") ?? "0");
  if (declarado > limite) throw new CorpoGrande();
  if (!req.body) return "";
  const leitor = req.body.getReader();
  const partes: Uint8Array[] = [];
  let total = 0;
  for (;;) {
    const { done, value } = await leitor.read();
    if (done) break;
    total += value.byteLength;
    if (total > limite) {
      await leitor.cancel();
      throw new CorpoGrande();
    }
    partes.push(value);
  }
  return new TextDecoder().decode(Buffer.concat(partes));
}

/** 401 com WWW-Authenticate (RFC 6750 §3). */
function naoAutenticado(tokenRuim: boolean): Resultado {
  const desafio = tokenRuim ? 'Bearer realm="api", error="invalid_token"' : 'Bearer realm="api"';
  return { ...problema(401, "Autenticação necessária", { detail: "Envie Authorization: Bearer <access token do Supabase>." }), headers: { "content-type": TIPO_PROBLEMA, "www-authenticate": desafio } };
}

export function criarApp(opcoes: OpcoesApp) {
  const compiladas = opcoes.rotas.map(compilar);
  const limite = opcoes.tamanhoMaxCorpo ?? TAMANHO_MAX_CORPO;
  const log = opcoes.log ?? ((r) => console.error(JSON.stringify(r)));
  const limitar = opcoes.limite && criarLimitador(opcoes.limite);

  async function tratar(req: Request, info: InfoRequisicao): Promise<Resultado> {
    const url = new URL(req.url);
    const metodo = req.method.toLowerCase();
    if (url.pathname === "/openapi.json" && metodo === "get" && opcoes.documento) {
      return { status: 200, corpo: opcoes.documento };
    }
    const candidatas = compiladas.filter((c) => c.regex.test(url.pathname));
    if (candidatas.length === 0) return problema(404, "Rota não encontrada");
    const alvo = candidatas.find((c) => c.rota.metodo === metodo);
    if (!alvo) {
      const allow = candidatas.map((c) => c.rota.metodo.toUpperCase()).join(", ");
      return { ...problema(405, "Método não permitido"), headers: { "content-type": "application/problem+json", allow } };
    }

    const { rota } = alvo;

    // Autenticação antes de ler o corpo: sem token válido, nada é processado.
    let usuario: Usuario | null = null;
    if (!rota.publica) {
      const bruto = req.headers.get("authorization");
      const token = tokenDe(bruto);
      if (!token) return naoAutenticado(bruto !== null);
      try {
        usuario = await opcoes.autenticar(token);
      } catch (err) {
        if (err instanceof TokenInvalido) return naoAutenticado(true);
        throw err;
      }
      info.usuarioId = usuario.id;
      if (usuario.anonimo && !rota.aceitaAnonimo) return problema(403, "Sessão anônima não pode usar esta rota", { detail: "Entre com uma conta permanente." });
      const esperar = limitar ? limitar(usuario.id) : 0;
      if (esperar > 0) return { ...problema(429, "Muitas requisições"), headers: { "content-type": TIPO_PROBLEMA, "retry-after": String(esperar) } };
    }
    const e = rota.entrada ?? {};
    const grupos = alvo.regex.exec(url.pathname) ?? [];
    const brutos = { path: {} as Record<string, string>, query: Object.fromEntries(url.searchParams), header: Object.fromEntries(req.headers) };
    try {
      alvo.nomes.forEach((nome, i) => (brutos.path[nome] = decodeURIComponent(grupos[i + 1] ?? "")));
    } catch {
      return problema(400, "Caminho mal codificado");
    }

    let corpoBruto: unknown;
    if (e.corpo) {
      const tipo = req.headers.get("content-type") ?? "";
      if (!/^application\/json\b/i.test(tipo)) return problema(415, "Envie application/json");
      let texto: string;
      try {
        texto = await lerTexto(req, limite);
      } catch (err) {
        if (err instanceof CorpoGrande) return problema(413, "Corpo acima do limite", { detail: `Máximo de ${limite} bytes.` });
        throw err;
      }
      try {
        corpoBruto = JSON.parse(texto);
      } catch {
        return problema(400, "JSON inválido");
      }
    }

    const erros: ErroCampo[] = [];
    const validar = (local: ErroCampo["local"], schema: z.ZodType | undefined, valor: unknown) => {
      if (!schema) return undefined;
      const r = schema.safeParse(valor);
      if (!r.success) erros.push(...errosDe(local, r.error));
      return r.data;
    };
    const entrada = {
      path: validar("path", e.path, brutos.path),
      query: validar("query", e.query, brutos.query),
      header: validar("header", e.header, brutos.header),
      corpo: validar("corpo", e.corpo, corpoBruto),
    };
    if (erros.length > 0) return problema(422, "Dados inválidos", { errors: erros });
    return rota.executar(entrada, { ...opcoes.contexto, usuario });
  }

  async function responder(req: Request, traceId: string, info: InfoRequisicao): Promise<Response> {
    try {
      return paraResponse(await tratar(req, info));
    } catch (err) {
      // A linha de log da requisição leva a mensagem e o traceId; nunca o corpo (pode ter dado pessoal).
      info.erro = err instanceof Error ? err.message : String(err);
      return paraResponse(problema(500, "Erro interno", { traceId }));
    }
  }

  return {
    async fetch(req: Request): Promise<Response> {
      const inicio = performance.now();
      const traceId = traceIdDe(req);
      const info: InfoRequisicao = {};
      // Preflight antes do roteador e da autenticação (o navegador não manda token nele).
      const preflight = responderPreflight(req, opcoes.cors);
      const resposta = preflight ?? aplicarCors(req, await responder(req, traceId, info), opcoes.cors);
      resposta.headers.set("x-trace-id", traceId);
      // Uma linha por requisição. Caminho sem query string; nunca cabeçalhos nem corpo.
      log({
        nivel: info.erro !== undefined || resposta.status >= 500 ? "erro" : "info",
        msg: "requisicao",
        trace_id: traceId,
        traceId,
        metodo: req.method,
        caminho: new URL(req.url).pathname,
        status: resposta.status,
        duracao_ms: Math.round((performance.now() - inicio) * 10) / 10,
        ...(info.usuarioId && { user_ref: info.usuarioId }),
        ...(info.erro !== undefined && { erro: info.erro }),
      });
      return resposta;
    },
  };
}
