import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const sql = readFileSync(
  join(process.cwd(), "supabase/migrations/20261204010000_jobs_agente.sql"),
  "utf8",
);
const corpo = (nome: string) => {
  const i = sql.indexOf(`function public.${nome}(`);
  return sql.slice(i, sql.indexOf("$$;", i));
};

describe("migração jobs_agente (VTX-220)", () => {
  it("liga RLS e só deixa authenticated ler o próprio job", () => {
    expect(sql).toMatch(
      /alter table public\.jobs_agente enable row level security/,
    );
    expect(sql).toMatch(
      /for select to authenticated\s+using \(usuario_id = \(select auth\.uid\(\)\)\)/,
    );
    expect(sql).toMatch(
      /revoke all on table public\.jobs_agente from public, anon, authenticated/,
    );
    expect(sql).not.toMatch(
      /grant (insert|update|delete|all)[^;]*to authenticated/,
    );
  });

  it("RPCs security definer com search_path fixo e EXECUTE só para service_role", () => {
    for (const f of ["jobs_reivindicar", "jobs_concluir"]) {
      const c = corpo(f);
      expect(c).toMatch(/security definer/);
      expect(c).toMatch(/set search_path = pg_catalog, public/);
      expect(c).not.toMatch(/auth\.uid\(\)/);
      expect(sql).toMatch(
        new RegExp(
          `revoke all on function public\\.${f}\\([^)]*\\) from public, anon, authenticated`,
        ),
      );
      expect(sql).toMatch(
        new RegExp(
          `grant execute on function public\\.${f}\\([^)]*\\) to service_role`,
        ),
      );
    }
  });

  it("dois workers não pegam o mesmo job", () => {
    expect(corpo("jobs_reivindicar")).toMatch(/for update skip locked/);
    expect(corpo("jobs_concluir")).toMatch(/status = 'processando'/);
  });
});
