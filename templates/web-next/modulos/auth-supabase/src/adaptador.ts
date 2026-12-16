import type { SupabaseClient } from "@supabase/supabase-js";
import type { PortaAuth, ResultadoAuth } from "./conta";
type Falha = Extract<ResultadoAuth, { ok: false }>;
const ERROS: Record<string, Falha["erro"]> = {
  email_not_confirmed: "email_nao_confirmado", invalid_credentials: "credenciais_invalidas",
  weak_password: "entrada_invalida", validation_failed: "entrada_invalida", email_address_invalid: "entrada_invalida",
};
async function traduzir(chamada: () => Promise<{ error: { code?: string } | null }>): Promise<ResultadoAuth> {
  try {
    const { error } = await chamada();
    const codigo = error?.code ?? "";
    return error ? { ok: false, erro: Object.hasOwn(ERROS, codigo) ? ERROS[codigo] : "indisponivel" } : { ok: true };
  } catch {
    // Falhas de rede/SDK não atravessam a fronteira do adaptador.
    return { ok: false, erro: "indisponivel" };
  }
}
export function criarPortaAuthSupabase(auth: SupabaseClient["auth"]): PortaAuth {
  return {
    cadastrar: (c, url) => traduzir(() => auth.signUp({ email: c.email, password: c.senha, options: { emailRedirectTo: url } })),
    entrar: (c) => traduzir(() => auth.signInWithPassword({ email: c.email, password: c.senha })),
    enviarRecuperacao: (email, url) => traduzir(() => auth.resetPasswordForEmail(email, { redirectTo: url })),
    definirNovaSenha: (senha) => traduzir(() => auth.updateUser({ password: senha })),
  };
}
