import { z } from "zod";

export const SENHA_MINIMA = 8;
export const VALIDADE_LINK_RECUPERACAO_S = 3600;
const credenciaisSchema = z.object({ email: z.email(), senha: z.string().min(SENHA_MINIMA) });
const emailSchema = z.object({ email: z.email() });
const senhaSchema = z.object({ senha: z.string().min(SENHA_MINIMA) });
export type Credenciais = z.infer<typeof credenciaisSchema>;
export type ErroAuth = "entrada_invalida" | "email_nao_confirmado" | "credenciais_invalidas" | "indisponivel";
export type ResultadoAuth = { ok: true } | { ok: false; erro: ErroAuth };
export interface PortaAuth {
  cadastrar(dados: Credenciais, urlConfirmacao: string): Promise<ResultadoAuth>;
  entrar(dados: Credenciais): Promise<ResultadoAuth>;
  enviarRecuperacao(email: string, urlRedefinicao: string): Promise<ResultadoAuth>;
  definirNovaSenha(senha: string): Promise<ResultadoAuth>;
}
export async function cadastrar(porta: PortaAuth, bruto: unknown, url: string): Promise<ResultadoAuth> {
  const dados = credenciaisSchema.safeParse(bruto);
  return dados.success ? porta.cadastrar(dados.data, url) : { ok: false, erro: "entrada_invalida" };
}
export async function entrar(porta: PortaAuth, bruto: unknown, destino: string): Promise<{ ok: true; destino: string } | { ok: false; erro: ErroAuth }> {
  const dados = credenciaisSchema.safeParse(bruto);
  if (!dados.success) return { ok: false, erro: "entrada_invalida" };
  const resultado = await porta.entrar(dados.data);
  return resultado.ok ? { ok: true, destino } : resultado;
}
export async function pedirRecuperacao(porta: PortaAuth, bruto: unknown, url: string): Promise<ResultadoAuth> {
  const dados = emailSchema.safeParse(bruto);
  if (!dados.success) return { ok: false, erro: "entrada_invalida" };
  const resultado = await porta.enviarRecuperacao(dados.data.email, url);
  return resultado.ok || resultado.erro === "indisponivel" ? resultado : { ok: true };
}
export async function redefinirSenha(porta: PortaAuth, bruto: unknown): Promise<ResultadoAuth> {
  const dados = senhaSchema.safeParse(bruto);
  return dados.success ? porta.definirNovaSenha(dados.data.senha) : { ok: false, erro: "entrada_invalida" };
}
