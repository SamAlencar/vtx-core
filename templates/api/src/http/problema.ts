import type { ErroCampo } from "../contrato/schemas.ts";

export const TIPO_PROBLEMA = "application/problem+json";

export type Resultado = {
  status: number;
  corpo?: unknown;
  headers?: Record<string, string>;
};

/** Resultado de erro no formato RFC 9457. */
export function problema(
  status: number,
  title: string,
  extras: { detail?: string; errors?: ErroCampo[]; traceId?: string } = {},
): Resultado {
  return {
    status,
    corpo: { type: "about:blank", title, status, ...extras },
    headers: { "content-type": TIPO_PROBLEMA },
  };
}

export function paraResponse(r: Resultado): Response {
  const headers = new Headers(r.headers);
  if (r.corpo === undefined) return new Response(null, { status: r.status, headers });
  if (!headers.has("content-type")) headers.set("content-type", "application/json");
  return new Response(JSON.stringify(r.corpo), { status: r.status, headers });
}
