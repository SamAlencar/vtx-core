// Configuração do servidor a partir do ambiente. Falha fechada: valor ausente
// ou inválido lança ErroConfig e o servidor sai com código 1 (servidor.ts).
import { autenticadorDesativado, criarAutenticadorSupabase, type Autenticador } from "./http/auth.ts";
import type { OpcoesCors } from "./http/cors.ts";
import type { OpcoesLimite } from "./http/limite.ts";

export class ErroConfig extends Error {}

export type Config = {
  autenticar: Autenticador;
  authDesativada: boolean;
  cors?: OpcoesCors;
  limite: OpcoesLimite;
  porta: number;
  host: string;
  /** Postgres/Supabase; ausente = repositório em memória (só desenvolvimento). */
  databaseUrl?: string;
  logLevel?: string;
};

const LOOPBACK = new Set(["127.0.0.1", "::1", "localhost"]);

function inteiroPositivo(nome: string, bruto: string | undefined, padrao: number): number {
  if (bruto === undefined || bruto === "") return padrao;
  if (!/^\d+$/.test(bruto) || Number(bruto) <= 0) throw new ErroConfig(`${nome} precisa ser inteiro maior que 0 (recebido: ${bruto}).`);
  return Number(bruto);
}

export function lerConfig(env: Record<string, string | undefined>): Config {
  const host = env.HOST ?? "127.0.0.1";
  const porta = inteiroPositivo("PORT", env.PORT, 3000);
  const limite = { maximo: inteiroPositivo("LIMITE_POR_MINUTO", env.LIMITE_POR_MINUTO, 120), janelaMs: 60_000 };
  const origens = (env.CORS_ORIGENS ?? "").split(",").map((o) => o.trim()).filter(Boolean);
  const cors = origens.length > 0 ? { origens } : undefined;
  const extras = extrasDe(env);

  if (env.SUPABASE_URL) {
    return { autenticar: criarAutenticadorSupabase(env.SUPABASE_URL), authDesativada: false, limite, porta, host, ...extras, ...(cors && { cors }) };
  }
  if (env.AUTH_DESATIVADA === "1") {
    // Modo de desenvolvimento só na máquina local: fora de produção e escutando em loopback.
    if (env.NODE_ENV === "production" || !LOOPBACK.has(host)) {
      throw new ErroConfig("AUTH_DESATIVADA=1 só vale com HOST em loopback (127.0.0.1, ::1 ou localhost) e fora de NODE_ENV=production.");
    }
    return { autenticar: autenticadorDesativado, authDesativada: true, limite, porta, host, ...extras, ...(cors && { cors }) };
  }
  throw new ErroConfig("Defina SUPABASE_URL (ou AUTH_DESATIVADA=1 só em desenvolvimento local). Veja .env.example.");
}

const NIVEIS_LOG = new Set(["trace", "debug", "info", "warn", "error", "fatal", "silent"]);

function extrasDe(env: Record<string, string | undefined>): Pick<Config, "databaseUrl" | "logLevel"> {
  const extras: Pick<Config, "databaseUrl" | "logLevel"> = {};
  const url = env.DATABASE_URL;
  if (url) {
    let protocolo: string;
    try {
      protocolo = new URL(url).protocol;
    } catch {
      protocolo = "";
    }
    // A mensagem não repete a URL: ela pode ter a senha do banco.
    if (protocolo !== "postgres:" && protocolo !== "postgresql:") throw new ErroConfig("DATABASE_URL precisa ser uma URL postgres:// ou postgresql://.");
    extras.databaseUrl = url;
  }
  if (env.LOG_LEVEL) {
    if (!NIVEIS_LOG.has(env.LOG_LEVEL)) throw new ErroConfig(`LOG_LEVEL inválido (recebido: ${env.LOG_LEVEL}).`);
    extras.logLevel = env.LOG_LEVEL;
  }
  return extras;
}
