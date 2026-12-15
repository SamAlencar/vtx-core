// VTX-154: contrato estrutural da migração; não substitui PostgreSQL/RLS real.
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

function corpoDaConfirmacao(): string {
  const inicio = sql.indexOf("create or replace function public.vtx_storage_confirmar_upload(");
  expect(inicio).toBeGreaterThanOrEqual(0);
  const restante = sql.slice(inicio);
  const abertura = restante.match(/\bas\s+\$\$\s*\n/);
  expect(abertura, "RPC precisa abrir o corpo com AS $$").not.toBeNull();
  const corpoInicio = (abertura?.index ?? 0) + abertura![0].length;
  const fechamento = restante.indexOf("$$;", corpoInicio);
  expect(fechamento, "RPC precisa fechar o corpo com $$;").toBeGreaterThan(corpoInicio);
  return restante.slice(corpoInicio, fechamento);
}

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

  it("corpo PL/pgSQL da confirmação está delimitado e contém todas as verificações", () => {
    const corpo = corpoDaConfirmacao();
    expect(corpo).toContain("coalesce(auth.role(), '') <> 'service_role'");
    expect(corpo).toContain("p_object_key !~");
    expect(corpo).toContain("from storage.objects o");
    expect(corpo).toContain("o.bucket_id = 'vtx-project-files' and o.name = p_object_key");
    expect(corpo).toContain("v_storage_metadata_size !~ '^[0-9]+$'");
    expect(corpo).toContain("v_storage_size := v_storage_metadata_size::bigint");
    expect(corpo).toContain("v_storage_size <> v_size or p_verified_size_bytes <> v_size");
    expect(corpo).toContain("p_sha256 !~ '^[0-9a-f]{64}$'");
    expect(corpo).toContain("on conflict (project_id,sha256) do nothing");
    expect(corpo).toContain("status = 'committed'");
    expect(corpo).not.toContain("grant execute");
    expect(corpo).not.toContain("create or replace function");
  });

  it("RPC só concede EXECUTE a service_role e revoga papéis cliente", () => {
    const grants = sql.slice(sql.lastIndexOf("revoke all on function public.vtx_storage_confirmar_upload("));
    expect(grants).toContain("from public, anon, authenticated");
    expect(grants).toMatch(/grant execute on function public\.vtx_storage_confirmar_upload\([\s\S]*?to service_role;/);
    expect(grants).not.toMatch(/to\s+(public|anon|authenticated)\s*;/);
    expect(sql).toContain("drop function if exists public.vtx_storage_confirmar_upload(uuid,text,text,text)");
  });

  it("confirma por hash dentro do projeto e não contabiliza duplicata", () => {
    expect(sql).toContain("unique (project_id, sha256)");
    expect(sql).toContain("used_bytes = used_bytes + v_size");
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
