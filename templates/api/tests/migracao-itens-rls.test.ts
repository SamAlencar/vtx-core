// VTX-202 recorte 3: a migração de itens liga e força a RLS, isola por auth.uid()
// e não dá acesso a anon/public. A prova ao vivo fica em scripts/teste-postgres.sh.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const sql = readFileSync(new URL("../supabase/migrations/20261211010000_itens.sql", import.meta.url), "utf-8")
  .replace(/--.*$/gm, "")
  .toLowerCase();

describe("migração itens com RLS", () => {
  it.each(["public.itens", "public.itens_idempotencia"])("%s: RLS ligada e forçada", (tabela) => {
    expect(sql).toContain(`alter table ${tabela} enable row level security`);
    expect(sql).toContain(`alter table ${tabela} force row level security`);
  });

  it.each(["public.itens", "public.itens_idempotencia"])("%s: anon e public sem acesso; authenticated só lê e insere", (tabela) => {
    expect(sql).toMatch(new RegExp(`revoke all on table ${tabela.replace(".", "\\.")} from public, anon, authenticated`));
    expect(sql).toContain(`grant select, insert on table ${tabela} to authenticated`);
  });

  it("políticas por operação só para authenticated, pelo auth.uid()", () => {
    const politicas = sql.match(/create policy[\s\S]*?;/g) ?? [];
    expect(politicas).toHaveLength(4);
    for (const p of politicas) {
      expect(p).toContain("to authenticated");
      expect(p).toContain("(select auth.uid())");
      expect(p).not.toMatch(/using \(true\)|with check \(true\)/);
    }
    expect(sql).not.toMatch(/to (anon|public)\b/);
  });

  it("dono_id nasce de auth.uid()", () => {
    expect(sql.match(/dono_id uuid not null default auth\.uid\(\)/g)).toHaveLength(2);
  });
});
