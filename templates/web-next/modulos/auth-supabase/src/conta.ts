import { z } from "zod";

export const SENHA_MINIMA = 8;
/** Teto do bcrypt usado pelo Supabase Auth, em bytes UTF-8: acima disso a senha seria truncada. */
export const SENHA_MAXIMA = 72;
export const VALIDADE_LINK_RECUPERACAO_S = 3600;
const EMAIL_MAXIMO = 254;

const emailSchema = z.string().trim().toLowerCase().max(EMAIL_MAXIMO).pipe(z.email());
const senhaSchema = z
  .string()
  .min(SENHA_MINIMA)
  .refine((senha) => senha.trim().length > 0, "senha só de espaços")
  .refine(
    (senha) => new TextEncoder().encode(senha).length <= SENHA_MAXIMA,
    "senha acima de 72 bytes",
  );
const credenciaisSchema = z.object({ email: emailSchema, senha: senhaSchema });
const emailObjetoSchema = z.object({ email: emailSchema });
const senhaObjetoSchema = z.object({ senha: senhaSchema });

export type Credenciais = z.infer<typeof credenciaisSchema>;
export type ErroAuth = "entrada_invalida" | "email_nao_confirmado" | "credenciais_invalidas" | "indisponivel";
export type ResultadoAuth = { ok: true } | { ok: false; erro: ErroAuth };
export interface PortaAuth {
  cadastrar(dados: Credenciais, urlConfirmacao: string): Promise<ResultadoAuth>;
  entrar(dados: Credenciais): Promise<ResultadoAuth>;
  enviarRecuperacao(email: string, urlRedefinicao: string): Promise<ResultadoAuth>;
  definirNovaSenha(senha: string): Promise<ResultadoAuth>;
}

/**
 * Destino pós-login só pode ser rota interna do projeto: caminho absoluto
 * simples, sem esquema, sem `//` (open redirect), sem barra invertida e sem
 * caracteres de controle. Qualquer outra coisa é recusada antes da porta.
 */
export function destinoInternoValido(destino: unknown): destino is string {
  return (
    typeof destino === "string" &&
    destino.startsWith("/") &&
    !destino.startsWith("//") &&
    !destino.includes("\\") &&
    !/%(?:2f|5c|[01][0-9a-f]|7f)/i.test(destino) &&
    !/[\u0000-\u0020\u007f]/.test(destino)
  );
}

/**
 * URL de retorno enviada por e-mail (confirmação/recuperação) precisa ser
 * absoluta, HTTPS — ou HTTP somente em localhost para desenvolvimento —, sem
 * credenciais embutidas. URL relativa ou de esquema estranho é recusada.
 */
export function urlRetornoValida(url: unknown): url is string {
  if (typeof url !== "string" || /[\u0000-\u0020\u007f\\]/.test(url)) return false;
  let analisada: URL;
  try {
    analisada = new URL(url);
  } catch {
    return false;
  }
  if (analisada.username || analisada.password) return false;
  if (analisada.protocol === "https:") return true;
  return (
    analisada.protocol === "http:" &&
    (analisada.hostname === "localhost" || analisada.hostname === "127.0.0.1" || analisada.hostname === "[::1]")
  );
}

export async function cadastrar(porta: PortaAuth, bruto: unknown, url: string): Promise<ResultadoAuth> {
  const dados = credenciaisSchema.safeParse(bruto);
  if (!dados.success || !urlRetornoValida(url)) return { ok: false, erro: "entrada_invalida" };
  return porta.cadastrar(dados.data, url);
}
export async function entrar(porta: PortaAuth, bruto: unknown, destino: string): Promise<{ ok: true; destino: string } | { ok: false; erro: ErroAuth }> {
  const dados = credenciaisSchema.safeParse(bruto);
  if (!dados.success || !destinoInternoValido(destino)) return { ok: false, erro: "entrada_invalida" };
  const resultado = await porta.entrar(dados.data);
  return resultado.ok ? { ok: true, destino } : resultado;
}
export async function pedirRecuperacao(porta: PortaAuth, bruto: unknown, url: string): Promise<ResultadoAuth> {
  const dados = emailObjetoSchema.safeParse(bruto);
  if (!dados.success || !urlRetornoValida(url)) return { ok: false, erro: "entrada_invalida" };
  const resultado = await porta.enviarRecuperacao(dados.data.email, url);
  return resultado.ok || resultado.erro === "indisponivel" ? resultado : { ok: true };
}
export async function redefinirSenha(porta: PortaAuth, bruto: unknown): Promise<ResultadoAuth> {
  const dados = senhaObjetoSchema.safeParse(bruto);
  return dados.success ? porta.definirNovaSenha(dados.data.senha) : { ok: false, erro: "entrada_invalida" };
}
