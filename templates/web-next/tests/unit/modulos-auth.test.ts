import { describe, expect, it, vi } from "vitest";
import { cadastrar, entrar, pedirRecuperacao, redefinirSenha, type PortaAuth } from "../../modulos/auth-supabase/src/conta";
function criarPorta(overrides: Partial<PortaAuth> = {}): PortaAuth {
  return { cadastrar: vi.fn(async () => ({ ok: true })), entrar: vi.fn(async () => ({ ok: true })), enviarRecuperacao: vi.fn(async () => ({ ok: true })), definirNovaSenha: vi.fn(async () => ({ ok: true })), ...overrides };
}
describe("módulo auth-supabase", () => {
  it("valida credenciais antes de chamar a porta", async () => {
    const p = criarPorta();
    expect(await cadastrar(p, { email: "ruim", senha: "123" }, "/confirmar")).toEqual({ ok: false, erro: "entrada_invalida" });
    expect(p.cadastrar).not.toHaveBeenCalled();
  });
  it("cadastra com dados validados e URL de confirmação", async () => {
    const p = criarPorta();
    expect(await cadastrar(p, { email: "teste@example.test", senha: "12345678" }, "/confirmar")).toEqual({ ok: true });
    expect(p.cadastrar).toHaveBeenCalledWith({ email: "teste@example.test", senha: "12345678" }, "/confirmar");
  });
  it("usa destino de login fornecido pelo projeto", async () => {
    expect(await entrar(criarPorta(), { email: "teste@example.test", senha: "12345678" }, "/termos")).toEqual({ ok: true, destino: "/termos" });
  });
  it("não revela se o e-mail existe na recuperação", async () => {
    const p = criarPorta({ enviarRecuperacao: vi.fn(async () => ({ ok: false, erro: "credenciais_invalidas" })) });
    expect(await pedirRecuperacao(p, { email: "naoexiste@example.test" }, "/nova-senha")).toEqual({ ok: true });
  });
  it("propaga indisponibilidade e valida nova senha", async () => {
    const p = criarPorta({ enviarRecuperacao: vi.fn(async () => ({ ok: false, erro: "indisponivel" })) });
    expect(await pedirRecuperacao(p, { email: "teste@example.test" }, "/nova-senha")).toEqual({ ok: false, erro: "indisponivel" });
    expect(await redefinirSenha(p, { senha: "curta" })).toEqual({ ok: false, erro: "entrada_invalida" });
  });
});
