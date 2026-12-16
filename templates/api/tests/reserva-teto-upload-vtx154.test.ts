// VTX-154: contrato estrutural do teto da reserva; não executa PostgreSQL.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const sql = readFileSync(
  new URL("../supabase/migrations/20261215040000_vtx154_reserva_teto_upload.sql", import.meta.url),
  "utf-8",
)
  .replace(/--.*$/gm, "")
  .toLowerCase();

describe("teto da reserva de upload VTX-154", () => {
  it("padrão e máximo da reserva são 2h15, sem o teto antigo de 24h", () => {
    expect(sql).toContain("p_ttl interval default interval '2 hours 15 minutes'");
    expect(sql).toContain("p_ttl > interval '2 hours 15 minutes'");
    expect(sql).not.toContain("24 hours");
  });

  it("preserva autorização, serialização por projeto e soma das reservas vivas", () => {
    expect(sql).toContain("security definer");
    expect(sql).toContain("set search_path = pg_catalog, public, auth");
    expect(sql).toContain("role in ('owner','editor')");
    expect(sql).toContain("for update");
    expect(sql).toContain("status = 'pending' and expires_at > now()");
    expect(sql).toContain("v_used + v_reserved + p_size_bytes > v_quota");
  });

  it("só authenticated executa a reserva; anon e public ficam fora", () => {
    expect(sql).toMatch(
      /revoke all on function public\.vtx_storage_reservar_upload\(uuid,bigint,interval\) from public, anon/,
    );
    expect(sql).toMatch(
      /grant execute on function public\.vtx_storage_reservar_upload\(uuid,bigint,interval\) to authenticated/,
    );
    expect(sql).not.toContain("storage.objects");
    expect(sql).not.toContain("delete from");
  });
});
