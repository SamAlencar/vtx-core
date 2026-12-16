import { spawnSync } from "node:child_process";
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync, mkdirSync } from "node:fs";
import path from "node:path";
import { describe, expect, it, vi } from "vitest";
import { criarPortaAuthSupabase } from "../../modulos/auth-supabase/src/adaptador";
import {
  cadastrar,
  destinoInternoValido,
  entrar,
  pedirRecuperacao,
  urlRetornoValida,
  type PortaAuth,
  type ResultadoAuth,
} from "../../modulos/auth-supabase/src/conta";

// VTX-200: segundo projeto (consumidor sintético) integrando os dois módulos
// reutilizáveis — auth-supabase e dados-com-rls — só com dados sintéticos e
// cliente falso. Nenhuma conta, rede ou credencial real é usada.
describe("consumidor sintético dos módulos (VTX-200)", () => {
  it("instala os dois módulos no layout documentado e compila o consumidor", () => {
    const raiz = process.cwd();
    const temporario = mkdtempSync(path.join(raiz, ".tmp-modulos-consumidor-"));
    try {
      // Passo 1 do consumidor: copiar auth-supabase para lib/auth-supabase/.
      cpSync(path.join(raiz, "modulos/auth-supabase/src"), path.join(temporario, "lib", "auth-supabase"), {
        recursive: true,
      });
      // Passo 2: copiar a migração de dados-com-rls renomeando a tabela.
      const sqlOrigem = readFileSync(
        path.join(raiz, "modulos/dados-com-rls/migrations/001_registros_usuario.sql"),
        "utf8",
      );
      const sqlConsumidor = sqlOrigem.replaceAll("registros_usuario", "notas_usuario");
      mkdirSync(path.join(temporario, "supabase", "migrations"), { recursive: true });
      writeFileSync(
        path.join(temporario, "supabase", "migrations", "20261216000000_notas_usuario.sql"),
        sqlConsumidor,
      );
      expect(sqlConsumidor).toMatch(/create table public\.notas_usuario/);
      expect(sqlConsumidor).toMatch(/enable row level security/i);
      expect(sqlConsumidor).toMatch(/using \(usuario_id = \(select auth\.uid\(\)\)\)/i);
      expect(sqlConsumidor).toMatch(/with check \(usuario_id = \(select auth\.uid\(\)\)\)/i);
      expect(sqlConsumidor).not.toMatch(/registros_usuario/);
      // Passo 3: código do consumidor usando os dois módulos juntos.
      const entrada = path.join(temporario, "consumidor.ts");
      writeFileSync(
        entrada,
        [
          'import { criarPortaAuthSupabase } from "./lib/auth-supabase/adaptador";',
          'import { cadastrar, entrar } from "./lib/auth-supabase/conta";',
          "export async function fluxo(auth: never) {",
          "  const porta = criarPortaAuthSupabase(auth);",
          '  await cadastrar(porta, { email: "a@example.test", senha: "12345678" }, "https://app.example.test/confirmar");',
          '  return entrar(porta, { email: "a@example.test", senha: "12345678" }, "/inicio");',
          "}",
          "",
        ].join("\n"),
      );
      const tscLocal = path.join(raiz, "node_modules", "typescript", "bin", "tsc");
      const compilacao = spawnSync(
        process.execPath,
        [tscLocal, "--ignoreConfig", "--noEmit", "--strict", "--skipLibCheck",
         "--moduleResolution", "bundler", "--module", "esnext", "--target", "ES2022", entrada],
        { cwd: raiz, encoding: "utf8" },
      );
      expect(compilacao.status, `${compilacao.stdout}\n${compilacao.stderr}`).toBe(0);
    } finally {
      rmSync(temporario, { recursive: true, force: true });
    }
  });

  it("executa cadastro, login e recuperação do consumidor com cliente falso", async () => {
    const auth = {
      signUp: vi.fn(async () => ({ error: null })),
      signInWithPassword: vi.fn(async () => ({ error: null })),
      resetPasswordForEmail: vi.fn(async () => ({ error: null })),
      updateUser: vi.fn(async () => ({ error: null })),
    };
    const porta = criarPortaAuthSupabase(auth as never);
    expect(
      await cadastrar(porta, { email: "  Pessoa@Example.Test ", senha: "12345678" }, "https://app.example.test/confirmar"),
    ).toEqual({ ok: true });
    // E-mail normalizado (trim + minúsculas) antes de chegar ao provedor.
    expect(auth.signUp).toHaveBeenCalledWith(
      expect.objectContaining({ email: "pessoa@example.test" }),
    );
    expect(await entrar(porta, { email: "pessoa@example.test", senha: "12345678" }, "/inicio")).toEqual({
      ok: true,
      destino: "/inicio",
    });
    expect(
      await pedirRecuperacao(porta, { email: "pessoa@example.test" }, "https://app.example.test/nova-senha"),
    ).toEqual({ ok: true });
  });
});

