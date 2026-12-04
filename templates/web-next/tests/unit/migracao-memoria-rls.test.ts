import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const raiz = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const sql = readFileSync(resolve(raiz, "supabase/migrations/20261204000000_memoria_sessao.sql"), "utf8");

describe("migração memoria_sessao: RLS e escrita só no servidor", () => {
  it("ativa RLS nas duas tabelas", () => {
    for (const t of ["execucoes_agente", "mensagens_agente"]) {
      expect(sql).toMatch(new RegExp(`alter table public\\.${t} enable row level security`, "i"));
    }
  });

  it("authenticated só tem policy de SELECT das próprias linhas", () => {
    const ps = [...sql.matchAll(/create policy[\s\S]*?;/gi)].map((m) => m[0].replace(/\s+/g, " "));
    expect(ps).toHaveLength(2);
    for (const p of ps) {
      expect(p).toMatch(/for select to authenticated/i);
      expect(p).toMatch(/usuario_id = \(select auth\.uid\(\)\)/i);
    }
    expect(sql).not.toMatch(/grant (insert|update|delete|all)[^;]*to (authenticated|anon)/i);
  });

  it("mensagem só pertence ao dono da sessão (FK composta)", () => {
    expect(sql).toMatch(/foreign key \(execucao_id, usuario_id\)\s+references public\.execucoes_agente \(id, usuario_id\)/i);
  });

  it("memoria_anexar: security definer, search_path fixo, EXECUTE só para service_role", () => {
    expect(sql).toMatch(/security definer\s+set search_path = pg_catalog, public/i);
    expect(sql).toMatch(/revoke all on function public\.memoria_anexar\([^)]*\) from public, anon, authenticated/i);
    expect(sql).toMatch(/grant execute on function public\.memoria_anexar\([^)]*\) to service_role;/i);
    const corpo = sql.match(/create or replace function public\.memoria_anexar[\s\S]*?\$\$;/i)?.[0] ?? "";
    expect(corpo).toMatch(/for update/i);
    // o service_role não carrega o JWT: o servidor passa p_usuario_id
    expect(corpo).not.toMatch(/auth\.uid\(\)/i);
  });
});
