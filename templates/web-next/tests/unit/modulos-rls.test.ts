import { readFileSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
const sql = readFileSync(path.join(__dirname, "../../modulos/dados-com-rls/migrations/001_registros_usuario.sql"), "utf8");
describe("módulo dados-com-rls", () => {
  it("habilita RLS e restringe leitura/escrita ao usuário autenticado", () => {
    expect(sql).toMatch(/enable row level security/i);
    expect(sql).toMatch(/for all to authenticated/i);
    expect(sql).toMatch(/using \\(usuario_id = \\(select auth\\.uid\\(\\)\\)\\)/i);
    expect(sql).toMatch(/with check \\(usuario_id = \\(select auth\\.uid\\(\\)\\)\\)/i);
  });
  it("revoga privilégios amplos e concede operações explícitas", () => {
    expect(sql).toMatch(/revoke all on table public\\.registros_usuario from public, anon, authenticated/i);
    expect(sql).toMatch(/grant select, insert, update, delete on table public\\.registros_usuario to authenticated/i);
    expect(sql).not.toMatch(/grant all .* to authenticated/i);
  });
});
