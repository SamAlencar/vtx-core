// Emissor de JWT de teste: chave ES256 gerada na hora, JWKS local, sem rede.
// Imita o access token do Supabase (iss <url>/auth/v1, aud authenticated).
import { createLocalJWKSet, exportJWK, generateKeyPair, SignJWT } from "jose";
import { criarAutenticadorSupabase } from "../src/http/auth.ts";

export const SUPABASE_URL = "https://projeto-teste.supabase.co";
export const USUARIO_A = "11111111-1111-4111-8111-111111111111";
export const USUARIO_B = "22222222-2222-4222-8222-222222222222";

type OpcoesToken = { anonimo?: boolean; expiraEm?: string; emissor?: string; audiencia?: string; outraChave?: boolean };

export async function criarEmissor() {
  const par = await generateKeyPair("ES256");
  const intruso = await generateKeyPair("ES256");
  const jwk = { ...(await exportJWK(par.publicKey)), kid: "chave-1", alg: "ES256" };
  const autenticar = criarAutenticadorSupabase(SUPABASE_URL, createLocalJWKSet({ keys: [jwk] }));

  async function token(sub: string, o: OpcoesToken = {}) {
    return new SignJWT({ role: "authenticated", is_anonymous: o.anonimo ?? false })
      .setProtectedHeader({ alg: "ES256", kid: "chave-1" })
      .setSubject(sub)
      .setIssuer(o.emissor ?? `${SUPABASE_URL}/auth/v1`)
      .setAudience(o.audiencia ?? "authenticated")
      .setIssuedAt()
      .setExpirationTime(o.expiraEm ?? "5m")
      .sign(o.outraChave ? intruso.privateKey : par.privateKey);
  }

  const bearer = async (sub: string, o: OpcoesToken = {}) => ({ authorization: `Bearer ${await token(sub, o)}` });
  return { autenticar, token, bearer };
}

type AppFetch = { fetch(req: Request): Promise<Response> };

/** Envolve o app para mandar o token em toda requisição que ainda não tem Authorization. */
export function autenticado<A extends AppFetch>(app: A, headers: Record<string, string>): AppFetch {
  return {
    fetch(req: Request) {
      if (req.headers.has("authorization")) return app.fetch(req);
      const h = new Headers(req.headers);
      for (const [k, v] of Object.entries(headers)) h.set(k, v);
      return app.fetch(new Request(req, { headers: h }));
    },
  };
}
