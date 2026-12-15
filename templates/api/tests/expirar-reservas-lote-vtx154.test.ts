// VTX-154: contrato estrutural da expiração em lotes; não executa PostgreSQL.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const sql = readFileSync(
  new URL("../supabase/migrations/20261215030000_vtx154_expirar_reservas_lote.sql", import.meta.url),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

function corpoDaExpiracaoEmLote(): string {
  const inicio = sql.indexOf(
    "create or replace function public.vtx_storage_expirar_reservas_lote(",
  );
  expect(inicio).toBeGreaterThanOrEqual(0);
  const restante = sql.slice(inicio);
  const abertura = restante.match(/\bas\s+\$\$\s*\n/);
  expect(abertura, "função precisa abrir o corpo com AS $$").not.toBeNull();
  const corpoInicio = (abertura?.index ?? 0) + abertura![0].length;
  const fechamento = restante.indexOf("$$;", corpoInicio);
  expect(fechamento, "função precisa fechar o corpo com $$;").toBeGreaterThan(corpoInicio);
  return restante.slice(corpoInicio, fechamento);
}

describe("expiração de reservas VTX-154 em lotes", () => {
  it("é restrita ao backend confiável e valida limite finito", () => {
    expect(sql).toContain("security definer");
    expect(sql).toContain("set search_path = pg_catalog, public, auth");
    expect(sql).toMatch(
      /revoke all on function public\\.vtx_storage_expirar_reservas_lote\\(integer\\)\\s+from public, anon, authenticated/,
    );
    expect(sql).toMatch(
      /grant execute on function public\\.vtx_storage_expirar_reservas_lote\\(integer\\)\\s+to service_role/,
    );
    const corpo = corpoDaExpiracaoEmLote();
    expect(corpo).toContain("coalesce(auth.role(), '') <> 'service_role'");
    expect(corpo).toContain("p_limite is null or p_limite < 1 or p_limite > 1000");
    expect(corpo).toContain("using errcode = '22023'");
  });

  it("seleciona somente reservas vencidas e pendentes em ordem determinística", () => {
    const corpo = corpoDaExpiracaoEmLote();
    expect(corpo).toMatch(
      /where r\.status = 'pending'\s+and r\.expires_at <= now\(\)\s+order by r\.expires_at, r\.id\s+limit p_limite/,
    );
    expect(corpo).toContain("for update skip locked");
  });

  it("libera somente as linhas selecionadas ainda pendentes", () => {
    const corpo = corpoDaExpiracaoEmLote();
    expect(corpo).toMatch(
      /update public\.vtx_storage_upload_reservations r\s+set status = 'released'\s+from candidatas c\s+where r\.id = c\.id\s+and r\.status = 'pending'/,
    );
    expect(corpo).toContain("get diagnostics v_expiradas = row_count");
    expect(corpo).toContain("return v_expiradas");
    expect(corpo).not.toContain("delete from");
    expect(corpo).not.toContain("storage.objects");
    expect(corpo).not.toContain("vtx_storage_objects");
  });

  it("usa lote padrão conservador e não altera o contrato da RPC anterior", () => {
    expect(sql).toContain("p_limite integer default 250");
    expect(sql).not.toContain("drop function");
    expect(sql).not.toContain("create or replace function public.vtx_storage_expirar_reservas()");
  });
});
