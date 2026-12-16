// VTX-154: contrato estático da expiração de reservas; não executa PostgreSQL.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const sql = readFileSync(
  new URL("../supabase/migrations/20261215020000_vtx154_expirar_reservas.sql", import.meta.url),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

function corpoDaExpiracao(): string {
  const inicio = sql.indexOf("create or replace function public.vtx_storage_expirar_reservas()");
  expect(inicio).toBeGreaterThanOrEqual(0);
  const restante = sql.slice(inicio);
  const abertura = restante.match(/\bas\s+\$\$\s*\n/);
  expect(abertura, "função precisa abrir o corpo com AS $$").not.toBeNull();
  const corpoInicio = (abertura?.index ?? 0) + abertura![0].length;
  const fechamento = restante.indexOf("$$;", corpoInicio);
  expect(fechamento, "função precisa fechar o corpo com $$;").toBeGreaterThan(corpoInicio);
  return restante.slice(corpoInicio, fechamento);
}

describe("expiração de reservas VTX-154", () => {
  it("é uma função de manutenção executável somente por service_role", () => {
    expect(sql).toContain("security definer");
    expect(sql).toContain("set search_path = pg_catalog, public, auth");
    expect(sql).toContain(
      "revoke all on function public.vtx_storage_expirar_reservas() from public, anon, authenticated",
    );
    expect(sql).toContain(
      "grant execute on function public.vtx_storage_expirar_reservas() to service_role",
    );
  });

  it("rejeita execução por papéis diferentes do backend confiável", () => {
    const corpo = corpoDaExpiracao();
    expect(corpo).toContain("coalesce(auth.role(), '') <> 'service_role'");
    expect(corpo).toContain("using errcode = '42501'");
  });

  it("altera somente reservas pendentes cujo prazo venceu", () => {
    const corpo = corpoDaExpiracao();
    expect(corpo).toMatch(
      /update public\.vtx_storage_upload_reservations\s+set status = 'released'\s+where status = 'pending'\s+and expires_at <= now\(\)/,
    );
    expect(corpo).not.toContain("delete from");
    expect(corpo).not.toContain("storage.objects");
    expect(corpo).not.toContain("vtx_storage_objects");
  });

  it("retorna a quantidade de linhas alteradas e permite repetição sem efeito adicional", () => {
    const corpo = corpoDaExpiracao();
    expect(corpo).toContain("get diagnostics v_expiradas = row_count");
    expect(corpo).toContain("return v_expiradas");
    expect(corpo).toContain("status = 'pending'");
  });
});