describe("endurecimento fail-closed do módulo auth-supabase (VTX-200)", () => {
  function criarPorta(): PortaAuth {
    return {
      cadastrar: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: true })),
      entrar: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: true })),
      enviarRecuperacao: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: true })),
      definirNovaSenha: vi.fn(async (): Promise<ResultadoAuth> => ({ ok: true })),
    };
  }

  it("recusa destino pós-login externo (open redirect) sem chamar a porta", async () => {
    const porta = criarPorta();
    for (const destino of ["https://evil.example.test", "//evil.example.test", "/\\evil.example.test", "/%2fevil.example.test", "/%5Cevil.example.test", "/%09/evil.example.test", "/ inicio", "inicio", ""]) {
      expect(destinoInternoValido(destino)).toBe(false);
      expect(await entrar(porta, { email: "a@example.test", senha: "12345678" }, destino)).toEqual({
        ok: false,
        erro: "entrada_invalida",
      });
    }
    expect(porta.entrar).not.toHaveBeenCalled();
    expect(destinoInternoValido("/inicio?aba=notas")).toBe(true);
  });

  it("recusa URL de retorno relativa, http externo ou com credencial embutida", async () => {
    const porta = criarPorta();
    const invalidas = [
      "/confirmar",
      "http://app.example.test/confirmar",
      `https://${"usuario"}:${"senha"}@app.example.test/confirmar`,
      "javascript:alert(1)",
      " https://app.example.test/confirmar",
      "https:\\app.example.test/confirmar",
    ];
    for (const url of invalidas) {
      expect(urlRetornoValida(url)).toBe(false);
      expect(await cadastrar(porta, { email: "a@example.test", senha: "12345678" }, url)).toEqual({
        ok: false,
        erro: "entrada_invalida",
      });
      expect(await pedirRecuperacao(porta, { email: "a@example.test" }, url)).toEqual({
        ok: false,
        erro: "entrada_invalida",
      });
    }
    expect(porta.cadastrar).not.toHaveBeenCalled();
    expect(porta.enviarRecuperacao).not.toHaveBeenCalled();
    expect(urlRetornoValida("http://localhost:3000/confirmar")).toBe(true);
    expect(urlRetornoValida("https://app.example.test/confirmar")).toBe(true);
  });

  it("recusa senha só de espaços ou acima do teto, sem chamar a porta", async () => {
    const porta = criarPorta();
    expect(
      await cadastrar(porta, { email: "a@example.test", senha: "        " }, "https://app.example.test/confirmar"),
    ).toEqual({ ok: false, erro: "entrada_invalida" });
    expect(
      await cadastrar(porta, { email: "a@example.test", senha: "x".repeat(73) }, "https://app.example.test/confirmar"),
    ).toEqual({ ok: false, erro: "entrada_invalida" });
    // O teto é em bytes UTF-8 (bcrypt): 37 "é" são 74 bytes e truncariam.
    expect(
      await cadastrar(porta, { email: "a@example.test", senha: "é".repeat(37) }, "https://app.example.test/confirmar"),
    ).toEqual({ ok: false, erro: "entrada_invalida" });
    expect(porta.cadastrar).not.toHaveBeenCalled();
    expect(
      await cadastrar(porta, { email: "a@example.test", senha: "é".repeat(36) }, "https://app.example.test/confirmar"),
    ).toEqual({ ok: true });
  });

  it("adaptador com código de erro desconhecido falha fechado, inclusive herdado do protótipo", async () => {
    for (const code of ["toString", "constructor", "outro"]) {
      const auth = { signInWithPassword: vi.fn(async () => ({ error: { code } })) };
      const porta = criarPortaAuthSupabase(auth as never);
      expect(await porta.entrar({ email: "a@example.test", senha: "12345678" })).toEqual({
        ok: false,
        erro: "indisponivel",
      });
    }
  });

  it("adaptador sem cliente falha fechado em vez de lançar erro cru", async () => {
    const porta = criarPortaAuthSupabase(undefined as never);
    expect(await porta.entrar({ email: "a@example.test", senha: "12345678" })).toEqual({
      ok: false,
      erro: "indisponivel",
    });
  });
});
