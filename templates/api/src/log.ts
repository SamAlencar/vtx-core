// Logs JSON estruturados com pino (VTX-202 recorte 3), no padrão de
// knowledge/operacao/observabilidade.md: uma linha por requisição com trace_id,
// e a linha de erro 500 com o mesmo trace_id devolvido ao cliente.
// Nunca registra Authorization, cookies, corpo da requisição nem query string.
import pino, { type DestinationStream, type Logger } from "pino";

export type RegistroLog = Record<string, unknown>;
export type Log = (registro: RegistroLog) => void;

export const CAMINHOS_REDIGIDOS = [
  "authorization",
  "*.authorization",
  "cookie",
  "*.cookie",
  "*.password",
  "*.senha",
  "*.cpf",
  "*.email",
  "*.token",
  // Também na raiz do registro (observação do revisor no PR #86).
  "password",
  "senha",
  "cpf",
  "email",
  "token",
];

const NIVEIS = new Set(["trace", "debug", "info", "warn", "error", "fatal", "silent"]);

export function criarLogger(env: Record<string, string | undefined> = process.env, destino?: DestinationStream): Logger {
  const nivel = env.LOG_LEVEL && NIVEIS.has(env.LOG_LEVEL) ? env.LOG_LEVEL : "info";
  const opcoes: pino.LoggerOptions = {
    level: nivel,
    base: { service: env.NOME_DO_PROJETO ?? "api", env: env.NODE_ENV ?? "development" },
    redact: { paths: CAMINHOS_REDIGIDOS, censor: "[redigido]" },
    timestamp: () => `,"ts":"${new Date().toISOString()}"`,
    formatters: { level: (label) => ({ level: label }) },
  };
  return destino ? pino(opcoes, destino) : pino(opcoes);
}

/** Adapta o logger pino ao callback `log` do app: `nivel: "erro"` vira error. */
export function logPino(logger: Logger): Log {
  return (registro) => {
    const { nivel, msg, ...resto } = registro;
    if (nivel === "erro" || nivel === "error") logger.error(resto, typeof msg === "string" ? msg : "erro");
    else logger.info(resto, typeof msg === "string" ? msg : "requisicao");
  };
}
