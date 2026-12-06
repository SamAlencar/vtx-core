// CORS só para as origens do projeto (design-de-apis.md §6). Origem fora da
// lista não recebe Access-Control-Allow-Origin, então o navegador bloqueia.
// Spec: https://fetch.spec.whatwg.org/#http-cors-protocol
import { paraResponse, problema } from "./problema.ts";

export type OpcoesCors = { origens: string[]; maxAgeS?: number };

const METODOS = "GET, POST, PUT, PATCH, DELETE";
const CABECALHOS = "authorization, content-type, idempotency-key";
const EXPOSTOS = "location, retry-after";

function permitida(opcoes: OpcoesCors | undefined, origem: string | null): origem is string {
  return !!opcoes && !!origem && opcoes.origens.includes(origem);
}

/** Preflight (OPTIONS com Access-Control-Request-Method): responde aqui, antes do roteador e da autenticação. */
export function responderPreflight(req: Request, opcoes: OpcoesCors | undefined): Response | undefined {
  if (req.method !== "OPTIONS" || !req.headers.has("access-control-request-method")) return undefined;
  const origem = req.headers.get("origin");
  if (!permitida(opcoes, origem)) return paraResponse(problema(403, "Origem não permitida"));
  return new Response(null, {
    status: 204,
    headers: {
      "access-control-allow-origin": origem,
      "access-control-allow-methods": METODOS,
      "access-control-allow-headers": CABECALHOS,
      "access-control-max-age": String(opcoes?.maxAgeS ?? 600),
      vary: "Origin",
    },
  });
}

/** Acrescenta o eco da origem permitida a qualquer resposta (inclusive erro). */
export function aplicarCors(req: Request, res: Response, opcoes: OpcoesCors | undefined): Response {
  if (!opcoes) return res;
  res.headers.append("vary", "Origin");
  const origem = req.headers.get("origin");
  if (permitida(opcoes, origem)) {
    res.headers.set("access-control-allow-origin", origem);
    res.headers.set("access-control-expose-headers", EXPOSTOS);
  }
  return res;
}
