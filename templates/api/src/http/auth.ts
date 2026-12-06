// Autenticação por JWT do Supabase Auth (VTX-202 recorte 2).
// Verifica a assinatura pelo JWKS público do projeto (chaves assimétricas),
// o emissor <SUPABASE_URL>/auth/v1 e a audiência "authenticated". Sem segredo
// no servidor e sem ida ao Supabase a cada requisição (o jose guarda o JWKS).
// Doc: https://supabase.com/docs/guides/auth/jwts
import { createRemoteJWKSet, jwtVerify, type JWTVerifyGetKey } from "jose";

export type Usuario = { id: string; anonimo: boolean };
export type Autenticador = (token: string) => Promise<Usuario>;

/** Token ausente, malformado, expirado ou de outra origem: vira 401. */
export class TokenInvalido extends Error {}

// Códigos do jose que significam "token ruim" (401). Falha de rede ao buscar o
// JWKS não está aqui: sobe como erro e vira 500 com traceId.
const CODIGOS_TOKEN = new Set([
  "ERR_JWT_EXPIRED",
  "ERR_JWT_CLAIM_VALIDATION_FAILED",
  "ERR_JWT_INVALID",
  "ERR_JWS_INVALID",
  "ERR_JWS_SIGNATURE_VERIFICATION_FAILED",
  "ERR_JWKS_NO_MATCHING_KEY",
  "ERR_JWKS_MULTIPLE_MATCHING_KEYS",
  "ERR_JOSE_ALG_NOT_ALLOWED",
  "ERR_JOSE_NOT_SUPPORTED",
]);

export function criarAutenticadorSupabase(supabaseUrl: string, jwks?: JWTVerifyGetKey): Autenticador {
  const base = supabaseUrl.replace(/\/+$/, "");
  const chaves = jwks ?? createRemoteJWKSet(new URL(`${base}/auth/v1/.well-known/jwks.json`));
  return async (token) => {
    try {
      const { payload } = await jwtVerify(token, chaves, {
        issuer: `${base}/auth/v1`,
        audience: "authenticated",
        algorithms: ["ES256", "RS256", "EdDSA"],
      });
      if (typeof payload.sub !== "string" || payload.sub === "") throw new TokenInvalido("sem sub");
      return { id: payload.sub, anonimo: payload["is_anonymous"] === true };
    } catch (err) {
      if (err instanceof TokenInvalido) throw err;
      const codigo = (err as { code?: unknown }).code;
      if (typeof codigo === "string" && CODIGOS_TOKEN.has(codigo)) throw new TokenInvalido(codigo);
      throw err;
    }
  };
}

/** Só para desenvolvimento local (AUTH_DESATIVADA=1): todo Bearer vira o mesmo usuário. */
export const USUARIO_DEV: Usuario = { id: "00000000-0000-4000-8000-000000000000", anonimo: false };
export const autenticadorDesativado: Autenticador = async () => USUARIO_DEV;

// RFC 6750 §2.1: "Bearer" + b64token. O nome do esquema não diferencia maiúsculas (RFC 9110 §11.1).
const BEARER = /^Bearer ([A-Za-z0-9\-._~+/]+=*)$/i;

/** Extrai o token do cabeçalho Authorization; undefined se ausente ou fora do formato. */
export function tokenDe(authorization: string | null): string | undefined {
  return authorization ? BEARER.exec(authorization)?.[1] : undefined;
}
