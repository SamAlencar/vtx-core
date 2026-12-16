import { spawnSync } from "node:child_process";
import { cpSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";
import { describe, expect, it, vi } from "vitest";
import { criarPortaAuthSupabase } from "../../modulos/auth-supabase/src/adaptador";
import { cadastrar, entrar, pedirRecuperacao, redefinirSenha, type PortaAuth, type ResultadoAuth } from "../../modulos/auth-supabase/src/conta";
function criarPorta(overrides: Partial<PortaAuth> = {}): PortaAuth {
  return { cadastrar: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: true })), entrar: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: true })), enviarRecuperacao: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: true })), definirNovaSenha: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: true })), ...overrides };
}
describe("módulo auth-supabase", () => {
  it("valida credenciais antes de chamar a porta", async () => {
    const p = criarPorta();
    expect(await cadastrar(p, { email: "ruim", senha: "123" }, "https://app.example.test/confirmar")).toEqual({ ok: false, erro: "entrada_invalida" });
    expect(p.cadastrar).not.toHaveBeenCalled();
  });
  it("cadastra com dados validados e URL de confirmação", async () => {
    const p = criarPorta();
    expect(await cadastrar(p, { email: "teste@example.test", senha: "12345678" }, "https://app.example.test/confirmar")).toEqual({ ok: true });
    expect(p.cadastrar).toHaveBeenCalledWith({ email: "teste@example.test", senha: "12345678" }, "https://app.example.test/confirmar");
  });
  it("usa destino de login fornecido pelo projeto", async () => {
    expect(await entrar(criarPorta(), { email: "teste@example.test", senha: "12345678" }, "/termos")).toEqual({ ok: true, destino: "/termos" });
  });
  it("não revela se o e-mail existe na recuperação", async () => {
    const p = criarPorta({ enviarRecuperacao: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: false, erro: "credenciais_invalidas" })) });
    expect(await pedirRecuperacao(p, { email: "naoexiste@example.test" }, "https://app.example.test/nova-senha")).toEqual({ ok: true });
  });
  it("propaga indisponibilidade e valida nova senha", async () => {
    const p = criarPorta({ enviarRecuperacao: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: false, erro: "indisponivel" })) });
    expect(await pedirRecuperacao(p, { email: "teste@example.test" }, "https://app.example.test/nova-senha")).toEqual({ ok: false, erro: "indisponivel" });
    expect(await redefinirSenha(p, { senha: "curta" })).toEqual({ ok: false, erro: "entrada_invalida" });
  });
  it("compila o adaptador no layout de instalação documentado", () => {
    const raiz = process.cwd();
    const temporario = mkdtempSync(path.join(raiz, ".tmp-auth-supabase-install-"));
    try {
      const destino = path.join(temporario, "lib", "auth-supabase");
      cpSync(path.join(raiz, "modulos/auth-supabase/src"), destino, { recursive: true });
      const entrada = path.join(temporario, "verificacao.ts");
      writeFileSync(entrada, 'import { criarPortaAuthSupabase } from "./lib/auth-supabase/adaptador";\nvoid criarPortaAuthSupabase;\n');

      // Executa diretamente o tsc instalado no projeto em teste (template ou projeto gerado).
      const tscLocal = path.join(raiz, "node_modules", "typescript", "bin", "tsc");
      const compilacao = spawnSync(process.execPath, [
        tscLocal, "--ignoreConfig", "--noEmit", "--strict", "--skipLibCheck",
        "--moduleResolution", "bundler", "--module", "esnext",
        "--target", "ES2022", entrada,
      ], { cwd: raiz, encoding: "utf8" });
      const diagnostico = [
        `status: ${compilacao.status ?? "sem status"}`,
        compilacao.error ? `erro ao iniciar: ${compilacao.error.message}` : "",
        compilacao.stdout ? `stdout:\n${compilacao.stdout}` : "",
        compilacao.stderr ? `stderr:\n${compilacao.stderr}` : "",
      ].filter(Boolean).join("\n");
      expect(compilacao.status, `TypeScript local falhou ao compilar a instalação.\n${diagnostico}`).toBe(0);
    } finally {
      rmSync(temporario, { recursive: true, force: true });
    }
  });
});

describe("adaptador auth-supabase", () => {
  it("traduz erros conhecidos e oculta desconhecidos", async () => {
    const auth = { signInWithPassword: vi.fn(async () => ({ error: { code: "invalid_credentials" } })), signUp: vi.fn(async () => ({ error: { code: "outro" } })), resetPasswordForEmail: vi.fn(async () => ({ error: null })), updateUser: vi.fn(async () => ({ error: null })) };
    const porta = criarPortaAuthSupabase(auth as never);
    expect(await porta.entrar({ email: "teste@example.test", senha: "12345678" })).toEqual({ ok: false, erro: "credenciais_invalidas" });
    expect(await porta.cadastrar({ email: "teste@example.test", senha: "12345678" }, "https://app.example.test/confirmar")).toEqual({ ok: false, erro: "indisponivel" });
    expect(await porta.enviarRecuperacao("teste@example.test", "https://app.example.test/nova-senha")).toEqual({ ok: true });
  });
  it("converte rejeição de rede em indisponivel sem expor a mensagem interna", async () => {
    const auth = {
      signInWithPassword: vi.fn(async () => { throw new Error("ECONNRESET: host-interno.example.test"); }),
      signUp: vi.fn(async () => ({ error: null })),
      resetPasswordForEmail: vi.fn(async () => ({ error: null })),
      updateUser: vi.fn(async () => ({ error: null })),
    };
    const porta = criarPortaAuthSupabase(auth as never);
    const resultado = await porta.entrar({ email: "teste@example.test", senha: "12345678" });
    expect(resultado).toEqual({ ok: false, erro: "indisponivel" });
    expect(JSON.stringify(resultado)).not.toContain("host-interno.example.test");
    expect(JSON.stringify(resultado)).not.toContain("ECONNRESET");
  });
});
