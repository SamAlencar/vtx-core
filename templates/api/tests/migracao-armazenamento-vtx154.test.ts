// VTX-154: contrato estático da migração; não substitui teste PostgreSQL/RLS real.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const sql = readFileSync(new URL("../supabase/migrations/20261215010000_vtx154_storage.sql", import.meta.url), "utf-8")
  .replace(/--.*$/gm, "")
  .toLowerCase();
const tabelas = [
  "public.vtx_storage_projects",
  "public.vtx_storage_project_members",
  "public.vtx_storage_upload_reservations",
  "public.vtx_storage_objects",
];

describe("migração de persistência VTX-154", () => {
  it.each(tabelas)("%s liga e força RLS", (tabela) => {
    expect(sql).toContain(`alter table ${tabela} enable row level security`);
    expect(sql).toContain(`alter table ${tabela} force row level security`);
    expect(sql).toContain(`revoke all on table ${tabela} from public, anon, authenticated`);
  });
  it("concede leitura direta, nunca escrita direta, somente a authenticated", () => {
    for (const tabela of tabelas) {
      expect(sql).toContain(`grant select on table ${tabela} to authenticated`);
      expect(sql).not.toContain(`grant insert on table ${tabela} to authenticated`);
      expect(sql).not.toContain(`grant update on table ${tabela} to authenticated`);
    }
    expect(sql).not.toMatch(/\bto\s+(anon|public)\b/);
  });
  it("políticas de leitura exigem identidade autenticada", () => {
    const policies = sql.match(/create policy[\s\S]*?;/g) ?? [];
    expect(policies).toHaveLength(4);
    for (const policy of policies) {
      expect(policy).toContain("to authenticated");
      expect(policy).toContain("(select auth.uid())");
      expect(policy).not.toMatch(/using \(true\)|with check \(true\)/);
    }
  });
  it("reserva serializa por projeto e considera reservas pendentes não expiradas", () => {
    expect(sql).toContain("for update");
    expect(sql).toContain("coalesce(sum(size_bytes),0)");
    expect(sql).toContain("status = 'pending' and expires_at > now()");
    expect(sql).toContain("v_used + v_reserved + p_size_bytes > v_quota");
    expect(sql).toContain("role in ('owner','editor')");
  });
  it("confirma por hash dentro do projeto e não contabiliza duplicata", () => {
    expect(sql).toContain("unique (project_id, sha256)");
    expect(sql).toContain("on conflict (project_id,sha256) do nothing");
    expect(sql).toContain("used_bytes = used_bytes + v_size");
    expect(sql).toContain("status = 'committed'");
  });
  it("bloqueia confirmação pelo cliente e exige service_role + objeto e tamanho verificados", () => {
    expect(sql).toContain("coalesce(auth.role(), '') <> 'service_role'");
    expect(sql).toContain("from storage.objects o");
    expect(sql).toContain("o.bucket_id = 'vtx-project-files' and o.name = p_object_key");
    expect(sql).toContain("v_storage_size <> v_size or p_verified_size_bytes <> v_size");
    expect(sql).toContain("revoke all on function public.vtx_storage_confirmar_upload(uuid,uuid,text,text,bigint,text) from public, anon, authenticated");
    expect(sql).toContain("to service_role");
    expect(sql).not.toContain("grant execute on function public.vtx_storage_confirmar_upload(uuid,text,text,text) to authenticated");
    expect(sql).toContain("drop function if exists public.vtx_storage_confirmar_upload(uuid,text,text,text)");
  });
  it("libera reserva e limita sua validade", () => {
    expect(sql).toContain("status = 'released'");
    expect(sql).toContain("interval '2 hours'");
    expect(sql).toContain("interval '24 hours'");
  });
  it("declara bucket privado com limite de 50 MB", () => {
    expect(sql).toContain("'vtx-project-files', 'vtx-project-files', false, 50000000");
    expect(sql).toContain("public = false");
    expect(sql).toContain("file_size_limit <= 50000000");
  });
  it("não libera upload direto no storage.objects", () => {
    expect(sql).not.toMatch(/create policy[\s\S]*?on storage\.objects/);
  });
});
