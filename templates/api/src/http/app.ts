// Roteador mínimo sobre a tabela de rotas. Fetch handler padrão Web:
// (Request) => Promise<Response>. Serve Node (servidor.ts), Route Handler
// do Next (`export const GET = app.fetch`) ou Edge Function (`Deno.serve(app.fetch)`).
import { randomUUID } from "node:crypto";
import type * as z from "zod";
import type { ErroCampo } from "../contrato/schemas.ts";
import type { Contexto, Rota } from "../contrato/rota.ts";
import { paraResponse, problema, type Resultado } from "./problema.ts";

export const TAMANHO_MAX_CORPO = 64 * 1024; // bytes

export type OpcoesApp = {
  rotas: Rota[];
  contexto: Contexto;
  documento?: unknown; // servido em GET /openapi.json
  tamanhoMaxCorpo?: number;
  log?: (registro: Record<string, unknown>) => void;
};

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

export function criarApp(opcoes: OpcoesApp) {
  const compiladas = opcoes.rotas.map(compilar);
  const limite = opcoes.tamanhoMaxCorpo ?? TAMANHO_MAX_CORPO;
  const log = opcoes.log ?? ((r) => console.error(JSON.stringify(r)));

  async function tratar(req: Request): Promise<Resultado> {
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
    return rota.executar(entrada, opcoes.contexto);
  }

  return {
    async fetch(req: Request): Promise<Response> {
      try {
        return paraResponse(await tratar(req));
      } catch (err) {
        const traceId = randomUUID();
        // Só a mensagem e o traceId; nunca o corpo da requisição (pode ter dado pessoal).
        log({ nivel: "erro", traceId, metodo: req.method, caminho: new URL(req.url).pathname, erro: err instanceof Error ? err.message : String(err) });
        return paraResponse(problema(500, "Erro interno", { traceId }));
      }
    },
  };
}
